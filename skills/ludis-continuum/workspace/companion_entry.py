"""Install or launch only this Ludis companion and its selected state home."""
from pathlib import Path
import argparse,ctypes,hashlib,json,os,shutil,subprocess,sys,time,urllib.request,urllib.parse,webbrowser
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
from companion import build_id,VERSION
def current(home):
 path=home/"service.json"
 try:
  value=json.loads(path.read_text(encoding="utf-8"));url=value["url"];base=url.split("/?",1)[0]
  parsed=urllib.parse.urlsplit(url)
  if parsed.scheme!="http" or parsed.hostname!="127.0.0.1" or not parsed.port or parsed.username or parsed.password:return None
  with urllib.request.urlopen(base+"/health",timeout=2) as response:health=json.load(response)
  if health.get("app")!="ludis-companion" or health.get("instance")!=value.get("instance") or health.get("home_id")!=hashlib.sha256(str(home).encode()).hexdigest():return None
  if health.get("build")!=build_id():
   value["update_available"]=True
   value["url"]+=("&" if "?" in value["url"] else "?")+"update=ready"
  return value
 except (ValueError,OSError,KeyError):return None
def state_home(value):
 path=canonical_path(value)
 if path==Path(path.anchor) or path==HERE.parent or path.is_relative_to(HERE.parent) or HERE.parent.is_relative_to(path):raise RuntimeError("Choose a Ludis state folder outside the installed program files.")
 return path

def default_home():
 return canonical_path(os.environ.get("LUDIS_COMPANION_HOME") or Path(os.environ.get("LOCALAPPDATA",str(Path.home()/".local/share")))/"Collaborative Dynamics"/"Ludis")

def recover_known_campaign(home):
 """Carry forward an explicit old selection, never invent a Documents source."""
 from companion import load,atomic
 settings=load(home/"settings.json",{})
 if settings.get("campaign_root"):return False
 legacy_dir=Path(os.environ.get("LUDIS_SETTINGS_HOME") or Path(os.environ.get("LOCALAPPDATA",str(Path.home()/".local/share")))/"LudisContinuum")
 previous=load(legacy_dir/"settings.json",{})
 selected=os.environ.get("LUDIS_DATA_HOME") or previous.get("last_campaign")
 if not selected:
  legacy=Path.home()/"Documents/LudisContinuum"
  if (legacy/"campaign-ledger.json").is_file():selected=str(legacy)
 if not selected:return False
 settings["campaign_root"]=str(canonical_path(selected));settings["resumed_from"]="previous Ludis selection"
 atomic(home/"settings.json",settings);return True

def launch(home,no_browser=False):
 home=state_home(home or default_home());home.mkdir(parents=True,exist_ok=True)
 if home==default_home():recover_known_campaign(home)
 value=current(home)
 if not value:
  with (home/"launch.log").open("ab") as output:
   child=subprocess.Popen([sys.executable,"-B","-X","utf8",str(HERE/"companion.py"),"--home",str(home)],stdout=output,stderr=output,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0),cwd=str(home))
  end=time.monotonic()+30
  while time.monotonic()<end:
   value=current(home)
   if value:break
   if child.poll() is not None:
    time.sleep(.25);value=current(home)
    if value:break
    raise RuntimeError("Ludis could not start. Your campaign is preserved. Read "+str(home/"launch.log"))
   time.sleep(.1)
  if not value:raise RuntimeError("Ludis has not reported readiness. Inspect its launch.log before retrying.")
 if not no_browser and not webbrowser.open(value["url"],new=2):raise RuntimeError("Ludis is ready. Open "+value["url"])
 return value
def setup(home,dest):
 home=state_home(home or default_home());dest=canonical_path(dest)
 if dest.exists():
  binding=dest/"binding.json"
  if binding.is_file():
   prior=json.loads(binding.read_text(encoding="utf-8"))
   if prior.get("home")==str(home) and prior.get("source")==str(HERE) and prior.get("build")==build_id() and Path(prior.get("shortcut","")).is_file():return prior
  raise RuntimeError("Choose a new native folder to preserve the previous installation.")
 if dest==home or dest.is_relative_to(home) or home.is_relative_to(dest) or dest.is_relative_to(HERE.parent):raise RuntimeError("Keep the native folder, state home and program files separate.")
 if os.name!="nt":raise RuntimeError("Use launch --home on this platform; native shortcut setup is Windows-only.")
 dest.mkdir(parents=True);shutil.copy2(HERE/"ludis.ico",dest/"Ludis.ico")
 exe=Path(sys.executable);quiet=exe.with_name("pythonw.exe");exe=quiet if quiet.exists() else exe
 args=subprocess.list2cmdline([str(HERE/"companion_entry.py"),"launch","--home",str(home)])
 def quote(value):return "'"+str(value).replace("'","''")+"'"
 link=dest/"Ludis Campaign Table.lnk"
 command="$shell=New-Object -ComObject WScript.Shell;$link=$shell.CreateShortcut("+quote(link)+");$link.TargetPath="+quote(exe)+";$link.Arguments="+quote(args)+";$link.WorkingDirectory="+quote(dest)+";$link.IconLocation="+quote(str(dest/"Ludis.ico")+",0")+";$link.Description='Ludis: your campaign at the table';$link.Save()"
 command+=";$link=$shell.CreateShortcut("+quote(link)+");@{TargetPath=$link.TargetPath;Arguments=$link.Arguments;WorkingDirectory=$link.WorkingDirectory;IconLocation=$link.IconLocation}|ConvertTo-Json -Compress"
 result=subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-Command",command],check=True,capture_output=True,text=True,timeout=20,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
 if json.loads(result.stdout)!={"TargetPath":str(exe),"Arguments":args,"WorkingDirectory":str(dest),"IconLocation":str(dest/"Ludis.ico")+",0"}:raise RuntimeError("Windows could not preserve this shortcut. Choose a shorter native installation folder; the incomplete folder is retained.")
 value={"shortcut":str(link),"home":str(home),"source":str(HERE),"version":VERSION,"build":build_id()}
 (dest/"binding.json").write_text(json.dumps(value,indent=2),encoding="utf-8");return value
