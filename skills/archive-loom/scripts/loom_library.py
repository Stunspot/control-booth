"""Archive-owned playback library and loopback-only web service."""
from __future__ import annotations
import copy
import hashlib
import http.server
import json
import math
import mimetypes
import os
from pathlib import Path
import re
import secrets
import tempfile
import threading
from urllib.parse import unquote, urlsplit, quote, parse_qs
from loom_core import LoomError, Vault, now, read_json, _json
from loom_json import loads as strict_json_loads
from loom_service import ServiceLease, Lifetime
import time

SCHEMA = 'archive-loom/library-v1'
MAX_BYTES = 4 * 1024 * 1024
ID = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_-]{0,95}$')


def archive_id(vault):
    if not vault.state.get('archive_id'):
        with vault._transaction():
            if not vault.state.get('archive_id'):
                vault.state['archive_id'] = 'archive-' + secrets.token_hex(16)
    return vault.state['archive_id']


def empty_library(vault):
    return {'schema': SCHEMA, 'archive_id': archive_id(vault), 'revision': 0,
            'updated_at': now(), 'playlists': [], 'saved_views': [], 'progress': {},
            'queue': {'source_ids': [], 'index': 0, 'playlist_id': None}}


def library_path(vault):
    return vault._inside('.archive-loom/library.json')


def load_library(vault):
    path = library_path(vault)
    result = read_json(path, MAX_BYTES) if path.exists() else empty_library(vault)
    validate_library(result, archive_id(vault))
    return result


def _safe_id(value, label):
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise LoomError(f'{label} must be a safe identifier')
    return value


def _text(value, label, limit):
    if not isinstance(value, str) or not value.strip() or len(value) > limit or '\x00' in value:
        raise LoomError(f'{label} must contain 1-{limit} characters')
    return value.strip()


def _ids(value, label):
    if not isinstance(value, list) or len(value) > 10000:
        raise LoomError(f'{label} must contain at most 10000 source IDs')
    return [_safe_id(x, label) for x in value]


def validate_library(value, expected_id):
    if not isinstance(value, dict) or value.get('schema') != SCHEMA or value.get('archive_id') != expected_id:
        raise LoomError('Library schema or archive identity differs from this vault')
    if type(value.get('revision')) is not int or value['revision'] < 0:
        raise LoomError('Library revision must be a nonnegative integer')
    playlists = value.get('playlists')
    if not isinstance(playlists, list) or len(playlists) > 500:
        raise LoomError('Library holds at most 500 playlists')
    seen = set()
    for item in playlists:
        if not isinstance(item, dict): raise LoomError('Playlist must be an object')
        pid = _safe_id(item.get('id'), 'Playlist ID')
        if pid in seen: raise LoomError('Playlist IDs must be unique')
        seen.add(pid)
        _text(item.get('name'), 'Playlist name', 100)
        _ids(item.get('source_ids'), 'Playlist source_ids')
        for key in ('created_at', 'updated_at'):
            if not isinstance(item.get(key), str) or len(item[key]) > 100: raise LoomError('Playlist dates must be short text')
    views = value.get('saved_views')
    if not isinstance(views, list) or len(views) > 500: raise LoomError('Library holds at most 500 saved views')
    seen.clear()
    for item in views:
        if not isinstance(item, dict) or item.get('schema') != 'archive-loom/view-v1' or not isinstance(item.get('state'), dict):
            raise LoomError('Saved view is malformed')
        vid = _safe_id(item.get('id'), 'Saved view ID')
        if vid in seen: raise LoomError('Saved view IDs must be unique')
        seen.add(vid)
        _text(item.get('name'), 'Saved view name', 100)
    progress = value.get('progress')
    if not isinstance(progress, dict) or len(progress) > 100000: raise LoomError('Progress must be an object')
    for sid, item in progress.items():
        _safe_id(sid, 'Progress source ID')
        if not isinstance(item, dict): raise LoomError('Progress entry must be an object')
        for key in ('time', 'duration'):
            number = item.get(key)
            if type(number) not in (float, int) or not math.isfinite(number) or number < 0: raise LoomError('Progress time and duration must be finite and nonnegative')
        if type(item.get('completed')) is not bool: raise LoomError('Progress completed must be boolean')
        if not isinstance(item.get('updated_at'), str) or len(item['updated_at']) > 100: raise LoomError('Progress timestamp must be text')
    queue = value.get('queue')
    if not isinstance(queue, dict): raise LoomError('Queue must be an object')
    qids = _ids(queue.get('source_ids'), 'Queue source_ids')
    index = queue.get('index')
    if type(index) is not int or index < 0 or (qids and index >= len(qids)) or (not qids and index != 0):
        raise LoomError('Queue index must identify an entry')
    if queue.get('playlist_id') is not None: _safe_id(queue['playlist_id'], 'Queue playlist ID')
    if not isinstance(value.get('updated_at'), str) or len(value['updated_at']) > 100: raise LoomError('Library timestamp must be text')
    try: encoded = _json(value).encode('utf-8')
    except (TypeError, ValueError, RecursionError) as exc: raise LoomError('Library must be finite JSON') from exc
    if len(encoded) > MAX_BYTES: raise LoomError('Library exceeds 4 MB')
    return value


