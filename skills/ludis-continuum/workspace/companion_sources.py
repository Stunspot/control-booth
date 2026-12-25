"""Read selected campaign sources for Ludis without changing authored material."""
from __future__ import annotations
import hashlib,json,re
from pathlib import Path

MAX_SOURCE=2_000_000
MAX_OBJECTS=2000
def digest(raw):return hashlib.sha256(raw).hexdigest()
def source_file(root,relative,limit=MAX_SOURCE):
    root=Path(root).resolve();raw=Path(relative)
    if raw.is_absolute() or ".." in raw.parts:raise ValueError("This source reference leaves the selected campaign.")
    path=(root/raw).resolve()
    if not path.is_relative_to(root) or path==root:raise ValueError("This source reference leaves the selected campaign.")
    if not path.is_file():raise ValueError("This source is unavailable. Reconnect its folder or choose its new location.")
    if path.stat().st_size>limit:raise ValueError("This source is too large for the table reader. Open the original through your assistant.")
    return path

def read_text(root,relative):
    path=source_file(root,relative)
    if path.suffix.lower() not in {".md",".txt",".rst"}:raise ValueError("This material needs its original viewer.")
    raw=path.read_bytes()
    try:text=raw.decode("utf-8-sig")
    except UnicodeDecodeError:raise ValueError("This text is not UTF-8. Ask Ludis to prepare a readable copy; the original is unchanged.")
    return text,digest(raw)

def heading_slice(text,heading):
    lines=text.splitlines()
    if not heading:return {"text":text,"start":1,"end":len(lines),"heading":None}
    matches=[]
    for i,line in enumerate(lines):
        match=re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$",line)
        if match and match[2].strip()==heading.strip():matches.append((i,len(match[1])))
    if len(matches)!=1:raise ValueError("The referenced heading changed or is ambiguous. Open the source chapter to find the current passage.")
    begin,level=matches[0];end=len(lines)
    for i in range(begin+1,len(lines)):
        match=re.match(r"^(#{1,6})\s+",lines[i])
        if match and len(match[1])<=level:end=i;break
    return {"text":"\n".join(lines[begin:end]),"start":begin+1,"end":end,"heading":heading}

def ledger(root):
    path=source_file(root,"campaign-ledger.json",4_000_000)
    raw=path.read_bytes();value=json.loads(raw)
    if value.get("format")!="cd-ludis-campaign-ledger/v2":raise ValueError("Ask Ludis to bring this campaign into its current format; the original files stay unchanged.")
    if not isinstance(value.get("objects"),list) or len(value["objects"])>MAX_OBJECTS:raise ValueError("This campaign exceeds the companion's reading bound.")
    return value,digest(raw)

def library(root):
    value,revision=ledger(root);objects=[]
    for item in value["objects"]:
        if not isinstance(item,dict) or not isinstance(item.get("id"),str):continue
        data=item.get("data") or {}
        objects.append({k:item.get(k) for k in ("id","kind","title","summary","status","visibility","authority","links","asset_ids")} | {"source":data.get("text_path"),"heading":data.get("heading"),"has_text":bool(item.get("content") or data.get("text_path"))})
    campaign=value.get("campaign") or {}
    return {"campaign":campaign,"objects":objects,"revision":revision,"sessions_count":len(value.get("sessions",[])),"approval_count":len(value.get("approvals",[])),"source_root":str(Path(root).resolve())}

