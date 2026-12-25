"""Optional media acquisition for Archive Loom. No network work happens at import."""
from __future__ import annotations
import argparse
import hashlib
import importlib.metadata
import ipaddress
import json
import math
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
import time
from datetime import datetime, timezone
from urllib.parse import urlsplit, quote
import uuid
from loom_json import loads as strict_json_loads
from runtime_safety import UnsafeRuntime, media_runtime

MEDIA_COMMANDS = {'doctor', 'plan', 'capture', 'recover-plan', 'transcribe', 'frames', 'clip'}
MAX_JSON = 64 * 1024 * 1024
MEDIA_EXT = {'.mp4','.mkv','.webm','.mov','.m4v','.mp3','.m4a','.wav','.ogg','.opus','.flac','.aac','.ogv','.avi'}
# yt-dlp applies re.I to subtitle selectors; explicitly preserve region-tag case.
DEFAULT_CAPTION_LANGUAGES = 'en,en-orig,(?-i:en-[A-Z]{2})'
PAUSED_CAPTURE_STATES = {
    'rate_limited': 'Pause requests. Inspect the diagnostic and caption selection; resume with --retry-failed only after a correction or the rate limit clears.',
    'bot_challenge': 'Pause requests. The provider requires a bot check; resume with --retry-failed only after the access condition changes.',
    'network_unavailable': 'Pause requests. Restore DNS/network connectivity, then resume with --retry-failed.',
}

def caption_languages(value):
    if not isinstance(value,str) or not value or len(value)>160 or any(x in value for x in ('\r','\n')):
        error('INVALID_LANGUAGE: expected a bounded comma-separated language selection')
    parts=[part.strip() for part in value.split(',')]
    if any(not part or part=='-' for part in parts): error('INVALID_LANGUAGE: empty language selector')
    for part in parts:
        try: re.compile(part.removeprefix('-'),re.I)
        except re.error: error('INVALID_LANGUAGE: malformed language expression')
    return ','.join(parts)

def selected_caption_files(raw, info, selection):
    # A resumed directory can contain captions from an older, broader selection.
    # Never allow those stale translations to become this capture's transcript.
    selectors=selection.split(',')
    from loom_capture import language_matches
    requested=info.get('requested_subtitles')
    files=[]
    for path in raw.iterdir():
        if not path.is_file() or path.suffix.lower() not in ('.vtt','.srt') or not path.name.startswith('source.'): continue
        tag=path.name.removeprefix('source.').rsplit('.',1)[0]
        if not language_matches(tag,selectors): continue
        if 'requested_subtitles' in info and (not isinstance(requested,dict) or tag not in requested): continue
        files.append(path)
    platform=info.get('subtitles') or {}
    return sorted(files,key=lambda path:(path.name.removeprefix('source.').rsplit('.',1)[0] not in platform,path.name))

def error(message):
    from loom_core import LoomError
    raise LoomError(message)

def now(): return datetime.now(timezone.utc).isoformat()
def digest_file(path):
    result = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''): result.update(chunk)
    return result.hexdigest()

def json_read(path):
    p = Path(path)
    if p.stat().st_size > MAX_JSON: error('INPUT_TOO_LARGE: metadata exceeds 64 MiB')
    try: return strict_json_loads(p.read_text(encoding='utf-8-sig'))
    except (ValueError, UnicodeError, RecursionError): error('INVALID_JSON: ambiguous or nonfinite metadata; original file retained')

def json_write(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + '.' + uuid.uuid4().hex + '.tmp')
    try:
        temp.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')
        # A Windows reader/scanner can briefly deny delete-sharing. Retry only
        # this local atomic replacement, never the provider request.
        for attempt in range(6):
            try:
                os.replace(temp, path)
                break
            except PermissionError as exc:
                if getattr(exc, 'winerror', None) not in (5, 32, 33) or attempt == 5:
                    raise
                time.sleep(0.1 * (attempt + 1))
    finally:
        if temp.exists(): temp.unlink()

def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,100}', value): error('INVALID_ID: expected a safe record identifier')
    return value

def public_url(value, allow_local=False):
    if not isinstance(value, str) or len(value) > 8192: error('INVALID_URL: expected bounded HTTP(S) URL')
    p = urlsplit(value)
    if p.scheme not in ('https','http') or not p.hostname or p.username or p.password:
        error('INVALID_URL: use HTTP(S) without embedded credentials')
    host = p.hostname.lower().rstrip('.')
    if any(key in p.query.lower() for key in ('password=', 'token=', 'secret=', 'signature=', 'api_key=')):
        error('SECRET_URL: use a public source locator; signed/credential URLs are outside this acquisition path')
    if not allow_local:
        if host == 'localhost' or host.endswith(('.local','.localhost','.internal')): error('LOCAL_URL: local-network acquisition needs --allow-local on the explicit plan')
        try:
            addresses = [ipaddress.ip_address(host)]
        except ValueError:
            # DNS checks are a preflight, not a redirect or network sandbox.
            try: addresses = [ipaddress.ip_address(x[4][0]) for x in socket.getaddrinfo(host, p.port or (443 if p.scheme=='https' else 80), type=socket.SOCK_STREAM)]
            except socket.gaierror: error('DNS_UNAVAILABLE: cannot resolve source host')
        if any(not addr.is_global for addr in addresses): error('LOCAL_URL: private/loopback addresses require an explicitly local plan')
    return value

