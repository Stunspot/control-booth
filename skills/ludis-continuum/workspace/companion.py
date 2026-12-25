"""Ludis companion: source reading and navigation, without campaign mutation."""
from __future__ import annotations
import argparse,hashlib,html,io,json,mimetypes,os,secrets,subprocess,sys,threading,time,urllib.parse,urllib.request,webbrowser,zipfile
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
sys.dont_write_bytecode=True
# Explicit extended Windows paths let importlib find adjacent modules after deep extraction.
_module_dir = str(Path(__file__).resolve().parent)
if sys.platform == "win32" and not _module_dir.startswith("\\\\?\\"):
    _module_dir = ("\\\\?\\UNC\\" + _module_dir[2:]) if _module_dir.startswith("\\\\") else ("\\\\?\\" + _module_dir)
sys.path.insert(0, _module_dir)
def canonical_path(value):
    path = Path(value).expanduser().resolve()
    text = str(path)
    if sys.platform == "win32":
        if text.lower().startswith("\\\\?\\unc\\"):
            text = "\\\\" + text[8:]
        elif text.startswith("\\\\?\\"):
            text = text[4:]
    return Path(text)

HERE=canonical_path(Path(__file__).parent)
_scripts_dir = str(HERE.parent/"scripts")
if sys.platform == "win32" and not _scripts_dir.startswith("\\\\?\\"):
 _scripts_dir = ("\\\\?\\UNC\\" + _scripts_dir[2:]) if _scripts_dir.startswith("\\\\") else ("\\\\?\\" + _scripts_dir)
sys.path.insert(0,_scripts_dir)
import companion_materials as materials
from companion_sources import library,object_reading,prepared_notes,read_text,heading_slice,search,source_file,guide_illustrations
VERSION="1.6.0"
DEFAULT_CAMPAIGN=HERE.parent/"examples/companion-first-session/campaign"
def browse_folders(value=""):
 if not value:
  start=Path.home().resolve()
 else:
  candidate=Path(value).expanduser()
  if not candidate.is_absolute():raise ValueError("Choose a full folder path.")
  start=candidate.resolve(strict=True)
 if not start.is_dir():raise ValueError("Choose an existing folder.")
 folders=[]
 try:
  for item in start.iterdir():
   if item.name.startswith(".") or item.name in {"node_modules","__pycache__"}:continue
   try:
    if item.is_symlink() or not item.is_dir():continue
    folders.append({"name":item.name,"path":str(item.resolve())})
   except OSError:continue
   if len(folders)>=500:break
 except OSError as exc:raise ValueError("This folder cannot be browsed. Choose another folder.") from exc
 folders.sort(key=lambda item:item["name"].casefold())
 parent=start.parent if start.parent!=start else None
 return {"path":str(start),"parent":str(parent) if parent else None,"folders":folders,"limited":len(folders)>=500}
def build_id():
 h=hashlib.sha256(b"ludis-companion-20261015")
 for p in sorted(list(HERE.glob("companion*"))+[HERE/"skins.css"]+list(DEFAULT_CAMPAIGN.rglob("*"))+list((HERE.parent/"scripts").glob("*.py"))):
  if p.is_file():h.update(p.name.encode());h.update(p.read_bytes())
 return "ludis-"+VERSION+"-"+h.hexdigest()[:12]
def atomic(path,value):
 path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_name(path.name+"."+secrets.token_hex(5)+".tmp")
 try:
  with tmp.open("w",encoding="utf-8") as f:json.dump(value,f,ensure_ascii=False);f.flush();os.fsync(f.fileno())
  os.replace(tmp,path)
 finally:tmp.unlink(missing_ok=True)
def load(path,fallback):
 try:return json.loads(path.read_text(encoding="utf-8-sig"))
 except (ValueError,OSError):return fallback
