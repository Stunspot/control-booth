"""Render one Voice Creation segment through a running local VoiceStudio app."""
import argparse
import json
import pathlib
import re
import subprocess
import sys
import urllib.parse
import urllib.request
import wave

VOICE = pathlib.Path(__file__).with_name('voice.py')

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ValueError('VoiceStudio redirected the request; inspect the local service')

OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())

def base_url(value):
    p = urllib.parse.urlsplit(value)
    if (p.scheme != 'http' or p.hostname not in ('127.0.0.1', '::1', 'localhost')
            or p.username or p.password or p.path not in ('', '/') or p.query or p.fragment):
        raise ValueError('Use an HTTP loopback URL without credentials, path, query or fragment')
    return value.rstrip('/')

def get_json(base, endpoint):
    with OPENER.open(base + endpoint, timeout=30) as response:
        return json.load(response)

def helper(*args):
    result = subprocess.run([sys.executable, str(VOICE), *map(str, args)],
                            capture_output=True, text=True, encoding='utf-8')
    if result.returncode:
        raise ValueError(result.stderr or result.stdout)
    return json.loads(result.stdout)

def check(base):
    health = get_json(base, '/health')
    match = re.match(r'^(\d+)\.(\d+)\.(\d+)(?:$|[-+])', str(health.get('version', '')))
    if health.get('status') != 'ok' or not match or tuple(map(int, match.groups())) < (0, 5, 6):
        raise ValueError('Require healthy VoiceStudio 0.5.6+ for instruction forwarding')
    catalog = get_json(base, '/v1/audio/voices')
    engine = next((e for e in catalog.get('engines', []) if e.get('id') == 'cosyvoice'), None)
    if not engine or engine.get('available') is not True:
        raise ValueError('Install/configure CosyVoice in VoiceStudio before rendering')
    profiles = [v for v in catalog.get('voices', []) if v.get('type') == 'profile']
    return {'health': health, 'profiles': profiles,
            'engine': {k: engine.get(k) for k in ('id', 'available', 'routing_status', 'routing_reason')}}

def render(base, job, segment, out):
    out = pathlib.Path(out).resolve()
    handoff, receipt = out.with_suffix('.handoff.json'), out.with_suffix('.receipt.json')
    if len({out, handoff, receipt}) != 3 or any(p.exists() for p in (out, handoff, receipt)):
        raise ValueError('Choose a fresh WAV filename; audio, handoffs and receipts are preserved')
    if out.suffix.lower() != '.wav':
        raise ValueError('Output must end in .wav')
    out.parent.mkdir(parents=True, exist_ok=True)
    helper('handoff', job, segment, '--out', handoff)
    h = json.loads(handoff.read_text(encoding='utf-8'))
    r, b = h['request'], h['request']['backend']
    if (b['name'] != 'external' or b['route_id'] != 'voicestudio-cosyvoice3'
            or b['location'] != 'local' or b['billing'] != 'no-charge'
            or b.get('direction_support') != 'prose'):
        raise ValueError('Declare the local no-charge VoiceStudio CosyVoice3 prose route')
    if r['mode'] != 'preset':
        raise ValueError('Select an authorized VoiceStudio profile; create/design references separately')
    if not r['direction'].strip():
        raise ValueError('Supply explicit prose direction; blank direction may inherit hidden profile instructions')
    info = check(base)
    if b['voice_id'] != 'default' and b['voice_id'] not in [v['voice_id'] for v in info['profiles']]:
        raise ValueError('Unknown profile ID; OpenAI voice aliases are not distinct speakers')
    payload = {'model': 'cosyvoice', 'voice': b['voice_id'], 'input': r['text'],
               'instructions': r['direction'], 'response_format': 'wav'}
    # No language, speed, seed or normalization controls are invented for this mapping.
    req = urllib.request.Request(base + '/v1/audio/speech', data=json.dumps(payload).encode('utf-8'),
                                 headers={'Content-Type': 'application/json'})
    with OPENER.open(req, timeout=900) as response:
        audio = response.read()
        routing = response.headers.get('X-OmniVoice-Routing')
    with out.open('xb') as stream:
        stream.write(audio)
    with wave.open(str(out), 'rb') as wav:
        if wav.getnframes() == 0 or wav.getsampwidth() != 2 or wav.getcomptype() != 'NONE':
            raise ValueError('Preserved returned file is not nonempty PCM16 WAV; prepare a working copy')
    if routing and routing not in ('accelerated',):
        raise ValueError('Returned audio preserved; service reported changed routing: ' + routing)
    helper('receipt', handoff, '--audio', out, '--origin',
           'VoiceStudio ' + info['health']['version'] + '; local HTTP; requested CosyVoice3; '
           + b['model_revision'] + ' (operator-declared model); profile ' + b['voice_id'] + '; WAV',
           '--applied-direction', r['direction'], '--out', receipt)
    result = helper('import-take', job, segment, '--audio', out, '--receipt', receipt)
    return {'audio': str(out), 'import': result, 'listening': 'unobserved',
            'submitted_direction': r['direction'], 'service_version': info['health']['version']}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', default='http://127.0.0.1:3900')
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('check')
    take = sub.add_parser('render')
    take.add_argument('job'); take.add_argument('segment'); take.add_argument('--out', required=True)
    args = parser.parse_args()
    try:
        base = base_url(args.url)
        result = check(base) if args.command == 'check' else render(base, args.job, args.segment, args.out)
        print(json.dumps(result, ensure_ascii=False))
    except Exception as exc:
        print('VoiceStudio: ' + str(exc) + '\nNo automatic retry. Preserve the handoff and check for an existing output.', file=sys.stderr)
        return 1
    return 0

if __name__ == '__main__':
    sys.exit(main())