def version(name):
    try: return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError: return None

def doctor():
    tools = {name: shutil.which(name) for name in ('ffmpeg','ffprobe','deno','node')}
    yt, ejs, whisper = version('yt-dlp'), version('yt-dlp-ejs'), version('openai-whisper')
    try:
        safety={'safe':True,**media_runtime()}
    except (UnsafeRuntime,ImportError) as exc:
        safety={'safe':False,'error':str(exc)}
    return {'runtime_safety':safety,'schema':'archive-loom/doctor-v1','python':sys.version.split()[0], 'python_executable':sys.executable,
        'packages':{'yt-dlp':yt,'yt-dlp-ejs':ejs,'openai-whisper':whisper,'mutagen':version('mutagen')},
        'tools':tools,'core':'available','acquisition':('available' if safety['safe'] else 'unsafe_runtime') if yt else 'missing_yt_dlp',
        'youtube_javascript':'available' if ejs and (tools['deno'] or tools['node']) else 'incomplete',
        'local_asr':'available' if whisper and tools['ffmpeg'] else 'incomplete',
        'media_transform':'available' if tools['ffmpeg'] and tools['ffprobe'] else 'incomplete',
        'notes':['Presence is dependency evidence, not a successful source capture.', 'External tools/models are not bundled or automatically installed.']}

def yt_command(user_agent=None, fresh_anonymous=False):
    if not version('yt-dlp'): error('MISSING_YT_DLP: use the optional media environment described in references/dependencies-and-sources.md, or import supplied files')
    if user_agent is not None and (not isinstance(user_agent,str) or not re.fullmatch(r'[\x20-\x7e]{1,512}',user_agent)):
        error('INVALID_USER_AGENT: expected a single printable HTTP header value')
    if fresh_anonymous and user_agent is not None:
        error('INCOMPATIBLE_OPTIONS: fresh anonymous capture keeps the default User-Agent')
    retries = '0' if fresh_anonymous else '3'
    cmd = [sys.executable,'-m','yt_dlp','--ignore-config','--no-plugin-dirs','--no-remote-components','--no-progress',
        '--socket-timeout','20','--retries',retries,'--fragment-retries',retries,'--extractor-retries',retries,
        '--retry-sleep','http:exp=1:30','--retry-sleep','fragment:exp=1:30','--sleep-requests','3',
        '--sleep-subtitles','5','--sleep-interval','20','--max-sleep-interval','30', '--abort-on-unavailable-fragments']
    if fresh_anonymous: cmd += ['--no-cache-dir','--no-cookies','--no-cookies-from-browser']
    if user_agent is not None: cmd += ['--user-agent',user_agent]
    try: cmd += media_runtime()['javascript']
    except (UnsafeRuntime,ImportError) as exc:error('UNSAFE_MEDIA_RUNTIME: '+str(exc))
    return cmd

def run_process(cmd, timeout=180):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout, shell=False)
    except subprocess.TimeoutExpired:
        error('PROCESS_TIMEOUT: operation stopped at its time bound; partial artifacts retained')
    except OSError as exc:
        error('PROCESS_UNAVAILABLE: '+type(exc).__name__)

def run_acquisition(cmd, timeout=180):
    from loom_acquisition import acquisition_lane
    with acquisition_lane():
        return run_process(cmd, timeout=timeout)


def http_statuses(output):
    # A video ID, signed URL or local filename containing 429 is not an HTTP error.
    text=re.sub(r'https?://\S+','[URL]',output,flags=re.I)
    return sorted({int(code) for code in re.findall(r'\bHTTP(?:/\d(?:\.\d)?)?\s+(?:Error\s*:?\s*|status(?:\s+code)?\s*:?\s*)?([45]\d\d)\b',text,re.I)})

def failure_kind(output):
    low = re.sub(r'https?://\S+','[URL]',output,flags=re.I).lower()
    if 'sign in to confirm' in low and ('bot' in low or 'robot' in low): return 'bot_challenge'
    if 429 in http_statuses(output) or 'too many requests' in low: return 'rate_limited'
    if any(x in low for x in ('dns_unavailable:', 'getaddrinfo failed', 'name or service not known', 'temporary failure in name resolution', 'failed to resolve', 'nodename nor servname')): return 'network_unavailable'
    if 'sign in' in low or 'login' in low or 'private video' in low: return 'access_required'
    if 'drm' in low: return 'restricted_media'
    if 'unsupported url' in low: return 'unsupported_source'
    if 'not available' in low or 'removed' in low: return 'unavailable'
    return 'capture_failed'

