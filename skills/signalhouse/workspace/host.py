"""Loopback workspace host. Records belong to the user, outside the installation."""
import argparse
import hashlib
import json
import os
import re
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.dont_write_bytecode = True
from work_io import Materials, select_home
HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / 'domain.json').read_text(encoding='utf-8'))
PRODUCT = CONFIG['product']

def data_home():
    override = os.environ.get(CONFIG['home_env'])
    if override:
        return Path(override).expanduser().resolve()
    base = Path(os.environ.get('LOCALAPPDATA', str(Path.home() / ('Library/Application Support' if sys.platform == 'darwin' else '.local/share'))))
    return select_home(PRODUCT,(base / 'Collaborative Dynamics' / PRODUCT).resolve())

def validate_data_home(home, root=None):
    home = Path(home).expanduser().resolve()
    root = Path(root or HERE.parent).resolve()
    boundaries = [root]
    for parent in root.parents:
        if parent == parent.parent:
            break
        repository = (parent / '.git').exists()
        release = any((parent / name).is_file() for name in ('RELEASE-MANIFEST.json', 'release-manifest.json'))
        plugin = any((parent / name / 'plugin.json').is_file() for name in ('.codex-plugin', '.claude-plugin'))
        if repository or release or plugin:
            boundaries.append(parent)
        if repository or release:
            break
    if any(home == boundary or boundary in home.parents for boundary in boundaries):
        raise ValueError('Choose a persistent data folder outside this source or installation. No folder was created.')
    return home

def atomic(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(value, ensure_ascii=False, indent=2).encode('utf-8') + b'\n'
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix='.write-', suffix='.tmp')
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)

def identity(home):
    return hashlib.sha256(str(home).encode()+b''.join(p.read_bytes() for p in sorted(HERE.glob('*')) if p.is_file() and p.suffix in {'.py','.js','.html','.css','.json'})+(HERE/'assets'/'broadcast-surface.png').read_bytes()).hexdigest()

def validate(record):
    if not isinstance(record, dict):
        raise ValueError('A record must be a JSON object.')
    if not isinstance(record.get('title'), str) or not record['title'].strip():
        raise ValueError('Give the record a title.')
    if len(record['title']) > 500:
        raise ValueError('Title is too long.')
    if PRODUCT == 'signalhouse':
        sys.path.insert(0, str(HERE.parent / 'scripts'))
        from recordlib import validate_record
        errors = validate_record(record)
        if errors:
            raise ValueError('; '.join(errors))
    for field in CONFIG['fields']:
        value = record
        try:
            for part in field['key'].split('.'):
                value = value[int(part)] if isinstance(value, list) else value.get(part, '')
        except (IndexError, TypeError, AttributeError):
            value = ''
        if field.get('required') and not str(value).strip():
            raise ValueError(field['label'] + ' is required.')
        if not isinstance(value, (str, int, float, bool, list, dict, type(None))):
            raise ValueError('Unsupported field value: ' + field['key'])
        if field.get('options') and value and value not in field['options']:
            raise ValueError('Invalid ' + field['label'])
    if len(json.dumps(record)) > 2_000_000:
        raise ValueError('Record exceeds the 2 MB limit.')

PREFERENCE_DEFAULTS = {"version": 1, "theme": "ember", "source_folder": "", "record_id": "", "family": "", "piece": "", "view": "piece", "scroll": 0}
PREFERENCE_VIEWS = {"piece", "sources", "learning", "participation", "rhythm"}
PREFERENCE_THEMES = {"studio", "press", "ember", "paper"}
def read_preferences(home):
    path = home / "companion-preferences.json"
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return dict(PREFERENCE_DEFAULTS)
    if not isinstance(value, dict) or value.get("version") != 1:
        return dict(PREFERENCE_DEFAULTS)
    result = dict(PREFERENCE_DEFAULTS)
    theme = value.get("theme")
    result["theme"] = theme if isinstance(theme, str) and theme in PREFERENCE_THEMES else "ember"
    for key, limit in (("source_folder", 4096), ("record_id", 256), ("family", 500), ("piece", 500)):
        item = value.get(key, "")
        result[key] = item[:limit] if isinstance(item, str) else ""
    view = value.get("view")
    result["view"] = view if isinstance(view, str) and view in PREFERENCE_VIEWS else "piece"
    scroll = value.get("scroll", 0)
    result["scroll"] = min(max(scroll, 0), 100000) if isinstance(scroll, int) and not isinstance(scroll, bool) else 0
    return result
