"""Read-only access to campaign material and previously selected collections."""
from pathlib import Path
import hashlib,json,time,mimetypes,zipfile
import xml.etree.ElementTree as ET

SUPPORTED={'.pdf','.docx','.txt','.md','.rst','.csv','.png','.jpg','.jpeg','.webp','.gif','.mp3','.wav','.ogg','.flac','.mp4','.webm'}
def read_settings(path):
    if not path.is_file():return {}
    if path.stat().st_size>2_000_000:raise ValueError('The saved material connections are too large to read. Ask Ludis to check them; nothing was changed.')
    return json.loads(path.read_text(encoding='utf-8-sig'))
def sources(root,settings):
    root=Path(root).resolve();rows=[{'path':str(root),'name':'Campaign material'}]
    previous=read_settings(root/'table-state.json')
    for item in previous.get('sources',[])[:100]:
        if not isinstance(item,dict):continue
        if item.get('relative'):
            base=(root/str(item['relative'])).resolve()
            if not base.is_relative_to(root):continue
        elif item.get('path'):base=Path(item['path']).expanduser().resolve()
        else:continue
        rows.append({'path':str(base),'name':item.get('name') or base.name})
    for value in settings.get('material_roots',[])[:100]:
        base=Path(value).expanduser().resolve();rows.append({'path':str(base),'name':base.name})
    if settings.get('art_root'):
        base=Path(settings['art_root']).resolve();rows.append({'path':str(base),'name':'Campaign illustrations'})
    result=[];seen=set()
    for row in rows:
        key=str(Path(row['path']).resolve()).casefold()
        if key in seen:continue
        seen.add(key);result.append({**row,'id':hashlib.sha256(key.encode()).hexdigest()[:20],'available':Path(row['path']).is_dir()})
    return result

def selected(root,settings,source_id):
    row=next((s for s in sources(root,settings) if s['id']==source_id),None)
    if not row:raise ValueError('This material collection is no longer connected. Choose an available collection.')
    base=Path(row['path']).resolve()
    if not base.is_dir():raise ValueError('This collection is unavailable. Reconnect its drive or choose the folder again; the campaign is unchanged.')
    return row,base

def within(base,relative):
    raw=Path(relative)
    if raw.is_absolute() or '..' in raw.parts:raise ValueError('This file is outside the selected collection.')
    path=(base/raw).resolve()
    if path!=base and not path.is_relative_to(base):raise ValueError('This file is outside the selected collection.')
    return path

def browse(root,settings,source_id,relative='',query=''):
    row,base=selected(root,settings,source_id);folder=within(base,relative)
    if not folder.is_dir():raise ValueError('This folder moved or is unavailable. Return to the collection and choose its current folder.')
    start=time.monotonic();items=[];limited=False;seen=0
    for path in folder.iterdir():
        seen+=1
        if seen>5000 or time.monotonic()-start>3:limited=True;break
        if path.name.startswith('.') or path.name in {'node_modules','__pycache__'}:continue
        try:
            resolved=path.resolve()
            if not resolved.is_relative_to(base) or path.is_symlink():continue
            directory=path.is_dir()
            if not directory and path.suffix.lower() not in SUPPORTED:continue
            if query.casefold() not in path.name.casefold():continue
            items.append({'path':path.relative_to(base).as_posix(),'name':path.name,'folder':directory,'bytes':None if directory else path.stat().st_size,'extension':path.suffix.lower()})
        except OSError:continue
    items.sort(key=lambda x:(not x['folder'],x['name'].casefold()))
    parent=Path(relative).parent.as_posix() if relative else None
    return {'source':row,'folder':relative,'parent':'' if parent=='.' else parent,'items':items,'limited':limited}

def material(root,settings,source_id,relative):
    row,base=selected(root,settings,source_id);path=within(base,relative)
    if not path.is_file():raise ValueError('This material moved or is unavailable. Reconnect its collection or find it in its new folder.')
    if path.suffix.lower() not in SUPPORTED:raise ValueError('This file type needs its own application; ask Ludis to open the original.')
    return path

def preview(path):
    suffix=path.suffix.lower();size=path.stat().st_size
    result={'name':path.name,'bytes':size,'mime':mimetypes.guess_type(path.name)[0] or 'application/octet-stream'}
    if size>500_000_000:return {**result,'kind':'external','message':'This file exceeds the 500 MB browser-reader limit. Ask Ludis to open the selected original in its usual application.'}
    if suffix in {'.png','.jpg','.jpeg','.webp','.gif'}:value={'kind':'image'}
    elif suffix=='.pdf':value={'kind':'pdf'}
    elif suffix in {'.mp3','.wav','.ogg','.flac'}:value={'kind':'audio'}
    elif suffix in {'.mp4','.webm'}:value={'kind':'video'}
    elif size>12_000_000:value={'kind':'external','message':'This document exceeds the 12 MB text-preview limit. Save a copy of the original to read it in its usual application.'}
    elif suffix=='.docx':
        try:
            with zipfile.ZipFile(path) as archive:
                entry=archive.getinfo('word/document.xml')
                if entry.file_size>12_000_000:raise ValueError('This document contains too much text to preview. Save a copy of the original.')
                doc=ET.fromstring(archive.read(entry))
            ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
            text='\n'.join(''.join(p.itertext()) for p in doc.findall('.//w:p',ns))
            value={'kind':'text','text':text[:250_000],'message':'Word text preview; layout and illustrations remain in the original document.'+(' Only the first 250,000 characters are shown.' if len(text)>250_000 else '')}
        except (zipfile.BadZipFile,KeyError,ET.ParseError):value={'kind':'external','message':'This Word file could not be read here. Save a copy of the original to open it in its usual application.'}
    else:
        text=path.read_text(encoding='utf-8-sig',errors='replace')
        value={'kind':'text','text':text[:250_000],'message':'Only the first 250,000 characters are shown.' if len(text)>250_000 else ''}
    return {**result,**value}

def session_context(root):
    saved=read_settings(Path(root)/'table-state.json')
    return {key:saved[key] for key in ('session_title','opening','next_question','session_notes','characters','combatants','round','turn','session_log','prep','clocks') if saved.get(key) not in (None,'',[])}