def capture_diagnostic(output='', returncode=None, reason=None, phase=None):
    # Store only reviewed codes and fixed messages. Raw output can contain signed
    # stream URLs, cookies, headers and local paths; retain its hash, not its text.
    kind=reason or ('succeeded' if returncode==0 else failure_kind(output))
    messages={
        'succeeded':'Downloader completed.',
        'rate_limited':'Provider returned HTTP 429 or Too Many Requests; the underlying cause is not established.',
        'bot_challenge':'Provider requested sign-in to confirm the client is not a bot.',
        'network_unavailable':'DNS or network name resolution failed.',
        'access_required':'This source requires access or authentication.',
        'restricted_media':'The source reports restricted media.',
        'unsupported_source':'The downloader does not support this source.',
        'unavailable':'The source is unavailable or removed.',
        'process_timeout':'The capture process exceeded its time bound; partial files were retained.',
        'process_unavailable':'The capture process could not be started.',
        'invalid_metadata':'The downloader returned invalid metadata.',
        'capture_failed':'Capture failed without a recognized provider response.',
    }
    if kind not in messages: kind='capture_failed'
    if phase is None:
        errors=[line.lower() for line in output.splitlines() if line.lstrip().startswith('ERROR:')]
        detail=errors[-1] if errors else ''
        phase=('captions' if any(x in detail for x in ('subtitle','caption')) else
               'media' if any(x in detail for x in ('video data','audio data','fragment')) else
               'metadata' if any(x in detail for x in ('webpage','player api','player response')) else 'unknown')
    track=re.search(r"Unable to download video subtitles for ['\"]([A-Za-z0-9_-]{1,64})['\"]",output)
    return {'returncode':returncode,'reason':kind,'phase':phase,'http_statuses':http_statuses(output),
        'caption_tag':track.group(1) if track else None,
        'message':messages[kind],'stderr_sha256':hashlib.sha256(output.encode()).hexdigest()}

def safe_metadata(info):
    # Retain a reviewed allowlist, never signed stream URLs, cookies, raw formats, or headers.
    allowed = ('id','title','description','uploader','channel','channel_id','duration','upload_date','release_date',
        'timestamp','webpage_url','extractor','extractor_key','language','categories','tags','episode','episode_number','season_number','is_live','live_status')
    out = {k: info[k] for k in allowed if info.get(k) is not None}
    for key in ('webpage_url',):
        if key in out:
            p = urlsplit(str(out[key]))
            if p.scheme not in ('http','https') or p.username or p.password: out.pop(key)
    return out

def flatten_entries(data, parent_url, seen=None, depth=0, parent_ie="", in_collection=False):
    if depth > 12: error('PLAYLIST_DEPTH: nested collection exceeds supported depth')
    seen = seen if seen is not None else set()
    parent_ie=(data.get('ie_key') or data.get('extractor_key') or data.get('extractor') or parent_ie) if isinstance(data,dict) else parent_ie
    if isinstance(data, dict) and data.get('entries') is not None:
        for entry in data['entries']:
            if entry: yield from flatten_entries(entry, parent_url, seen, depth+1, parent_ie, True)
        return
    if not isinstance(data, dict): return
    url = data.get('webpage_url') or data.get('original_url') or data.get('url')
    ie = data.get('ie_key') or data.get('extractor_key') or data.get('extractor') or parent_ie
    source_id = str(data.get('id') or '')
    if 'archiveorg' in ie.lower() and '/' in source_id:
        url='https://archive.org/details/'+quote(source_id,safe='/')
    if not url or not str(url).startswith(('http://','https://')):
        if 'youtube' in ie.lower() and re.fullmatch(r'[A-Za-z0-9_-]{11}', source_id): url = 'https://www.youtube.com/watch?v='+source_id
        elif 'archiveorg' in ie.lower() and '/' in source_id: url='https://archive.org/details/'+quote(source_id,safe='/')
        elif not in_collection and data.get('_type') not in ('url','url_transparent'): url = parent_url
        else: url=''  # Keep an explicit gap; a collection URL is not a unique recording locator.
    identity = str(ie)+':'+(source_id or str(url))
    if identity in seen: return
    seen.add(identity)
    yield {'id':'item-'+hashlib.sha256(identity.encode()).hexdigest()[:16], 'extractor':ie,'remote_id':source_id,
        'url':str(url),'title':str(data.get('title') or source_id or url), 'duration':data.get('duration'),
        'live_status':data.get('live_status'), 'status':'pending','attempts':0,'source_id':None}

def make_plan(vault, url, mode='captions', language=DEFAULT_CAPTION_LANGUAGES, limit=25, all_items=False, allow_local=False):
    url = public_url(url, allow_local)
    if mode not in ('captions','video','audio'): error('INVALID_MODE')
    if limit < 1 or limit > 100000: error('INVALID_LIMIT: choose 1 through 100000')
    language=caption_languages(language)
    cmd = yt_command()+['--flat-playlist','--dump-single-json','--skip-download','--ignore-no-formats-error']
    if not all_items: cmd += ['--playlist-end',str(limit)]
    cmd += ['--',url]
    result = run_acquisition(cmd, timeout=600 if all_items else 180)
    if result.returncode: error('ENUMERATION_'+failure_kind(result.stderr).upper()+': no complete plan was created')
    if len(result.stdout.encode()) > MAX_JSON: error('ENUMERATION_TOO_LARGE: use a narrower tab/playlist')
    try: data = strict_json_loads(result.stdout)
    except (ValueError,TypeError): error('INVALID_ENUMERATION: extractor returned invalid metadata')
    entries = list(flatten_entries(data,url))
    if not all_items: entries = entries[:limit]
    locator_counts={}
    for entry in entries: locator_counts[entry['url']]=locator_counts.get(entry['url'],0)+1
    for entry in entries:
        try: public_url(entry['url'],allow_local)
        except Exception: entry['status']='unsupported_locator'
        if locator_counts.get(entry['url'],0)>1: entry['status']='unsupported_locator'; entry['reason']='ambiguous_collection_locator'
        if entry.get('live_status') in ('is_live','is_upcoming'): entry['status']='skipped_live'
    plan_id = 'job-'+uuid.uuid4().hex[:16]
    plan = {'schema':'archive-loom/capture-plan-v1','id':plan_id,'url':url,'title':data.get('title') or url,
        'created_at':now(),'updated_at':now(),'mode':mode,'language':language,'allow_local':allow_local,
        'selection':'all_enumerated' if all_items else 'bounded_first_items', 'limit':None if all_items else limit,
        'enumeration_complete':bool(all_items or data.get('_type') not in ('playlist','multi_video')),
        'requested_count':len(entries),'items':entries,'yt_dlp_version':version('yt-dlp'),'status':'ready'}
    json_write(vault._inside('.archive-loom/jobs/'+plan_id+'.json'),plan)
    return {'plan_id':plan_id,'items':len(entries),'mode':mode,'selection':plan['selection'],
        'enumeration_complete':plan['enumeration_complete'],'status':'ready' if entries else 'empty',
        'next':'capture --plan '+plan_id+' --batch 5','note':'Collection completeness means returned enumeration only; private/deleted/history-absent entries can remain unavailable.'}