def object_reading(root,object_id,_value=None):
    value=_value if _value is not None else ledger(root)[0];item=next((x for x in value["objects"] if x.get("id")==object_id),None)
    if not item:raise ValueError("This scene or reference is no longer in the campaign. Return to the campaign contents.")
    data=item.get("data") or {};relative=data.get("text_path");problem=None
    if relative:
        text,sha=read_text(root,relative)
        try:passage=heading_slice(text,data.get("heading"))
        except ValueError as exc:passage={"text":text,"start":1,"end":len(text.splitlines()),"heading":None};problem=str(exc)
        # Named people in a shared cast chapter retain the exact relevant row, not a fabricated dossier.
        if not data.get("heading") and item.get("kind")=="npc":
            rows=[(n+1,line) for n,line in enumerate(text.splitlines()) if line.startswith("|") and str(item.get("title","")).casefold() in line.casefold()]
            if len(rows)==1:
                number,row=rows[0];passage={"text":row,"start":number,"end":number,"heading":None}
    else:
        text=item.get("content") or item.get("summary") or "";sha=digest(json.dumps(item,sort_keys=True,ensure_ascii=False).encode())
        passage={"text":text,"start":None,"end":None,"heading":None}
    assets=[]
    for asset in value.get("assets",[]):
        if asset.get("id") in item.get("asset_ids",[]):
            assets.append({k:asset.get(k) for k in ("id","kind","path","alt_text","sha256","rights","visibility")})
    return {"id":object_id,"title":item.get("title") or object_id,"kind":item.get("kind"),"status":item.get("status"),"visibility":item.get("visibility"),"authority":item.get("authority"),"provenance":item.get("provenance",[]),"source":relative,"sha256":sha,"passage":passage,"problem":problem,"links":item.get("links",[]),"assets":assets,"table":data.get("entries") if item.get("kind")=="table" else None}

def prepared_notes(root,notes_path,object_id):
    if not notes_path or not Path(notes_path).is_file():return {"cards":[],"notice":None}
    if Path(notes_path).stat().st_size>MAX_SOURCE:raise ValueError("The prepared table guide is too large.")
    guide=json.loads(Path(notes_path).read_text(encoding="utf-8-sig"))
    value,_=ledger(root)
    if guide.get("campaign_id")!=value["campaign"]["id"]:raise ValueError("This table guide belongs to a different campaign.")
    selected=guide.get("scenes",{}).get(object_id,{})
    cards=[]
    for card in selected.get("cards",[])[:40]:
        checked=[];valid=bool(card.get("sources"))
        for ref in card.get("sources",[])[:12]:
            try:
                text,sha=read_text(root,ref["path"])
                if sha!=ref["sha256"]:raise ValueError("The source changed after this table aid was prepared.")
                passage=heading_slice(text,ref.get("heading"))
                if ref.get("quote") and ref["quote"] not in passage["text"]:raise ValueError("The supporting passage no longer matches.")
                checked.append({**ref,"start":passage["start"],"end":passage["end"]})
            except (ValueError,OSError,KeyError) as exc:
                valid=False;checked.append({**ref,"problem":str(exc)})
        cards.append({**card,"sources":checked,"valid":valid,"recovery":None if valid else "This aid needs a fresh reading. Open its source; other unaffected scene aids remain available."})
    diagram=selected.get("diagram")
    if diagram:
        try:
            ref=diagram["source"];text,sha=read_text(root,ref["path"])
            if sha!=ref["sha256"]:raise ValueError("The source changed.")
            heading_slice(text,ref.get("heading"))
        except (ValueError,OSError,KeyError):diagram=None
    return {"cards":cards,"author":guide.get("author"),"scope":guide.get("scope"),"notice":None,"diagram":diagram}

def search(root,query):
    terms=list(dict.fromkeys(re.findall(r"[\w'-]{3,}",query.casefold())))[:12]
    if not terms:return []
    value,_=ledger(root);results=[]
    for item in value["objects"]:
        try:reading=object_reading(root,item["id"],value)
        except (ValueError,OSError):continue
        text=reading["passage"]["text"];hay=(reading["title"]+" "+text).casefold()
        matches=[term for term in terms if term in hay]
        if not matches:continue
        position=min([hay.find(term) for term in matches])
        snippet=text[max(0,position-70):max(0,position-70)+300]
        results.append({"id":item["id"],"title":reading["title"],"kind":reading["kind"],"matched":matches,"snippet":snippet,"score":len(matches)})
    return sorted(results,key=lambda row:(-row["score"],row["title"]))[:30]

def guide_illustrations(root,notes_path,object_id):
    if not notes_path or not Path(notes_path).is_file():return []
    if Path(notes_path).stat().st_size>MAX_SOURCE:raise ValueError("The prepared table guide is too large.")
    guide=json.loads(Path(notes_path).read_text(encoding="utf-8-sig"))
    if guide.get("campaign_id")!=ledger(root)[0]["campaign"]["id"]:return []
    return [dict(row,prepared=True,object_id=object_id) for row in guide.get("illustrations",{}).get(object_id,[])[:12] if isinstance(row,dict)]
