"""Install and open an identity-checked Archive Loom local library."""
from __future__ import annotations
import argparse,ctypes,json,os,shutil,subprocess,sys,time,urllib.request,webbrowser
from pathlib import Path
# Explicit extended Windows paths let importlib find adjacent modules after deep extraction.
_module_dir = str(Path(__file__).resolve().parent)
if sys.platform == "win32" and not _module_dir.startswith("\\\\?\\"):
    _module_dir = ("\\\\?\\UNC\\" + _module_dir[2:]) if _module_dir.startswith("\\\\") else ("\\\\?\\" + _module_dir)
sys.path.insert(0, _module_dir)
from loom_core import Vault
from loom_service import ROOT,build_id,VERSION
def canonical_path(value):
    path = Path(value).expanduser().resolve()
    text = str(path)
    if sys.platform == "win32":
        if text.lower().startswith("\\\\?\\unc\\"):
            text = "\\\\" + text[8:]
        elif text.startswith("\\\\?\\"):
            text = text[4:]
    return Path(text)

ROOT=canonical_path(ROOT)

def archive_path(value):
    path=canonical_path(value)
    if path==Path(path.anchor) or path==ROOT or path.is_relative_to(ROOT) or ROOT.is_relative_to(path):
        raise RuntimeError("Choose an archive folder outside the installed Archive Loom program files.")
    return path

def status(vault):
    try:
        s=json.loads((vault/".archive-loom/service.json").read_text())
        url=s["url"]
        if not url.startswith("http://127.0.0.1:"):return None
        with urllib.request.urlopen(url+"_explorers_health",timeout=2) as r:live=json.load(r)
        if live.get("app")!="archive-loom-library-v2" or live.get("instance")!=s.get("instance") or live.get("archive_id")!=Vault(vault).state["archive_id"]:return None
        if live.get("build")!=build_id():s=dict(s,update_available=True)
        return s
    except (OSError,ValueError,KeyError):return None
def launch(vault,no_browser=False):
    vault=archive_path(vault)
    Vault.initialize(vault)
    current=status(vault)
    if current is None:
        log=(vault/".archive-loom/launch.log").open("ab")
        child=subprocess.Popen([sys.executable,"-X","utf8",str(ROOT/"scripts/loom.py"),"--vault",str(vault),"serve","--port","0"],stdout=log,stderr=log,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0));log.close()
        until=time.monotonic()+180
        while time.monotonic()<until:
            current=status(vault)
            if current:break
            if child.poll() is not None:
                # A concurrent launch may have won the lease.
                time.sleep(.3);current=status(vault)
                if current:break
                raise RuntimeError("Archive Loom could not start. Your archive is preserved. Read "+str(vault/".archive-loom/launch.log"))
            time.sleep(.15)
        if current is None:
            # Stop only the exporter process created by this launch; it must not outlive a failed handoff.
            if child.poll() is None:
                child.terminate()
                try: child.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    child.kill(); child.wait(timeout=5)
            raise RuntimeError("Archive Loom has not reported readiness after three minutes. Its launch process was stopped; check its launch.log before retrying.")
    if not no_browser and not webbrowser.open(current["url"],new=2):raise RuntimeError("Library is ready. Open "+current["url"])
    return current
def ps(value):return "'"+str(value).replace("'","''")+"'"
def setup(vault,destination):
    vault=archive_path(vault);dest=canonical_path(destination)
    if dest.exists():raise RuntimeError("Installation folder exists; choose a new folder so prior files remain recoverable.")
    if dest==vault or dest.is_relative_to(vault) or vault.is_relative_to(dest) or dest.is_relative_to(ROOT):raise RuntimeError("Keep native launch files, archive and source folders separate.")
    if os.name!="nt":raise RuntimeError("Use loom.py serve on this platform; this installer creates a Windows shortcut.")
    dest.mkdir(parents=True);icon=dest/"Archive Loom.ico";shutil.copy2(ROOT/"assets/explorer/archive-loom.ico",icon)
    exe=Path(sys.executable);quiet=exe.with_name("pythonw.exe");exe=quiet if quiet.exists() else exe
    arguments=subprocess.list2cmdline([str(ROOT/"scripts/loom_entry.py"),"launch","--vault",str(vault)])
    link=dest/"Archive Loom.lnk"
    command="$w=New-Object -ComObject WScript.Shell;$s=$w.CreateShortcut("+ps(link)+");$s.TargetPath="+ps(exe)+";$s.Arguments="+ps(arguments)+";$s.WorkingDirectory="+ps(dest)+";$s.IconLocation="+ps(str(icon)+",0")+";$s.Description='Watch and rediscover your Archive Loom collection';$s.Save()"
    command+=";$s=$w.CreateShortcut("+ps(link)+");@{TargetPath=$s.TargetPath;Arguments=$s.Arguments;WorkingDirectory=$s.WorkingDirectory;IconLocation=$s.IconLocation}|ConvertTo-Json -Compress"
    result=subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-Command",command],check=True,capture_output=True,text=True,timeout=20,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    expected={"TargetPath":str(exe),"Arguments":arguments,"WorkingDirectory":str(dest),"IconLocation":str(icon)+",0"}
    if json.loads(result.stdout)!=expected:raise RuntimeError("Windows could not preserve this shortcut. Choose a shorter native installation folder; the incomplete folder is retained.")
    binding={"shortcut":str(link),"vault":str(vault),"source":str(ROOT),"version":VERSION,"icon":str(icon)}
    (dest/"binding.json").write_text(json.dumps(binding,indent=2),encoding="utf-8");return binding
def main():
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest="command",required=True)
    a=sub.add_parser("launch");a.add_argument("--vault",required=True);a.add_argument("--no-browser",action="store_true")
    a=sub.add_parser("setup");a.add_argument("--vault",required=True);a.add_argument("--destination",required=True)
    args=p.parse_args()
    try:
        result=launch(args.vault,args.no_browser) if args.command=="launch" else setup(args.vault,args.destination)
        if sys.stdout:print(json.dumps(result))
        return 0
    except Exception as e:
        message="Archive Loom: "+str(e)
        if sys.stderr:print(message,file=sys.stderr)
        elif os.name=="nt" and not getattr(args,"no_browser",False):ctypes.windll.user32.MessageBoxW(None,message,"Archive Loom",0x10)
        return 1
if __name__=="__main__":raise SystemExit(main())