def write_preferences(home, request):
    """Merge a partial view update so scroll or a passive tab cannot erase intent."""
    if not isinstance(request, dict):
        raise ValueError("Reading preferences must be an object.")
    result = read_preferences(home)
    theme = request.get("theme", result["theme"])
    view = request.get("view", result["view"])
    if not isinstance(theme, str) or theme not in PREFERENCE_THEMES or not isinstance(view, str) or view not in PREFERENCE_VIEWS:
        raise ValueError("Choose a supported appearance and reading view.")
    result["theme"] = theme
    result["view"] = view
    for key, limit in (("source_folder", 4096), ("record_id", 256), ("family", 500), ("piece", 500)):
        if key not in request:
            continue
        item = request[key]
        if not isinstance(item, str) or len(item) > limit:
            raise ValueError("Reading preference is invalid: " + key)
        result[key] = str(Path(item).expanduser().resolve()) if key == "source_folder" and item else item
    if "scroll" in request:
        scroll = request["scroll"]
        if not isinstance(scroll, int) or isinstance(scroll, bool) or not 0 <= scroll <= 100000:
            raise ValueError("Reading position is invalid.")
        result["scroll"] = scroll
    atomic(home / "companion-preferences.json", result)
    return result

def native_library(folder_value):
    """Read one selected native creator folder and linked text without writing to it."""
    if not isinstance(folder_value, str) or not folder_value.strip():
        raise ValueError('Choose an existing folder containing creator-record.yaml.')
    root = Path(folder_value).expanduser().resolve()
    if not root.is_dir():
        raise ValueError('That creator folder is missing or unavailable. Choose an existing folder.')
    record_path = root / 'creator-record.yaml'
    if not record_path.is_file():
        raise ValueError('This folder has no creator-record.yaml. Choose the folder that contains your native creator record.')
    resolved_record = record_path.resolve()
    try:
        resolved_record.relative_to(root)
    except ValueError as error:
        raise ValueError('The creator record resolves outside the selected folder. No files were changed.') from error
    sys.path.insert(0, str(HERE.parent / 'scripts'))
    from recordlib import load_record, validate_record
    record = load_record(resolved_record)
    if not isinstance(record.get('content_items', []), list):
        raise ValueError('The creator record content_items field is not a list. No files were changed.')
    view = json.loads(json.dumps(record, ensure_ascii=False))
    digest = hashlib.sha256()
    warnings = []
    def safe_text(reference, label):
        if not isinstance(reference, str) or not reference.strip():
            return '', 'No relative file path is recorded.'
        rel = Path(reference)
        if rel.is_absolute():
            warnings.append(label + ' uses an absolute path and was not opened.')
            return '', 'Absolute paths are not opened from a creator record.'
        target = (root / rel).resolve()
        try:
            target.relative_to(root)
        except ValueError:
            warnings.append(label + ' points outside the selected folder and was not opened.')
            return '', 'The linked path resolves outside the selected creator folder.'
        if not target.is_file():
            warnings.append(label + ' is missing: ' + reference)
            digest.update(reference.encode('utf-8', errors='replace') + b'\0missing')
            return '', 'The linked file is missing from the selected folder.'
        if target.stat().st_size > 8 * 1024 * 1024:
            warnings.append(label + ' is larger than the 8 MB read limit: ' + reference)
            return '', 'The linked file is larger than the companion read limit; the original remains untouched.'
        raw = target.read_bytes()
        digest.update(reference.encode('utf-8', errors='replace') + b'\0' + raw)
        try:
            return raw.decode('utf-8-sig'), ''
        except UnicodeDecodeError:
            warnings.append(label + ' is not UTF-8 text: ' + reference)
            return '', 'This linked file is not readable UTF-8 text; the original remains untouched.'
    record_raw = resolved_record.read_bytes()
    digest.update(b'creator-record.yaml\0' + record_raw)
    sources = []
    friendly_sources = {'inputs/sample-posts.md': 'Creator-supplied sample posts', 'inputs/audience-notes.md': 'Audience notes', 'inputs/niche-and-constraints.md': 'Niche and constraints', 'inputs/platform-export.json': 'Dated platform export', 'inputs/offer-idea.md': 'Offer idea'}
    for item in view.get('inputs', []):
        if not isinstance(item, dict):
            continue
        ref = item.get('path', '')
        text, note = safe_text(ref, 'Source ' + str(item.get('id') or item.get('name') or 'input'))
        kind = str(item.get('kind') or '')
        label = {'dated_export': 'dated export', 'user_idea': 'user idea', 'user_supplied': 'supplied source'}.get(kind, kind or str(item.get('currentness') or 'source reference'))
        sources.append({'id': item.get('id', ''), 'path': ref, 'name': friendly_sources.get(ref.replace('\\', '/'), item.get('name') or Path(ref).name if ref else 'Source file'), 'status': label, 'currentness': item.get('currentness', 'unknown'), 'kind': kind, 'text': text, 'note': note})
    view['_companion_sources'] = sources
    for item in view.get('content_items', []):
        if not isinstance(item, dict):
            continue
        artifact = item.get('artifact')
        if artifact and not item.get('body'):
            body, note = safe_text(artifact, 'Content ' + str(item.get('id') or item.get('title') or 'artifact'))
            if body:
                item['body'] = body
            elif note:
                item['_companion_read_note'] = note
    # A browse family is derived only when multiple pieces have the same recorded
    # source lineage and each linked artifact explicitly discusses photos.
    lineage_groups = {}
    for item in view.get('content_items', []):
        if not isinstance(item, dict) or item.get('family'):
            continue
        lineage = item.get('lineage')
        if not isinstance(lineage, list) or not lineage:
            continue
        key = tuple(sorted(str(ref) for ref in lineage))
        lineage_groups.setdefault(key, []).append(item)
    family_basis = {}
    for lineage, group in lineage_groups.items():
        if len(group) < 2:
            continue
        if all(re.search(r'\bphotos?\b', str(item.get('title', '')) + '\n' + str(item.get('body', '')), re.I) for item in group):
            label = 'Photo documentation'
            for item in group:
                item['_companion_family'] = label
            family_basis[label] = 'Grouped from identical recorded source lineage and photo wording in the linked pieces.'
    view['_companion_family_basis'] = family_basis
    validation = validate_record(record, workspace=root)
    view['_companion_folder'] = str(root)
    view['_companion_revision'] = digest.hexdigest()
    view['_companion_warnings'] = warnings
    view['_companion_validation_warnings'] = validation
    return {'record': view, 'folder': str(root), 'revision': digest.hexdigest(), 'warnings': warnings, 'validation_warnings': validation}