def save_library(vault, candidate):
    directory = vault._inside('.archive-loom')
    lease = ServiceLease(directory,'library.lock')
    try: lease.__enter__()
    except (OSError,RuntimeError) as exc: raise LoomError('Library is busy; retry after the other save finishes') from exc
    try:
        current = load_library(vault)
        validate_library(candidate, archive_id(vault))
        if candidate['revision'] != current['revision']:
            return None, current
        result = copy.deepcopy(candidate)
        result.pop('csrf_token', None)
        result['revision'] += 1
        result['updated_at'] = now()
        validate_library(result, archive_id(vault))
        path = library_path(vault)
        fd, tmp = tempfile.mkstemp(prefix='library-', suffix='.tmp', dir=directory)
        try:
            with os.fdopen(fd, 'w', encoding='utf-8', newline='\n') as stream:
                stream.write(_json(result) + '\n')
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(tmp, path)
        finally:
            if os.path.exists(tmp): os.unlink(tmp)
        return result, None
    finally:
        lease.__exit__(None,None,None)


def serve(vault, port=8791):
    if type(port) is not int or not 0 <= port <= 65535: raise LoomError('Port must be 0-65535')
    with ServiceLease(vault._inside('.archive-loom')):
        archive_id(vault)
        # Reuse the existing export's authored shell when its index and every
        # current static asset match. The root route rebuilds data from Vault, so a
        # cold launch need not materialize another 89 MB offline snapshot.
        relative = vault.state.get('explorer_path')
        static_assets = ('explorer.js', 'themes.js', 'explorer.css', 'threadspace.css',
                         'material-themes.css', 'reading.css', 'shatter.png', 'threadspace.png',
                         'lightfield.png', 'monolith.png', 'archive-loom-icon.png',
                         'archive-loom.ico', 'archive-loom.icns', 'archive-loom-native-icons.js')
        export_path = None
        if isinstance(relative, str) and relative.startswith('Archive Loom/Explorer/export-'):
            try:
                candidate = vault._inside(relative)
                source_assets = Path(__file__).resolve().parents[1] / 'assets' / 'explorer'
                valid_assets = all((candidate.parent / name).is_file() and (candidate.parent / name).read_bytes() == (source_assets / name).read_bytes() for name in static_assets)
                if candidate.name == 'index.html' and candidate.is_file() and candidate.stat().st_size > 0 and valid_assets:
                    export_path = candidate
            except (OSError, LoomError, KeyError, TypeError, ValueError):
                export_path = None
        export = {'path': str(export_path)} if export_path is not None else vault.export_explorer()
        root = vault._inside('Archive Loom')
        token = secrets.token_urlsafe(32)
        handler = _handler(vault, root, token)
        try: server = http.server.ThreadingHTTPServer(('127.0.0.1', port), handler)
        except OSError as error:
            if port and (getattr(error,'winerror',None) in {10013,10048} or error.errno==98):
                server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
            else: raise
        server.daemon_threads = True
        server.export_dir = Path(export['path']).parent
        server.material_stamp = vault._state_path.stat().st_mtime_ns
        server.lifetime = Lifetime(server,vault._inside('.archive-loom'),archive_id(vault))
        if __import__('sys').stdout:
            print(json.dumps({**server.lifetime.identity,'ok':True,'explorer':export['path']},ensure_ascii=False),flush=True)
        try: server.serve_forever(poll_interval=.2)
        finally:
            server.lifetime.close()
            server.server_close()