def media_duration(path):
    exe = shutil.which('ffprobe')
    if not exe: return None
    result = run_process([exe,'-v','error','-show_entries','format=duration','-of','json',str(path)],30)
    if result.returncode: return None
    try:
        value=float(strict_json_loads(result.stdout)['format']['duration'])
        return value if math.isfinite(value) and value>=0 else None
    except (ValueError,KeyError,TypeError): return None

def source_record(value):
    if isinstance(value,dict):
        if 'id' in value: return value
        if isinstance(value.get('source'),dict): return value['source']
    error('CORE_INTERFACE: import did not return source record')

def reusable_capture(vault, item, plan):
    """Return verified retained evidence for an exact locator, without network work."""
    from loom_core import LoomError
    for source in vault.state.get('sources',{}).values():
        if source.get('url') != item.get('url') or not item.get('url'): continue
        try:
            metadata=source.get('metadata') or {}
            if metadata.get('capture_mode') != plan.get('mode'): continue
            language=metadata.get('language')
            if not isinstance(language,str) or not language: continue
            from loom_capture import language_matches
            if not language_matches(language,plan['language'].split(',')): continue
            if not isinstance(source.get('cues'),list) or not source['cues']: continue
            if not vault._inside(source.get('transcript_path')).is_file(): continue
            roles=['transcript'] if plan['mode']=='captions' else ['media','transcript']
            components=source.get('components') or {}
            verified={}
            for role in roles:
                component=components.get(role) or {}
                path=vault._inside(component.get('path'))
                expected=component.get('sha256')
                if not isinstance(expected,str) or not re.fullmatch(r'[0-9a-f]{64}',expected): break
                if role=='transcript' and path.suffix.lower() not in ('.vtt','.srt'): break
                if role=='media' and path.suffix.lower() not in MEDIA_EXT: break
                if role=='media' and source.get('media_path')!=component['path']: break
                if not path.is_file() or not path.stat().st_size or digest_file(path)!=expected: break
                verified[role]={'path':component['path'],'sha256':expected}
            if len(verified)!=len(roles): continue
            return {'kind':'verified_existing_source','source_id':identifier(source['id']),
                'source_revision':source['revision'],'source_sha256':source['sha256'],
                'capture_plan':metadata.get('capture_plan'),'verified_at':now(),'components':verified}
        except (LoomError,OSError,ValueError,TypeError,KeyError,AttributeError):
            # Unverifiable retained evidence falls back to ordinary acquisition.
            continue
    return None

def validate_plan(plan, plan_id):
    if not isinstance(plan, dict) or plan.get('schema') != 'archive-loom/capture-plan-v1' or plan.get('id') != plan_id:
        error('INVALID_PLAN: expected this capture plan object')
    if plan.get('mode') not in ('captions','audio','video') or not isinstance(plan.get('items'), list):
        error('INVALID_PLAN: mode and items are required')
    caption_languages(plan.get('language'))
    seen=set()
    states={'pending','interrupted','running','completed','failed','missing_captions','rate_limited','unsupported_locator','skipped_live'}
    for item in plan['items']:
        if not isinstance(item,dict): error('INVALID_PLAN: item must be an object')
        identity=identifier(item.get('id'))
        if identity in seen or item.get('status') not in states or not isinstance(item.get('url'),str) or type(item.get('attempts',0)) is not int or item.get('attempts',0)<0:
            error('INVALID_PLAN: duplicate item, invalid status, locator or attempt count')
        seen.add(identity)
    return plan