def _nova_selectors_path():
    explicit = os.environ.get("NOVA_PATH_SELECTORS_FILE", "").strip()
    if explicit:
        return Path(explicit).expanduser()
    data_root = os.environ.get("NOVA_DATA_ROOT", "").strip()
    if data_root:
        return Path(data_root).expanduser() / "estate" / "path-selectors.json"
    if os.name == "nt":
        loc_base = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local")))
    elif sys.platform == "darwin":
        loc_base = Path.home() / "Library" / "Application Support"
    else:
        loc_base = Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config")))
    loc = loc_base / "Collaborative Dynamics" / "Nova Operations" / "current-estate.json"
    if loc.is_file():
        try:
            r = json.loads(loc.read_text(encoding="utf-8")).get("root")
            if r:
                return Path(r).expanduser() / "estate" / "path-selectors.json"
        except (OSError, ValueError):
            pass
    raise ValueError("Nova's estate selector registry is not configured (set NOVA_DATA_ROOT or run nova_estate.py wake).")

def publication_home():
    selectors = json.loads(_nova_selectors_path().read_text(encoding="utf-8-sig"))
    value = selectors.get("active_values", {}).get("NOVA_PUBLICATION_HOME")
    if not value: raise ValueError("Nova's publication archive is not configured.")
    return Path(value).expanduser().resolve()

def publication_command(command, *args):
    sel_path = _nova_selectors_path()
    selectors = json.loads(sel_path.read_text(encoding="utf-8-sig"))
    nova_root = Path(selectors.get("active_values", {}).get("NOVA_DATA_ROOT", str(sel_path.parents[1]))).resolve()
    runtime = nova_root / "publications" / "runtime" / "publication_archive.py"
    if not runtime.is_file(): raise ValueError("The maintained publication reader is unavailable.")
    completed = subprocess.run([sys.executable, str(runtime), "--home", str(publication_home()), command, *args], capture_output=True, text=True, encoding="utf-8", timeout=25, check=False)
    if completed.returncode: raise ValueError((completed.stderr or "The archive could not be read.").strip()[:500])
    return json.loads(completed.stdout)