def _handler(vault, root, token):
    class Handler(http.server.BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'
        def log_message(self, format, *args): pass
        def _host_ok(self):
            return self.headers.get('Host') == f'127.0.0.1:{self.server.server_port}'
        def _origin_ok(self):
            origin = self.headers.get('Origin')
            return origin is None or origin == f'http://127.0.0.1:{self.server.server_port}'
        def _send(self, status, body=b'', ctype='application/json; charset=utf-8', extra=None):
            self.send_response(status)
            self.send_header('Content-Type', ctype)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Referrer-Policy', 'no-referrer')
            for key, val in (extra or {}).items(): self.send_header(key, val)
            self.end_headers()
            if self.command != 'HEAD': self.wfile.write(body)
        def _json(self, status, value):
            self._send(status, json.dumps(value, ensure_ascii=False, allow_nan=False).encode('utf-8'))
        def _safe_path(self):
            path = urlsplit(self.path)
            if path.fragment or (path.query and set(parse_qs(path.query)) - {'theme'}): return None
            raw = unquote(path.path, errors='strict')
            if '\\' in raw or '\x00' in raw or not raw.startswith('/'): return None
            bits = raw.lstrip('/').split('/')
            if not bits or any(bit in ('', '.', '..') or bit.startswith('.') or ':' in bit for bit in bits): return None
            if bits[0] == 'Library': return None
            target = vault._inside('Archive Loom/' + '/'.join(bits))
            try: target.relative_to(root)
            except ValueError: return None
            return target if target.is_file() else None
        def do_GET(self):
            if not self._host_ok() or not self._origin_ok(): return self._json(403, {'error':'Local library origin required'})
            if self.path == '/_explorers_health': return self._json(200, self.server.lifetime.identity)
            if self.path == '/api/changes': return self._json(200, {'changed':vault._state_path.stat().st_mtime_ns != self.server.material_stamp,'stamp':str(vault._state_path.stat().st_mtime_ns)})
            if self.path == '/api/library':
                try: return self._json(200, {**load_library(vault), 'csrf_token':token})
                except (LoomError, OSError) as exc: return self._json(500, {'error':str(exc)})
            if urlsplit(self.path).path == '/':
                path = vault.state.get('explorer_path')
                if not path: return self._json(404, {'error':'No explorer snapshot'})
                suffix = path[len('Archive Loom/'):]
                theme = parse_qs(urlsplit(self.path).query).get('theme',[''])[0]
                query = '?theme=' + quote(theme) if theme in {'threadspace','lightfield','monolith'} else ''
                return self._send(302, b'', extra={'Location':'/' + quote(suffix, safe='/') + query})
            try: target = self._safe_path()
            except (ValueError, LoomError, UnicodeError): target = None
            if target is None: return self._json(404, {'error':'File unavailable'})
            if target == self.server.export_dir / 'index.html':
                # Live navigations read current material. Explicit offline exports stay snapshots.
                stamp = str(vault._state_path.stat().st_mtime_ns)
                current = Vault(vault.root)
                if archive_id(current) != archive_id(vault):
                    return self._json(409, {'error':'Archive identity changed; reopen its shortcut.'})
                data = current.explorer_data(self.server.export_dir)
                data['library'] = load_library(current)
                data['material_stamp'] = stamp
                template = (Path(__file__).resolve().parents[1] / 'assets/explorer/index.html').read_text(encoding='utf-8-sig')
                encoded = _json(data).replace('&','\\u0026').replace('<','\\u003c').replace('>','\\u003e').replace('\u2028','\\u2028').replace('\u2029','\\u2029')
                return self._send(200, template.replace('__ARCHIVE_LOOM_DATA__',encoded).encode('utf-8'),'text/html; charset=utf-8')
            stat = target.stat(); total = stat.st_size
            span = self.headers.get('Range')
            start, end, status = 0, total - 1, 200
            if span:
                match = re.fullmatch(r'bytes=(\d+)-(\d*)', span)
                if not match: return self._send(416, b'', extra={'Content-Range':f'bytes */{total}'})
                start = int(match.group(1)); end = min(total-1, int(match.group(2))) if match.group(2) else total-1
                if start >= total or end < start: return self._send(416, b'', extra={'Content-Range':f'bytes */{total}'})
                status = 206
            length = max(0, end-start+1)
            mime = mimetypes.guess_type(target.name)[0] or 'application/octet-stream'
            if target.suffix.lower() in ('.md','.txt','.vtt','.srt'): mime='text/plain; charset=utf-8'
            headers={'Accept-Ranges':'bytes', 'Content-Length':str(length)}
            if status == 206: headers['Content-Range']=f'bytes {start}-{end}/{total}'
            self.send_response(status)
            self.send_header('Content-Type', mime)
            self.send_header('Content-Length', str(length))
            self.send_header('Accept-Ranges','bytes')
            if status == 206: self.send_header('Content-Range',headers['Content-Range'])
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Cache-Control','no-store')
            self.end_headers()
            if self.command == 'HEAD': return
            with target.open('rb') as stream:
                stream.seek(start)
                remaining = length
                while remaining:
                    chunk = stream.read(min(1024*1024, remaining))
                    if not chunk: break
                    try: self.wfile.write(chunk)
                    except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError): break
                    remaining -= len(chunk)
        def do_HEAD(self): return self.do_GET()
        def _progress(self, data):
            if not data: return
            sid=data.get('source_id')
            if sid not in Vault(vault.root).state['sources']: raise LoomError('Recording is not in this archive')
            for attempt in range(3):
                library=load_library(vault)
                library['progress'][sid]={k:data[k] for k in ('time','duration','completed')}
                library['progress'][sid]['updated_at']=now()
                try:
                    result,conflict=save_library(vault,library)
                    if result is not None:return
                except LoomError:
                    if attempt==2:raise
                time.sleep(.04)
            raise LoomError('Another tab is saving. Try again.')
        def do_POST(self):
            if not self._host_ok() or not self._origin_ok() or self.headers.get('X-Archive-Loom-Token')!=token:
                return self._json(403,{'error':'Local library authorization required'})
            try:
                size=int(self.headers.get('Content-Length','-1'))
                if size<0 or size>16384 or self.headers.get('Transfer-Encoding'):raise ValueError('Invalid local action size')
                data=strict_json_loads(self.rfile.read(size).decode('utf-8'))
                if not isinstance(data,dict):raise ValueError('Local action must be an object')
                if self.path=='/api/session':
                    if data.get('progress'):self._progress(data['progress'])
                    return self._json(200,self.server.lifetime.heartbeat(data.get('client_id'),data.get('leaving') is True))
                if self.path=='/api/exit':
                    if data.get('progress'):self._progress(data['progress'])
                    self._json(200,{'closing':True})
                    self.server.lifetime.stop();return
                if self.path=='/api/refresh':
                    current=Vault(vault.root)
                    result=current.explorer_data(self.server.export_dir)
                    if archive_id(current)!=archive_id(vault):raise LoomError('Archive identity changed; reopen its shortcut.')
                    result['material_stamp']=str(current._state_path.stat().st_mtime_ns)
                    return self._json(200,result)
                return self._json(404,{'error':'Unknown local action'})
            except (LoomError,OSError,UnicodeError,ValueError,TypeError,KeyError) as error:
                return self._json(400,{'error':str(error)})
        def do_PUT(self):
            if self.path != '/api/library': return self._json(404, {'error':'Unknown endpoint'})
            if not self._host_ok() or not self._origin_ok() or self.headers.get('X-Archive-Loom-Token') != token:
                return self._json(403, {'error':'Local library authorization required'})
            try: size = int(self.headers.get('Content-Length', '-1'))
            except ValueError: size = -1
            if size < 0 or size > MAX_BYTES: return self._json(413, {'error':'Library exceeds 4 MB'})
            try:
                candidate = strict_json_loads(self.rfile.read(size).decode('utf-8'))
                result, conflict = save_library(vault, candidate)
                if conflict is not None: return self._json(409, {'error':'Library changed in another tab', 'revision':conflict['revision']})
                return self._json(200, {**result, 'csrf_token':token})
            except (LoomError, OSError, UnicodeError, ValueError, TypeError, RecursionError) as exc:
                return self._json(409 if str(exc).startswith('Library is busy;') else 400, {'error':str(exc)})
    return Handler