class Lease:
 def __init__(self,home):self.path=home/"companion.lock";self.file=None
 def __enter__(self):
  self.file=self.path.open("a+b");self.file.seek(0)
  if not self.file.read(1):self.file.write(b"0");self.file.flush()
  self.file.seek(0)
  try:
   if os.name=="nt":
    import msvcrt;msvcrt.locking(self.file.fileno(),msvcrt.LK_NBLCK,1)
   else:
    import fcntl;fcntl.flock(self.file,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except OSError:self.file.close();raise RuntimeError("This Ludis companion is already open. Use its current window or reopen its shortcut.")
  return self
 def __exit__(self,*args):
  if self.file:self.file.close()
class Context:
 def __init__(self,home):
  self.build=build_id();self.assets={p.name:p.read_bytes() for p in HERE.iterdir() if p.name in ("companion.html","companion.css","skins.css","companion.js","ludis.ico","night-routes.png","patchwork-world.png")};self.home=home;self.settings=load(home/"settings.json",{});self.token=secrets.token_urlsafe(32);self.clients={};self.lock=threading.RLock();self.created=time.monotonic();self.last=self.created;self.seen=False;self.closing=False;self.done=threading.Event();self.player=None;self.chooser=threading.Lock()
 @property
 def root(self):
  self.settings=load(self.home/"settings.json",self.settings)
  value=self.settings.get("campaign_root")
  if not value:return DEFAULT_CAMPAIGN
  return Path(value)
 @property
 def guide(self):
  return self.settings.get("table_guide") or (str(DEFAULT_CAMPAIGN/"companion-guide.json") if self.root.resolve()==DEFAULT_CAMPAIGN.resolve() else None)
 def pulse(self,client,leaving=False):
  if not isinstance(client,str) or not 1<=len(client)<=80:raise ValueError("Reload this window to reconnect.")
  with self.lock:
   self.last=time.monotonic();self.seen=True
   if leaving:self.clients.pop(client,None)
   else:self.clients[client]=self.last
 def stop(self):
  with self.lock:
   if self.closing:return
   self.closing=True
  def finish():
   # The owned folder worker has a45s subprocess deadline. It cannot commit
   # settings after close acknowledgment; allow it to settle before releasing ports.
   while self.chooser.locked():time.sleep(.1)
   self.server.shutdown()
  threading.Thread(target=finish,daemon=True).start()
 def watch(self):
  while not self.done.wait(1):
   with self.lock:
    now=time.monotonic();self.clients={k:v for k,v in self.clients.items() if now-v<90}
    idle=not self.clients and now-self.last>90 if self.seen else now-self.created>180
   if idle and not self.chooser.locked():self.stop();return
 def state(self):
  try:result=library(self.root)
  except (ValueError,OSError,KeyError) as exc:
   return {"campaign":{"id":None,"title":"Your campaign is unavailable"},"objects":[],"unavailable":True,"source":str(self.root),"message":str(exc),"version":VERSION,"build":self.build}
  result.update(token=self.token,version=VERSION,build=self.build,example=self.root.resolve()==DEFAULT_CAMPAIGN.resolve(),view=load(self.home/"view.json",{}).get(result["campaign"]["id"],{}))
  return result
 def view(self,value):
  if not isinstance(value,dict) or len(json.dumps(value))>64_000:raise ValueError("This view cannot be remembered.")
  campaign_id=library(self.root)["campaign"]["id"]
  if value.get("campaign_id") not in (None,campaign_id):raise ValueError("Ludis selected another campaign. Read its updated material before saving your place.")
  with self.lock:
   all_views=load(self.home/"view.json",{});prior=all_views.get(campaign_id,{})
   if float(value.get("saved_at",0))<float(prior.get("saved_at",0)):return
   all_views[campaign_id]=value;atomic(self.home/"view.json",all_views)
 def player_page(self):
  # The separate origin serves only the exact finalized native player pack.
  campaign_root=self.root
  selected=self.settings.get("player_pack")
  if not selected:return {"files":{},"message":"No player material has been released for this campaign."}
  path=Path(selected);receipt=load(path.with_name(path.name+".approval.json"),{})
  if not path.is_file() or path.stat().st_size>64_000_000:return {"files":{},"message":"The approved player material is unavailable."}
  raw=path.read_bytes();sha=hashlib.sha256(raw).hexdigest()
  if receipt.get("format")!="cd-ludis-local-approval/v1" or receipt.get("state")!="finalized" or receipt.get("artifact_sha256")!=sha:return {"files":{},"message":"Player material changed or lacks an exact approval. Ask the GM to review a fresh projection."}
  from exportlib import validate_archive_member_names,PACK_FORMAT
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   infos=z.infolist()
   if len(infos)>1000 or sum(i.file_size for i in infos)>64_000_000:raise ValueError("This player pack exceeds the display limit.")
   validate_archive_member_names(z.namelist())
   manifest=json.loads(z.read("ludis-pack.json"))
   if manifest.get("format")!=PACK_FORMAT or manifest.get("audience")!="player":raise ValueError("Only an approved player pack can open here.")
   if manifest.get("campaign",{}).get("id")!=library(campaign_root)["campaign"]["id"]:return {"files":{},"message":"This released material belongs to another campaign. Ask Ludis to select this campaign's player material."}
   declared={r["path"]:r for r in manifest.get("members",[])}
   if set(declared)!=set(z.namelist())-{"ludis-pack.json"}:raise ValueError("The player pack inventory changed.")
   files={}
   for name,item in declared.items():
    body=z.read(name)
    if len(body)!=item.get("bytes") or hashlib.sha256(body).hexdigest()!=item.get("sha256"):raise ValueError("Player material changed after approval.")
    if name.startswith(("handouts/","assets/")):files[name]=body
  return {"files":files,"message":None,"sha256":sha}
def player_text(raw):
 lines=raw.decode("utf-8-sig").splitlines();out=[]
 for line in lines:
  if not line.strip() or line.startswith("Type: "):continue
  if line.startswith("# "):out.append("<h2>"+html.escape(line[2:])+"</h2>")
  elif line.startswith("## "):out.append("<h3>"+html.escape(line[3:])+"</h3>")
  else:out.append("<p>"+html.escape(line)+"</p>")
 return "".join(out)

class PlayerHandler(BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def do_GET(self):
  expected=f"127.0.0.1:{self.server.server_port}"
  if self.headers.get("Host")!=expected:self.send_error(403);return
  path=urllib.parse.urlsplit(self.path).path
  try:
   projection=self.server.context.player_page();files=projection["files"]
   if path=="/":
    if not files:body="<h1>At the table</h1><p>"+html.escape(projection["message"])+"</p>"
    else:
     body="<h1>At the table</h1>"
     for name,raw in files.items():
      if name.startswith("handouts/") and name.endswith(".md") and not name.endswith("/index.md"):body+="<article>"+player_text(raw)+"</article>"
     for name in files:
      if name.startswith("assets/") and Path(name).suffix.lower() in (".png",".jpg",".jpeg",".webp"):body+='<img alt="Released player material" src="/file?name='+urllib.parse.quote(name)+'">'
    raw=('<!doctype html><html lang="en"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Ludis · At the table</title><style>body{max-width:900px;margin:40px auto;padding:24px;background:#f4efdf;color:#292822;font:20px/1.6 Georgia}pre{font:inherit;white-space:pre-wrap}article{border-top:1px solid #baaf95;padding:20px 0}img{max-width:100%}</style>'+body+"</html>").encode();kind="text/html; charset=utf-8"
   elif path=="/file":
    name=urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query).get("name",[""])[0]
    if name not in files or not name.startswith("assets/"):self.send_error(404);return
    raw=files[name];kind=mimetypes.guess_type(name)[0] or "application/octet-stream"
    if kind not in ("image/png","image/jpeg","image/webp","image/gif"):self.send_error(404);return
   else:self.send_error(404);return
   self.send_response(200);self.send_header("Content-Type",kind);self.send_header("Content-Length",str(len(raw)));self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff");self.send_header("Referrer-Policy","no-referrer");self.send_header("Content-Security-Policy","default-src 'none'; img-src 'self'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'");self.end_headers();self.wfile.write(raw)
  except Exception:self.send_error(409,"Player material is unavailable or changed. Ask the GM to review it again.")
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 @property
 def ctx(self):return self.server.context
 def answer(self,value,status=200,kind="application/json"):
  raw=value if isinstance(value,bytes) else json.dumps(value,ensure_ascii=False).encode()
  self.send_response(status);self.send_header("Content-Type",kind);self.send_header("Content-Length",str(len(raw)));self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff");self.send_header("Referrer-Policy","no-referrer");self.end_headers();self.wfile.write(raw)
 def local(self):
  expected=f"http://127.0.0.1:{self.server.server_port}"
  return self.headers.get("Host")==expected[7:] and self.headers.get("Origin",expected)==expected
 def authorized(self,q):
  return self.headers.get("X-Ludis-Token")==self.ctx.token or q.get("access",[""])[0]==self.ctx.token
 def do_GET(self):
  if not self.local():return self.answer({"error":"Open the local Ludis address."},403)
  parsed=urllib.parse.urlsplit(self.path);path=parsed.path;q=urllib.parse.parse_qs(parsed.query)
  if path=="/health":return self.answer({k:v for k,v in self.ctx.identity.items() if k not in ("url","home")})
  if not self.authorized(q):return self.answer({"error":"Open Ludis through its installed shortcut."},403)
  try:
   if path in ("/","/companion.js","/companion.css","/skins.css","/ludis.ico","/night-routes.png","/patchwork-world.png"):
    name="companion.html" if path=="/" else path[1:];kind=mimetypes.guess_type(name)[0] or "application/octet-stream"
    return self.answer(self.ctx.assets[name],kind=kind)
   if path=="/api/session-context":return self.answer(materials.session_context(self.ctx.root))
   if path=="/api/folder-browser":return self.answer(browse_folders(q.get("path",[""])[0]))
   if path=="/api/material-sources":
    root=self.ctx.root;return self.answer({"sources":materials.sources(root,self.ctx.settings)})
   if path=="/api/materials":
    root=self.ctx.root;return self.answer(materials.browse(root,self.ctx.settings,q.get("source",[""])[0],q.get("folder",[""])[0],q.get("q",[""])[0]))
   if path in ("/api/material","/api/material-file"):
    root=self.ctx.root;p=materials.material(root,self.ctx.settings,q.get("source",[""])[0],q.get("path",[""])[0])
    if path=="/api/material":return self.answer(materials.preview(p))
    size=p.stat().st_size
    if size>500_000_000:raise ValueError("This file is larger than the browser reader supports. Ask Ludis to open the original in its usual application.")
    start,end=0,max(0,size-1);requested=self.headers.get("Range");status=200
    if requested:
     import re
     match=re.fullmatch(r"bytes=(\d+)-(\d*)",requested)
     if not match:return self.answer({"error":"This part of the file is unavailable."},416)
     start=int(match[1]);end=min(end,int(match[2])) if match[2] else end
     if start>end or start>=size:return self.answer({"error":"This part of the file is unavailable."},416)
     status=206
    self.send_response(status);self.send_header("Content-Type",mimetypes.guess_type(p.name)[0] or "application/octet-stream");self.send_header("Accept-Ranges","bytes");self.send_header("Content-Length",str(end-start+1 if size else 0));self.send_header("Cache-Control","no-store");self.send_header("Referrer-Policy","no-referrer");self.send_header("X-Content-Type-Options","nosniff")
    if status==206:self.send_header("Content-Range",f"bytes {start}-{end}/{size}")
    if q.get("download")==["1"]:self.send_header("Content-Disposition","attachment; filename*=UTF-8''"+urllib.parse.quote(p.name))
    self.end_headers()
    with p.open("rb") as stream:
     stream.seek(start);remaining=end-start+1 if size else 0
     while remaining:
      chunk=stream.read(min(65536,remaining))
      if not chunk:break
      try:self.wfile.write(chunk)
      except (BrokenPipeError,ConnectionResetError):break
      remaining-=len(chunk)
    return
   if path=="/api/library":return self.answer(self.ctx.state())
   if path=="/api/updates":
    value=library(self.ctx.root);result={"campaign_id":value["campaign"]["id"],"revision":value["revision"]}
    current=q.get("id",[""])[0]
    if current:
     try:result["source_revision"]=object_reading(self.ctx.root,current)["sha256"]
     except (OSError,ValueError):result["source_revision"]=None
    guide=self.ctx.guide;result["guide_revision"]=hashlib.sha256(Path(guide).read_bytes()).hexdigest() if guide and Path(guide).is_file() and Path(guide).stat().st_size<2_000_000 else None
    return self.answer(result)
   if path=="/api/object":
    object_id=q.get("id",[""])[0];result=object_reading(self.ctx.root,object_id);result["aids"]=prepared_notes(self.ctx.root,self.ctx.guide,object_id);result["assets"]+=guide_illustrations(self.ctx.root,self.ctx.guide,object_id) if self.ctx.settings.get("art_root") else [];return self.answer(result)
   if path=="/api/source":
    name=q.get("path",[""])[0];text,sha=read_text(self.ctx.root,name)
    try:passage=heading_slice(text,q.get("heading",[""])[0]);problem=None
    except ValueError as exc:passage=heading_slice(text,None);problem=str(exc)
    return self.answer({"title":q.get("heading",[name])[0] or name,"passage":passage,"source":name,"sha256":sha,"problem":problem,"kind":"source","status":"source","provenance":[]})
   if path=="/api/search":return self.answer({"results":search(self.ctx.root,q.get("q",[""])[0]),"basis":"Words found in your campaign sources"})
   if path=="/api/illustration":
    root=self.ctx.root;art=self.ctx.settings.get("art_root")
    if not art:raise ValueError("The selected campaign has no connected illustration folder.")
    rows=guide_illustrations(root,self.ctx.guide,q.get("object",[""])[0]);row=next((r for r in rows if r.get("id")==q.get("asset",[""])[0]),None)
    if not row:raise ValueError("This campaign illustration is unavailable.")
    p=source_file(Path(art),row["path"],20_000_000);raw=p.read_bytes()
    if p.suffix.lower() not in (".png",".jpg",".jpeg",".webp",".gif") or hashlib.sha256(raw).hexdigest()!=row.get("sha256"):raise ValueError("This illustration changed. Ask Ludis to check it before reopening.")
    return self.answer(raw,kind=mimetypes.guess_type(p.name)[0])
   if path=="/api/asset":
    value=library(self.ctx.root);from companion_sources import ledger
    row=next((a for a in ledger(self.ctx.root)[0].get("assets",[]) if a.get("id")==q.get("id",[""])[0]),None)
    if not row:raise ValueError("This illustration is unavailable.")
    p=source_file(self.ctx.root,row["path"],20_000_000);raw=p.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=row["sha256"]:raise ValueError("This illustration changed. Ask Ludis to check the source.")
    if p.suffix.lower() not in (".png",".jpg",".jpeg",".webp",".gif"):raise ValueError("This asset needs its original viewer.")
    return self.answer(raw,kind=mimetypes.guess_type(p.name)[0])
   return self.answer({"error":"This page is unavailable."},404)
  except (OSError,ValueError,KeyError) as exc:return self.answer({"error":str(exc)},400)
 def do_POST(self):
  self.path=urllib.parse.urlsplit(self.path).path
  if not self.local() or self.headers.get("X-Ludis-Token")!=self.ctx.token:return self.answer({"error":"Reopen Ludis to renew this session."},403)
  try:
   size=int(self.headers.get("Content-Length","0"))
   if not 0<size<=64_000:raise ValueError("This request is too large.")
   value=json.loads(self.rfile.read(size))
   if self.path=="/api/pulse":self.ctx.pulse(value["client"],value.get("leaving",False));return self.answer({"closing":self.ctx.closing})
   if self.path=="/api/view":self.ctx.view(value);return self.answer({"saved":True})
   if self.path=="/api/exit":
    if value.get("view"):self.ctx.view(value["view"])
    self.ctx.stop();self.answer({"closing":True,"waiting_for_folder_browser":self.ctx.chooser.locked()});return
   if self.path=="/api/select-material-root":
    if self.ctx.closing:raise ValueError("Ludis is closing; the material selection is unchanged.")
    path=Path(value.get("path", "")).expanduser().resolve(strict=True)
    if not path.is_dir():raise ValueError("Choose an existing material folder.")
    with self.ctx.lock:
     roots=self.ctx.settings.setdefault("material_roots",[])
     if str(path) not in roots:roots.append(str(path))
     self.ctx.settings["material_roots"]=roots[-100:]
     atomic(self.ctx.home/"settings.json",self.ctx.settings)
    sources=materials.sources(self.ctx.root,self.ctx.settings)
    key=str(path).casefold()
    selected=next((source["id"] for source in sources if str(Path(source["path"]).resolve()).casefold()==key),None)
    return self.answer({"sources":sources,"selected":selected})
   if self.path=="/api/open-material":
    if self.ctx.closing:raise ValueError("Ludis is closing; reopen it before opening a document.")
    root=self.ctx.root;path=materials.material(root,self.ctx.settings,value.get("source",""),value.get("path",""))
    if os.name!="nt":raise ValueError("Save a copy of this original and open it with its usual application on this platform.")
    os.startfile(path);return self.answer({"opened":True,"name":path.name})
   if self.path=="/api/open-player":
    if self.ctx.player is None:
     self.ctx.player=ThreadingHTTPServer(("127.0.0.1",0),PlayerHandler);self.ctx.player.context=self.ctx
     threading.Thread(target=self.ctx.player.serve_forever,daemon=True).start()
    return self.answer({"url":f"http://127.0.0.1:{self.ctx.player.server_port}/"})
   if self.path in ("/api/browse-source","/api/browse-materials"):
    if self.ctx.closing:raise ValueError("Ludis is closing; reopen it before selecting another campaign.")
    if os.name!="nt":raise ValueError("Ask Ludis in your conversation to select the existing campaign folder on this platform.")
    if not self.ctx.chooser.acquire(False):raise ValueError("The campaign folder browser is already open.")
    try:
     command="Add-Type -AssemblyName System.Windows.Forms; $ludisDialog=New-Object System.Windows.Forms.FolderBrowserDialog; $ludisDialog.Description='Choose an existing campaign or material folder'; $ludisDialog.ShowNewFolderButton=$false; if($ludisDialog.ShowDialog() -eq [System.Windows.Forms.DialogResult]::OK){[Console]::Write($ludisDialog.SelectedPath)}"
     result=subprocess.run(["powershell.exe","-NoProfile","-STA","-Command",command],capture_output=True,text=True,timeout=45,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
     if result.returncode:raise ValueError("The folder browser could not open. Ask Ludis in chat to select the campaign; your current source is unchanged.")
     if not result.stdout.strip():return self.answer({"cancelled":True})
     value={"path":result.stdout.strip()}
    except subprocess.TimeoutExpired:raise ValueError("The folder browser timed out. Choose the campaign again when ready; the current source is unchanged.")
    finally:self.ctx.chooser.release()
   if self.path=="/api/browse-materials":
    if self.ctx.closing:raise ValueError("Ludis is closing; the material selection is unchanged.")
    path=Path(value["path"]).expanduser().resolve()
    if not path.is_dir():raise ValueError("Choose an existing material folder.")
    with self.ctx.lock:
     if self.ctx.closing:raise ValueError("Ludis is closing; the material selection is unchanged.")
     _=self.ctx.root
     roots=self.ctx.settings.setdefault("material_roots",[])
     if str(path) not in roots:roots.append(str(path))
     atomic(self.ctx.home/"settings.json",self.ctx.settings)
    sources=materials.sources(self.ctx.root,self.ctx.settings)
    key=str(path).casefold()
    selected=next((source["id"] for source in sources if str(Path(source["path"]).resolve()).casefold()==key),None)
    return self.answer({"sources":sources,"selected":selected})
   if self.path in ("/api/select-source","/api/browse-source"):
    if self.ctx.closing:raise ValueError("Ludis is closing; the campaign selection is unchanged.")
    path=Path(value["path"]).expanduser()
    if not path.is_absolute():raise ValueError("Choose a full existing campaign folder.")
    path=path.resolve();library(path)
    with self.ctx.lock:
     if self.ctx.closing:raise ValueError("Ludis is closing; the campaign selection is unchanged.")
     self.ctx.settings["campaign_root"]=str(path);self.ctx.settings.pop("table_guide",None);self.ctx.settings.pop("player_pack",None);self.ctx.settings.pop("art_root",None);self.ctx.settings.pop("material_roots",None);atomic(self.ctx.home/"settings.json",self.ctx.settings)
    return self.answer(self.ctx.state())
   return self.answer({"error":"This action is unavailable."},404)
  except (OSError,ValueError,KeyError,TypeError) as exc:return self.answer({"error":str(exc)},400)
def serve(home,port=0):
 home=canonical_path(home)
 if home==Path(home.anchor) or home==HERE.parent or home.is_relative_to(HERE.parent) or HERE.parent.is_relative_to(home):raise ValueError("Choose a Ludis state folder outside the installed program files.")
 home.mkdir(parents=True,exist_ok=True)
 with Lease(home):
  context=Context(home)
  try:server=ThreadingHTTPServer(("127.0.0.1",port),Handler)
  except OSError as exc:
   if exc.errno not in (48,98,10048,10013):raise
   server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
  server.context=context;context.server=server
  context.identity={"app":"ludis-companion","version":VERSION,"build":context.build,"home_id":hashlib.sha256(str(home).encode()).hexdigest(),"pid":os.getpid(),"instance":secrets.token_urlsafe(16),"url":f"http://127.0.0.1:{server.server_port}/?access={context.token}"}
  atomic(home/"service.json",context.identity);threading.Thread(target=context.watch,daemon=True).start()
  try:server.serve_forever(poll_interval=.2)
  finally:
   context.done.set()
   if context.player:context.player.shutdown();context.player.server_close()
   server.server_close()
   if load(home/"service.json",{}).get("instance")==context.identity["instance"]:(home/"service.json").unlink(missing_ok=True)
def main():
 p=argparse.ArgumentParser();p.add_argument("--home",type=Path,required=True);p.add_argument("--port",type=int,default=0);args=p.parse_args();serve(args.home,args.port)
if __name__=="__main__":main()