def capture_batch(vault, plan_id, batch=5, retry_failed=False, language=None, user_agent=None, fresh_anonymous=False):
    identifier(plan_id)
    if fresh_anonymous and user_agent is not None:
        error('INCOMPATIBLE_OPTIONS: fresh anonymous capture keeps the default User-Agent')
    if batch < 1 or batch > 1000: error('INVALID_BATCH: choose 1 through 1000')
    job_path = vault._inside('.archive-loom/jobs/'+plan_id+'.json')
    if not job_path.is_file(): error('UNKNOWN_PLAN')
    lock = job_path.with_suffix('.lock')
    try: lock_fd = os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    except FileExistsError: error('JOB_BUSY: another capture may be using this plan; recover-plan checks its recorded owner before recovery')
    os.write(lock_fd,json.dumps({'pid':os.getpid(),'created_at':now()}).encode()); os.close(lock_fd)
    try:
        plan = json_read(job_path)
        validate_plan(plan, plan_id)
        if language is not None:
            plan['language']=caption_languages(language)
            plan['updated_at']=now(); json_write(job_path,plan)
        caption_languages(plan['language'])
        if plan.get('status') in PAUSED_CAPTURE_STATES and not retry_failed:
            return {'plan_id':plan_id,'status':plan['status'],'processed':0,'language':plan['language'],
                'next':PAUSED_CAPTURE_STATES[plan['status']]}
        allowed = {'pending','interrupted'} | ({'failed','missing_captions','rate_limited'} if retry_failed else set())
        selected = [item for item in plan['items'] if item.get('status') in allowed][:batch]
        events=[]
        for item in selected:
            item_id = identifier(item['id'])
            reuse=reusable_capture(vault,item,plan)
            if reuse:
                item.update(status='completed',source_id=reuse['source_id'],completed_at=now(),reuse=reuse)
                item.pop('reason',None); item.pop('last_diagnostic',None)
                item['artifacts']={'media':'media' in reuse['components'],'captions':1,'source_id':reuse['source_id']}
                events.append({'id':item_id,'status':'completed','source_id':reuse['source_id'],'reuse':reuse})
                plan['updated_at']=now(); json_write(job_path,plan)
                continue
            if plan.get('mode')=='video' and not shutil.which('ffmpeg'):
                error('MISSING_FFMPEG: full best-quality video may need audio/video merging; install an external ffmpeg or choose captions/audio')
            item['status']='running'; item['attempts']=int(item.get('attempts',0))+1
            item.pop('reason',None); item.pop('last_diagnostic',None); item.pop('reuse',None)
            item.pop('caption_request',None)
            item['started_at']=now(); plan['updated_at']=now(); json_write(job_path,plan)
            report=None
            try:
                raw = vault._inside('.archive-loom/captures/'+plan_id+'/'+item_id)
                raw.mkdir(parents=True,exist_ok=True)
                report=raw/('caption-request-'+str(item['attempts'])+'.json')
                caption_dir=raw/('captions-'+str(item['attempts']))
                caption_dir.mkdir(parents=True,exist_ok=True)
                base=yt_command(user_agent,fresh_anonymous=fresh_anonymous)
                cmd = [sys.executable,str(Path(__file__).with_name('loom_capture.py')),'--loom-request-report',str(report)]+base[3:]+['--no-playlist','--dump-single-json','--no-simulate','--write-subs','--write-auto-subs',
                    '--sub-langs',plan['language']+',-live_chat','--sub-format','vtt/srt/best',
                    '--paths',str(raw),'--paths','subtitle:'+str(caption_dir),'-o','source.%(ext)s','--no-overwrites']
                if plan['mode']=='captions': cmd += ['--skip-download']
                elif plan['mode']=='audio': cmd += ['-f','ba/b']
                else: cmd += ['-f','bv*+ba/b']
                cmd += ['--',public_url(item['url'],plan.get('allow_local',False))]
                result=run_acquisition(cmd,timeout=1800 if plan['mode']!='captions' else 240)
                item['last_diagnostic']=capture_diagnostic(result.stderr,result.returncode)
                if report.is_file():
                    item['caption_request']=json_read(report)
                    item['last_diagnostic']['caption_request']=str(report.relative_to(vault.root))
                if result.returncode:
                    kind=failure_kind(result.stderr)
                    item['status']='rate_limited' if kind=='rate_limited' else 'failed'; item['reason']=kind
                    events.append({'id':item_id,'status':item['status'],'reason':kind,'diagnostic':item['last_diagnostic']})
                    if kind in PAUSED_CAPTURE_STATES:
                        plan['status']=kind; json_write(job_path,plan); break
                    continue
                if len(result.stdout.encode())>MAX_JSON: error('METADATA_TOO_LARGE')
                info=strict_json_loads(result.stdout) if result.stdout.strip() else {'title':item['title'],'webpage_url':item['url']}
                while info.get('entries'):
                    info=next((entry for entry in info['entries'] if entry),{})
                meta=safe_metadata(info); json_write(raw/'metadata.safe.json',meta)
                captions=selected_caption_files(caption_dir,info,plan['language'])
                media=sorted([p for p in raw.iterdir() if p.suffix.lower() in MEDIA_EXT and not p.name.endswith('.part')],key=lambda p:p.stat().st_size,reverse=True)
                selected_caption=captions[0] if captions else None
                caption_language=selected_caption.name.removeprefix('source.').rsplit('.',1)[0] if selected_caption else None
                caption_origin=('platform_caption' if caption_language in (info.get('subtitles') or {}) else 'platform_automatic') if selected_caption else None
                metadata={'platform':meta.get('extractor_key') or item.get('extractor'), 'channel':meta.get('channel') or meta.get('uploader'),
                    'duration':meta.get('duration'),'caption_origin':caption_origin,'language':caption_language,
                    'capture_mode':plan['mode'],'capture_plan':plan_id,'caption_count':len(captions),
                    'description':meta.get('description',''),'source_metadata':meta,
                    'caption_request':item.get('caption_request')}
                if item.get('source_id'): metadata['source_id']=item['source_id']
                if selected_caption: metadata['transcript_path']=str(selected_caption)
                published=meta.get('upload_date') or meta.get('release_date')
                if isinstance(published,str) and re.fullmatch(r'\d{8}',published): published=published[:4]+'-'+published[4:6]+'-'+published[6:]
                if media:
                    primary=media[0]; origin='platform_media'
                    if metadata.get('duration') is None: metadata['duration']=media_duration(primary)
                elif selected_caption:
                    primary=selected_caption; origin=caption_origin
                else:
                    primary=raw/'metadata-only.txt'
                    if not primary.exists(): primary.write_text('Metadata only. No transcript was available.\n\n'+str(meta.get('title') or item['title'])+'\n'+str(meta.get('description','')),encoding='utf-8')
                    origin='platform_metadata'; metadata['stage']='captured_without_captions'; metadata['no_transcript']=True
                imported=source_record(vault.import_source(primary,title=meta.get('title') or item['title'],url=item['url'],
                    topics=meta.get('categories') or [],origin=origin,published_at=published,metadata=metadata))
                item['source_id']=imported['id']; item['completed_at']=now()
                if plan['mode']!='captions' and not media:
                    item['status']='failed'; item['reason']='requested_media_absent'
                elif not captions: item['status']='missing_captions'
                else: item['status']='completed'
                item['artifacts']={'media':bool(media),'captions':len(captions),'source_id':imported['id']}
                events.append({'id':item_id,'status':item['status'],'source_id':imported['id']})
            except KeyboardInterrupt:
                item['status']='interrupted'; json_write(job_path,plan); raise
            except Exception as exc:
                code=str(exc).split(':',1)[0]
                kind={'DNS_UNAVAILABLE':'network_unavailable','PROCESS_TIMEOUT':'process_timeout',
                    'PROCESS_UNAVAILABLE':'process_unavailable','METADATA_TOO_LARGE':'invalid_metadata'}.get(code,'capture_failed')
                if isinstance(exc,(json.JSONDecodeError,UnicodeError)): kind='invalid_metadata'
                item['status']='failed'; item['reason']=kind
                item['last_diagnostic']=capture_diagnostic(reason=kind,phase='preflight' if code=='DNS_UNAVAILABLE' else 'unknown')
                events.append({'id':item_id,'status':'failed','reason':kind,'diagnostic':item['last_diagnostic']})
                if kind in PAUSED_CAPTURE_STATES: break
            finally:
                if report and report.is_file():
                    item['caption_request']=json_read(report)
                    if item.get('last_diagnostic'):
                        item['last_diagnostic']['caption_request']=str(report.relative_to(vault.root))
                if item['status']=='running': item['status']='interrupted'
                plan['updated_at']=now(); json_write(job_path,plan)
        counts={}
        for item in plan['items']: counts[item['status']]=counts.get(item['status'],0)+1
        pause=next((item.get('reason') for item in plan['items'] if item['status'] in ('failed','rate_limited') and item.get('reason') in PAUSED_CAPTURE_STATES),None)
        if pause: plan['status']=pause
        elif counts.get('pending') or counts.get('interrupted'): plan['status']='incomplete'
        elif counts.get('failed') or counts.get('missing_captions') or counts.get('rate_limited') or counts.get('unsupported_locator'): plan['status']='complete_with_gaps'
        else: plan['status']='complete'
        plan['updated_at']=now(); json_write(job_path,plan)
        return {'plan_id':plan_id,'status':plan['status'],'processed':len(events),'counts':counts,'events':events,'language':plan['language'],
            'next':PAUSED_CAPTURE_STATES[pause] if pause else (('capture --plan '+plan_id+' --batch '+str(batch)) if counts.get('pending') or counts.get('interrupted') else 'task for pending source interpretation')}
    finally:
        if lock.exists(): lock.unlink()