def publication_asset(key, name):
    if not re.fullmatch(r'[a-z0-9][a-z0-9._-]{2,127}', key) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,120}\.(?:png|jpe?g|webp)', name, re.I):
        raise ValueError("This saved work has no available image with that name.")
    record = publication_command('show', key)
    items = record.get('payload', {}).get('source_context', {}).get('assets', [])
    allowed_root = (publication_home().parent / 'artifact-assets' / key).resolve()
    for item in items if isinstance(items, list) else []:
        if not isinstance(item, dict) or Path(str(item.get('original_path',''))).name.casefold() != name.casefold(): continue
        target = Path(str(item.get('path',''))).resolve()
        if target.parent != allowed_root or not target.is_file(): continue
        if target.stat().st_size > 12 * 1024 * 1024: raise ValueError("This image is larger than the reading limit.")
        kind = 'image/png' if target.suffix.lower() == '.png' else 'image/jpeg'
        return target.read_bytes(), kind
    raise ValueError("The archived image is missing. The publication text remains available.")

def serve(home, port):
    home.mkdir(parents=True, exist_ok=True)
    materials=Materials(home,PRODUCT,HERE/'host.py','--data-home')
    records = home / 'records'
    extension = CONFIG.get('record_extension', '.json')
    records.mkdir(exist_ok=True)
    token = secrets.token_urlsafe(32)
    instance_id = secrets.token_hex(16)
    lock = threading.RLock()
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass
        def reply(self, status, value, content_type='application/json'):
            data = json.dumps(value, ensure_ascii=False).encode() if content_type == 'application/json' else value
            self.send_response(status)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(data)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Referrer-Policy', 'no-referrer')
            self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data: https:; connect-src 'self'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(data)
        def auth(self):
            origin = self.headers.get('Origin')
            if origin and origin != f'http://127.0.0.1:{self.server.server_port}':
                self.reply(403, {'error': 'Foreign origin rejected.'})
                return False
            cookies = self.headers.get('Cookie', '')
            authorized = self.headers.get('X-Workspace-Token') == token or f'workspace={token}' in cookies.split('; ')
            if not authorized:
                self.reply(403, {'error': 'Open this workspace through its Open launcher.'})
            return authorized
        def enter_request(self):
            with self.server.lifecycle:
                if self.server.exiting:
                    self.reply(503, {'error':'Signalhouse is closing. Reopen it from its launcher.'})
                    return False
                self.server.active_requests += 1
                return True
        def leave_request(self):
            with self.server.lifecycle:
                self.server.active_requests -= 1
                self.server.lifecycle.notify_all()
        def do_GET(self):
            if not self.enter_request():
                return
            try:
                return self._dispatch_get()
            finally:
                self.leave_request()
        def _dispatch_get(self):
            if self.path == '/health':
                return self.reply(200, {'product': PRODUCT, 'data_id': identity(home), 'instance': instance_id, 'pid': os.getpid()})
            if self.path.startswith('/open?token='):
                if not secrets.compare_digest(self.path.split('=', 1)[1], token):
                    return self.reply(403, {'error':'Invalid launch token.'})
                self.send_response(303)
                self.send_header('Set-Cookie', f'workspace={token}; HttpOnly; SameSite=Strict; Path=/')
                self.send_header('Location', '/')
                self.end_headers()
                return
            if not self.auth():
                return
            if self.path == '/api/preferences':
                return self.reply(200, read_preferences(home))
            if self.path == '/api/publications':
                try: return self.reply(200, publication_command('list'))
                except (ValueError, OSError, subprocess.TimeoutExpired) as error: return self.reply(503, {'error': str(error)})
            if self.path.startswith('/api/publication-history?key='):
                try:
                    key = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query).get('key', [''])[0]
                    if not re.fullmatch(r'[a-z0-9][a-z0-9._-]{2,127}', key): raise ValueError('Choose a valid saved publication.')
                    return self.reply(200, publication_command('history', key))
                except (ValueError, OSError, subprocess.TimeoutExpired) as error: return self.reply(404, {'error': str(error)})
            if self.path.startswith('/api/publication-asset?'):
                try:
                    query = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)
                    payload, kind = publication_asset(query.get('key', [''])[0], query.get('name', [''])[0])
                    return self.reply(200, payload, kind)
                except (ValueError, OSError, subprocess.TimeoutExpired) as error: return self.reply(404, {'error': str(error)})
            if self.path.startswith('/api/publication?key='):
                try:
                    key = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query).get('key', [''])[0]
                    if not re.fullmatch(r'[a-z0-9][a-z0-9._-]{2,127}', key): raise ValueError('Choose a valid saved publication.')
                    return self.reply(200, publication_command('show', key))
                except (ValueError, OSError, subprocess.TimeoutExpired) as error: return self.reply(404, {'error': str(error)})
            names = {'/creator-library.html':'creator-library.html','/publication-studio.css':'publication-studio.css','/publication-studio.js':'publication-studio.js','/work.css':'work.css','/common.js':'common.js','/companion.js':'companion.js','/companion.css':'companion.css','/restored-skins.css':'restored-skins.css','/assets/broadcast-surface.png':'assets/broadcast-surface.png','/examples/first-value.json':'examples/first-value.json','/':'index.html','/assets/signalhouse.ico':'assets/signalhouse.ico'}
            if self.path not in names:
                return self.reply(404, {'error':'Not found'})
            path = HERE / names[self.path]
            kind = {'html':'text/html; charset=utf-8','js':'text/javascript; charset=utf-8','css':'text/css; charset=utf-8','json':'application/json; charset=utf-8','png':'image/png','ico':'image/x-icon'}[path.suffix[1:]]
            payload = path.read_bytes()

            return self.reply(200, payload, kind)
        def do_POST(self):
            if not self.enter_request():
                return
            try:
                return self._dispatch_post()
            finally:
                self.leave_request()
        def _dispatch_post(self):
            if not self.auth():
                return
            if self.path == '/api/preferences':
                try:
                    length = int(self.headers.get('Content-Length', '0'))
                    if not 0 < length <= 16_384:
                        raise ValueError('Preference request size is invalid.')
                    request = json.loads(self.rfile.read(length))
                    with lock:
                        return self.reply(200, write_preferences(home, request))
                except (ValueError, TypeError, OSError) as error:
                    return self.reply(400, {'error': str(error)})
            if self.path == '/api/native-library':
                try:
                    length = int(self.headers.get('Content-Length', '0'))
                    if not 0 < length <= 128_000:
                        raise ValueError('Request size must be between 1 byte and 128 KB.')
                    request = json.loads(self.rfile.read(length))
                    return self.reply(200, native_library(request.get('path')))
                except (ValueError, KeyError, TypeError, OSError) as error:
                    return self.reply(400, {'error': str(error)})
            if self.path == '/api/lease':
                try:
                    length = int(self.headers.get('Content-Length', '0'))
                    if not 0 < length <= 1024:
                        raise ValueError('Lease request size is invalid.')
                    request = json.loads(self.rfile.read(length))
                    client_id = request.get('client_id') if isinstance(request, dict) else None
                    active = request.get('active') if isinstance(request, dict) else None
                    if not isinstance(client_id, str) or not re.fullmatch(r'[a-f0-9]{32}', client_id) or not isinstance(active, bool):
                        raise ValueError('Lease request is invalid.')
                    now = time.monotonic()
                    with self.server.lifecycle:
                        if active:
                            self.server.leases[client_id] = now
                            self.server.no_clients_since = None
                        else:
                            self.server.leases.pop(client_id, None)
                            if not self.server.leases:
                                self.server.no_clients_since = now
                        self.server.lifecycle.notify_all()
                    return self.reply(200, {'leased': active})
                except (ValueError, TypeError, OSError) as error:
                    return self.reply(400, {'error': str(error)})
            if self.path == '/api/exit':
                try:
                    length = int(self.headers.get('Content-Length', '0'))
                    if length > 1024:
                        raise ValueError('Invalid exit request.')
                    if length:
                        self.rfile.read(length)
                    with self.server.lifecycle:
                        self.server.exiting = True
                        deadline = time.monotonic() + 30
                        while self.server.active_requests > 1:
                            remaining = deadline - time.monotonic()
                            if remaining <= 0:
                                self.server.exiting = False
                                self.server.lifecycle.notify_all()
                                return self.reply(409, {'error':'Another Signalhouse request is still finishing. Try Exit again in a moment.'})
                            self.server.lifecycle.wait(remaining)
                    self.server.stop_event.set()
                    self.reply(200, {'stopping': True, 'instance': instance_id, 'pid': os.getpid()})
                    threading.Thread(target=self.server.shutdown, daemon=True).start()
                    return
                except (ValueError, OSError) as error:
                    return self.reply(400, {'error': str(error)})
            if self.path == '/api/location':
                return self.reply(200, {'path': str(home)})
            if self.path == '/api/browse':
                try:
                    length = int(self.headers.get('Content-Length', '0'))
                    if not 0 < length <= 128_000:
                        raise ValueError('Browse request size is invalid.')
                    request = json.loads(self.rfile.read(length))
                    return self.reply(200, materials.handle(self.path, request))
                except (ValueError, TypeError, OSError) as error:
                    return self.reply(400, {'error': str(error)})
            return self.reply(404, {'error': 'This read-only companion does not offer record editing or material import.'})
    class SignalhouseHTTPServer(ThreadingHTTPServer):
        request_queue_size = 128
    server = SignalhouseHTTPServer(('127.0.0.1', port), Handler)
    server.lifecycle = threading.Condition(threading.RLock())
    server.active_requests = 0
    server.exiting = False
    server.leases = {}
    server.no_clients_since = time.monotonic()
    server.stop_event = threading.Event()
    def last_client_watch():
        while not server.stop_event.wait(1):
            now = time.monotonic()
            stop = False
            with server.lifecycle:
                expired = [client for client, renewed in server.leases.items() if now - renewed > 65]
                for client in expired:
                    server.leases.pop(client, None)
                if not server.leases:
                    if server.no_clients_since is None:
                        server.no_clients_since = now
                    if now - server.no_clients_since >= 90 and server.active_requests == 0 and not server.exiting:
                        server.exiting = True
                        server.stop_event.set()
                        stop = True
                else:
                    server.no_clients_since = None
            if stop:
                threading.Thread(target=server.shutdown, daemon=True).start()
                return
    threading.Thread(target=last_client_watch, name='signalhouse-client-grace', daemon=True).start()
    atomic(home / 'instance.json', {'product':PRODUCT, 'data_id':identity(home), 'port':server.server_port, 'token':token, 'instance':instance_id, 'pid':os.getpid()})
    try:
        server.serve_forever()
    finally:
        server.stop_event.set()
        server.server_close()