def configure(home,campaign,guide=None,player_pack=None,art_root=None,material_roots=None):
 from companion import atomic,load,Context
 from companion_sources import library,prepared_notes
 home=state_home(home);campaign=canonical_path(campaign)
 if home==campaign or home.is_relative_to(campaign) or home.is_relative_to(HERE.parent):raise RuntimeError("Keep companion preferences outside both campaign sources and program files.")
 value=library(campaign);settings=load(home/"settings.json",{})
 changed=settings.get("campaign_root")!=str(campaign)
 if changed:settings.pop("table_guide",None);settings.pop("player_pack",None);settings.pop("art_root",None);settings.pop("material_roots",None)
 settings["campaign_root"]=str(campaign)
 if guide:
  path=Path(guide).expanduser().resolve()
  if not path.is_file() or path.stat().st_size>2_000_000:raise RuntimeError("The table guide must be an existing bounded file.")
  body=json.loads(path.read_text(encoding="utf-8-sig"))
  if body.get("campaign_id")!=value["campaign"]["id"]:raise RuntimeError("The table guide belongs to another campaign.")
  for object_id in body.get("scenes",{}):prepared_notes(campaign,str(path),object_id)
  settings["table_guide"]=str(path)
 if art_root:
  art=Path(art_root).expanduser().resolve()
  if not art.is_dir():raise RuntimeError("Choose an existing illustration folder.")
  settings["art_root"]=str(art)
 if material_roots:
  chosen=[]
  for material_root in material_roots:
   path=canonical_path(material_root)
   if not path.is_dir():raise RuntimeError("Choose an existing material folder.")
   if str(path) not in chosen:chosen.append(str(path))
  settings["material_roots"]=chosen
 if player_pack:
  path=Path(player_pack).expanduser().resolve()
  if not path.is_file():raise RuntimeError("Select an existing exact-approved player pack.")
  settings["player_pack"]=str(path)
 home.mkdir(parents=True,exist_ok=True);atomic(home/"settings.json",settings)
 return {"configured":True,"campaign_id":value["campaign"]["id"],"home":str(home),"campaign":str(campaign),"source_mutations":0}

def install():
 root=Path(os.environ.get("LOCALAPPDATA",str(Path.home()/".local/share")))/"Collaborative Dynamics"/"Ludis Native"/(build_id().split("-")[-1]+"-"+hashlib.sha256(str(HERE).encode()).hexdigest()[:8])
 result=setup(None,root)
 command="[Console]::Write((New-Object -ComObject WScript.Shell).SpecialFolders.Item('Desktop'))"
 desktop=Path(subprocess.check_output(["powershell.exe","-NoProfile","-NonInteractive","-Command",command],text=True,timeout=15,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0)).strip())
 if not desktop.is_dir():raise RuntimeError("The native shortcut is ready at "+result["shortcut"]+". The desktop could not be located.")
 target=desktop/"Ludis Campaign Table.lnk"
 if target.exists() and target.read_bytes()!=Path(result["shortcut"]).read_bytes():
  backup=root/("previous-desktop-"+str(time.time_ns())+".lnk");shutil.copy2(target,backup)
 shutil.copy2(result["shortcut"],target);result["desktop_shortcut"]=str(target);return result

def main():
 p=argparse.ArgumentParser();sub=p.add_subparsers(dest="command",required=True);sub.add_parser("install");a=sub.add_parser("launch");a.add_argument("--home");a.add_argument("--no-browser",action="store_true");a=sub.add_parser("setup");a.add_argument("--home");a.add_argument("--destination",required=True);a=sub.add_parser("configure");a.add_argument("--home",required=True);a.add_argument("--campaign",required=True);a.add_argument("--guide");a.add_argument("--player-pack");a.add_argument("--art-root");a.add_argument("--material-root",action="append",dest="material_roots");args=p.parse_args()
 try:
  value=install() if args.command=="install" else launch(args.home,args.no_browser) if args.command=="launch" else configure(args.home,args.campaign,args.guide,args.player_pack,args.art_root,args.material_roots) if args.command=="configure" else setup(args.home,args.destination)
  if sys.stdout:print(json.dumps(value))
  return 0
 except Exception as exc:
  message="Ludis: "+str(exc)
  if sys.stderr:print(message,file=sys.stderr)
  elif os.name=="nt" and not getattr(args,"no_browser",False):ctypes.windll.user32.MessageBoxW(None,message,"Ludis",0x10)
  return 1
if __name__=="__main__":raise SystemExit(main())