def process_is_alive(pid):
    if not isinstance(pid,int) or pid<1: error('INVALID_LOCK: missing process identity; inspect manually')
    if os.name=='nt':
        import ctypes
        from ctypes import wintypes
        kernel=ctypes.WinDLL('kernel32',use_last_error=True)
        kernel.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD]
        kernel.OpenProcess.restype=wintypes.HANDLE
        kernel.GetExitCodeProcess.argtypes=[wintypes.HANDLE,ctypes.POINTER(wintypes.DWORD)]
        kernel.CloseHandle.argtypes=[wintypes.HANDLE]
        handle=kernel.OpenProcess(0x1000,False,pid)
        if not handle:
            return ctypes.get_last_error()!=87  # Invalid parameter means PID no longer exists; ambiguity stays busy.
        try:
            code=wintypes.DWORD()
            if not kernel.GetExitCodeProcess(handle,ctypes.byref(code)): return True
            return code.value==259
        finally: kernel.CloseHandle(handle)
    try: os.kill(pid,0); return True
    except ProcessLookupError: return False
    except PermissionError: return True

def recover_plan(vault,plan_id):
    identifier(plan_id)
    path=vault._inside('.archive-loom/jobs/'+plan_id+'.json')
    if not path.is_file(): error('UNKNOWN_PLAN')
    lock=path.with_suffix('.lock')
    if lock.exists():
        owner=json_read(lock)
        if process_is_alive(owner.get('pid')): error('JOB_BUSY: recorded owner is alive or cannot be safely ruled out')
        lock.unlink()
    try: fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    except FileExistsError: error('JOB_BUSY: another operation acquired this plan')
    os.write(fd,json.dumps({'pid':os.getpid(),'created_at':now()}).encode()); os.close(fd)
    try:
        plan=json_read(path)
        validate_plan(plan, plan_id)
        recovered=0
        for item in plan['items']:
            if item.get('status')=='running': item['status']='interrupted'; recovered+=1
        if recovered: plan['status']='incomplete'
        plan['updated_at']=now(); json_write(path,plan)
        return {'plan_id':plan_id,'status':'recovered','interrupted_items':recovered,'next':'capture --plan '+plan_id+' --batch 5'}
    finally:
        if lock.exists(): lock.unlink()

