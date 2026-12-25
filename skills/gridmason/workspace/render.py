"""Render a self-contained viewer; canonical placements remain the sole source."""
import base64
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def embedded_style():
    style=(HERE/'style.css').read_text(encoding='utf-8')
    for skin in ('obsidian','hearth','biome'):
        asset=(HERE/'assets'/f'{skin}-atmosphere.png').read_bytes()
        url='data:image/png;base64,'+base64.b64encode(asset).decode('ascii')
        style=style.replace(f'__{skin.upper()}_ATMOSPHERE__',url)
    return style
def render(spec=None):
    template=(HERE/'index.html').read_text(encoding='utf-8')
    data=json.dumps(spec,ensure_ascii=False,sort_keys=True,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    scripts=(HERE/'app.js').read_text(encoding='utf-8')
    template=template.replace('__STYLE__',embedded_style()).replace('__SPEC__',data).replace('__SCRIPT__',scripts)
    if spec is not None:
        template=template.replace('<script id="spec-data"', '<meta name="gridmason-pack" content="gridmason-build-pack/v1"><script id="spec-data"')
    else:
        template=template.replace('<script id="spec-data"', '<meta name="gridmason-starter" content="gridmason-starter/v1"><script id="spec-data"')
    return template.encode('utf-8')
if __name__=='__main__':(HERE/'Open Gridmason.html').write_bytes(render())