def existing(home):
    try:
        meta = json.loads((home / 'instance.json').read_text(encoding='utf-8'))
        response = urllib.request.urlopen(f'http://127.0.0.1:{meta["port"]}/health', timeout=1)
        observed = json.load(response)
        if meta['product'] == PRODUCT and observed['product'] == PRODUCT and observed['data_id'] == identity(home) and observed['instance'] == meta['instance']:
            return meta
    except (OSError, ValueError, KeyError, urllib.error.URLError):
        pass
    return None

def launch(home, no_browser=False):
    home.mkdir(parents=True, exist_ok=True)
    meta = existing(home)
    if not meta:
        gate = home / 'launch.lock'
        for attempt in range(120):
            try:
                descriptor = os.open(gate, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.close(descriptor)
                break
            except FileExistsError:
                meta = existing(home)
                if meta:
                    break
                if time.time() - gate.stat().st_mtime > 30:
                    gate.unlink(missing_ok=True)
                time.sleep(.1)
        else:
            raise RuntimeError('Another launch is taking too long. Inspect workspace.log in the data folder.')
        if not meta:
            try:
                with (home / 'workspace.log').open('ab') as log:
                    subprocess.Popen([sys.executable, str(HERE / 'host.py'), '--serve', '--port', '0', '--data-home', str(home)], stdout=log, stderr=log, creationflags=(0x08000000 if os.name == 'nt' else 0), start_new_session=(os.name != 'nt'))
                for attempt in range(100):
                    meta = existing(home)
                    if meta:
                        break
                    time.sleep(.1)
                if not meta:
                    raise RuntimeError('Workspace did not start. Inspect workspace.log in the data folder.')
            finally:
                gate.unlink(missing_ok=True)
    url = f'http://127.0.0.1:{meta["port"]}/open?token={meta["token"]}'
    if not no_browser:
        webbrowser.open(url)
    print(json.dumps({'product':PRODUCT, 'url':url, 'data_home':str(home), 'pid':meta['pid']}))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--serve', action='store_true')
    parser.add_argument('--no-browser', action='store_true')
    parser.add_argument('--port', type=int, default=0)
    parser.add_argument('--data-home', type=Path)
    args = parser.parse_args()
    try:
        home = validate_data_home(select_home(PRODUCT,args.data_home, args.data_home) if args.data_home else data_home())
        serve(home, args.port) if args.serve else launch(home, args.no_browser)
    except Exception as error:
        print('Unable to open ' + PRODUCT + ': ' + str(error), file=sys.stderr)
        sys.exit(1)