def get_media(vault, source_id):
    identifier(source_id)
    source=vault.state.get('sources',{}).get(source_id)
    if not source: error('UNKNOWN_SOURCE')
    relative=source.get('media_path')
    if not relative: error('NO_MEDIA: this source has no preserved local recording')
    path=vault._inside(relative).resolve()
    try: path.relative_to(vault.root.resolve())
    except ValueError: error('UNSAFE_MEDIA_PATH')
    if not path.is_file(): error('MISSING_MEDIA: source record exists but media bytes are unavailable')
    component=(source.get('components') or {}).get('media') or {}
    if component.get('path') != relative or not isinstance(component.get('sha256'),str) or digest_file(path) != component['sha256']:
        error('MEDIA_DIGEST_MISMATCH: retained bytes no longer match the source; restore the known original or import a deliberate revision before creating derivatives')
    return source,path

def transcribe_source(vault, source_id, model='base', model_dir=None, download_model=False):
    source,path=get_media(vault,source_id)
    if not version('openai-whisper'): error('MISSING_WHISPER: optional local ASR is not installed')
    if not shutil.which('ffmpeg'): error('MISSING_FFMPEG: local ASR needs audio decoding')
    import whisper
    if model not in whisper.available_models(): error('INVALID_MODEL: use an official named Whisper checkpoint')
    target=Path(model_dir).expanduser().resolve() if model_dir else vault._inside('.archive-loom/models')
    checkpoint=target/Path(urlsplit(whisper._MODELS[model]).path).name
    if not checkpoint.is_file() and not download_model: error('MODEL_NOT_CACHED: --download-model explicitly permits initial model download')
    if checkpoint.is_file():
        expected=whisper._MODELS[model].split('/')[-2]
        if digest_file(checkpoint)!=expected: error('MODEL_DIGEST_MISMATCH: cached checkpoint failed identity check; no automatic replacement')
    target.mkdir(parents=True,exist_ok=True)
    instance=whisper.load_model(model,device='cpu',download_root=str(target))
    result=instance.transcribe(str(path),word_timestamps=True,fp16=False,verbose=False)
    result['archive_loom_asr']={'model':model,'package_version':version('openai-whisper'),'checkpoint_sha256':digest_file(checkpoint),'device':'cpu','created_at':now()}
    out=vault._inside('.archive-loom/transcriptions/'+source_id+'-'+uuid.uuid4().hex[:8]+'.json')
    json_write(out,result)
    record=source_record(vault.import_source(out,title=source['title'],url=source.get('url'),topics=source.get('topics'),origin='local_asr',
        published_at=source.get('published_at'),metadata={'source_id':source_id,'duration':source.get('duration'),'asr':result['archive_loom_asr']}))
    return {'source_id':record['id'],'status':'transcribed','model':model,'review':'unreviewed_machine_transcription'}

def number(value,name):
    try: result=float(value)
    except (TypeError,ValueError): error('INVALID_TIME: '+name)
    if not math.isfinite(result) or result<0: error('INVALID_TIME: '+name)
    return result

def transform_media(vault, source_id, operation, times=None, start=None, end=None):
    source,path=get_media(vault,source_id)
    exe=shutil.which('ffmpeg')
    if not exe: error('MISSING_FFMPEG: install/discover external ffmpeg for media extraction')
    duration=source.get('duration') or media_duration(path)
    if operation == 'frames':
        chosen=[number(x,'frame time') for x in (times or '').split(',') if x.strip()]
        if not 1<=len(chosen)<=40: error('FRAME_LIMIT: request 1 through 40 deliberate timestamps')
        if duration is not None and any(x>duration for x in chosen): error('TIME_OUT_OF_RANGE')
    elif operation == 'clip':
        a,b=number(start,'start'),number(end,'end')
        if b<=a or (duration is not None and b>duration+0.1): error('INVALID_INTERVAL')
    else: error('UNKNOWN_MEDIA_OPERATION')
    outdir=vault._inside('Archive Loom/Selections/'+source_id+'-'+uuid.uuid4().hex[:10])
    outdir.mkdir(parents=True,exist_ok=False)
    outputs=[]
    receipt={'schema':'archive-loom/media-selection-v1','source_id':source_id,'source_sha256':source['sha256'],
        'media_sha256':source['components']['media']['sha256'],'operation':operation,'created_at':now(),
        'status':'in_progress','outputs':outputs,'interpretation':'not_performed'}
    json_write(outdir/'selection.json',receipt)
    try:
        if operation=='frames':
            for index,t in enumerate(chosen):
                target=outdir/(str(index+1).zfill(3)+'-'+str(t).replace('.','_')+'.jpg')
                result=run_process([exe,'-hide_banner','-loglevel','error','-nostdin','-n','-ss',str(t),'-i',str(path),'-frames:v','1','-q:v','2',str(target)],90)
                if result.returncode or not target.is_file() or not target.stat().st_size:
                    error('FRAME_EXTRACTION_FAILED')
                outputs.append({'path':target.relative_to(vault.root).as_posix(),'start':t,'end':t,'sha256':digest_file(target)})
                json_write(outdir/'selection.json',receipt)
        else:
            video=path.suffix.lower() in {'.mp4','.mkv','.webm','.mov','.m4v','.ogv','.avi'}
            target=outdir/('clip.mp4' if video else 'clip.m4a')
            cmd=[exe,'-hide_banner','-loglevel','error','-nostdin','-n','-ss',str(a),'-i',str(path),'-t',str(b-a)]
            cmd+=['-c:v','libx264','-preset','fast','-c:a','aac','-movflags','+faststart'] if video else ['-vn','-c:a','aac']
            result=run_process(cmd+[str(target)],max(90,min(1800,int((b-a)*3))))
            if result.returncode or not target.is_file() or not target.stat().st_size: error('CLIP_EXTRACTION_FAILED')
            outputs.append({'path':target.relative_to(vault.root).as_posix(),'start':a,'end':b,'sha256':digest_file(target)})
        # Recheck after processing as well: no derivative may cite changed media.
        get_media(vault,source_id)
        receipt['status']='extracted';json_write(outdir/'selection.json',receipt)
    except BaseException as exc:
        receipt['status']='partial' if outputs else 'failed'
        receipt['failure']=str(exc).split(':',1)[0][:100]
        json_write(outdir/'selection.json',receipt)
        if isinstance(exc,(KeyboardInterrupt,SystemExit)): raise
        error('SELECTION_INCOMPLETE: inspect retained receipt '+str(outdir/'selection.json')+'; no completed interpretation was recorded')
    body='Source: '+source['title']+'\n\n'+ '\n'.join('![[%s]]\nTime: %s–%s seconds.'%(x['path'],x['start'],x['end']) for x in outputs)
    artifact=vault.compose({'kind':'source-packet','title':('Selected frames — ' if operation=='frames' else 'Clip — ')+source['title'],
        'body':body,'source_ids':[source_id],'concept_ids':[],'source_hashes':{source_id:source['sha256']}})
    return {'status':'extracted','source_id':source_id,'outputs':outputs,'artifact':artifact,'receipt':str(outdir/'selection.json'),
        'interpretation':'Inspect selected visuals/audio before making content claims.'}


def add_commands(subparsers):
    subparsers.add_parser('doctor',help='Read optional tool availability; install nothing')
    p=subparsers.add_parser('plan',help='Enumerate a public video/channel/feed into a resumable queue')
    p.add_argument('url'); p.add_argument('--limit',type=int,default=25); p.add_argument('--all',action='store_true',dest='all_items')
    p.add_argument('--mode',choices=['captions','video','audio'],default='captions'); p.add_argument('--language',default=DEFAULT_CAPTION_LANGUAGES)
    p.add_argument('--allow-local',action='store_true',help='Explicitly permit a supplied local-network/owned fixture URL')
    p=subparsers.add_parser('capture',help='Run the next bounded batch of an existing plan')
    p.add_argument('--plan',required=True); p.add_argument('--batch',type=int,default=5); p.add_argument('--retry-failed',action='store_true')
    p.add_argument('--language',help='Update the saved caption selection for this and later batches; keeps completed items and files')
    session=p.add_mutually_exclusive_group()
    session.add_argument('--user-agent',help='Use a specific User-Agent for this capture batch only; does not load browser cookies')
    session.add_argument('--fresh-anonymous',action='store_true',help='Ignore disk cache, disable cookie sources and internal retries for this batch; keep the default User-Agent and network route')
    p=subparsers.add_parser('recover-plan',help='Recover a capture plan after checking its recorded process has stopped')
    p.add_argument('--plan',required=True)
    p=subparsers.add_parser('transcribe',help='Create local machine transcription of preserved media')
    p.add_argument('--source',required=True); p.add_argument('--model',default='base'); p.add_argument('--model-dir'); p.add_argument('--download-model',action='store_true')
    p=subparsers.add_parser('frames',help='Extract specified source frames without altering the recording')
    p.add_argument('--source',required=True); p.add_argument('--times',required=True)
    p=subparsers.add_parser('clip',help='Create a source-linked excerpt from preserved media')
    p.add_argument('--source',required=True); p.add_argument('--start',type=float,required=True); p.add_argument('--end',type=float,required=True)

def run_command(args):
    if args.command=='doctor': return doctor()
    from loom_core import Vault
    vault=Vault(args.vault)
    if args.command=='plan': return make_plan(vault,args.url,args.mode,args.language,args.limit,args.all_items,args.allow_local)
    if args.command=='capture': return capture_batch(vault,args.plan,args.batch,args.retry_failed,args.language,args.user_agent,args.fresh_anonymous)
    if args.command=='recover-plan': return recover_plan(vault,args.plan)
    if args.command=='transcribe': return transcribe_source(vault,args.source,args.model,args.model_dir,args.download_model)
    if args.command=='frames': return transform_media(vault,args.source,'frames',times=args.times)
    if args.command=='clip': return transform_media(vault,args.source,'clip',start=args.start,end=args.end)
    error('UNKNOWN_MEDIA_COMMAND')
