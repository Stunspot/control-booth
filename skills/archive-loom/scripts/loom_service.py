"""Owned loopback lifetime for the Archive Loom library; no background agent."""
from __future__ import annotations
import hashlib,json,os,secrets,threading,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
VERSION="0.6.3"
def build_id():
    h=hashlib.sha256(b"archive-loom-companion-20261015")
    for p in sorted([*ROOT.glob("scripts/*.py"),*ROOT.glob("assets/explorer/*.js"),*ROOT.glob("assets/explorer/*.html"),*ROOT.glob("assets/explorer/*.css")]):
        h.update(p.relative_to(ROOT).as_posix().encode());h.update(p.read_bytes())
    return "archive-loom-"+VERSION+"-"+h.hexdigest()[:12]
def atomic(path,value):
    temp=path.with_name(path.name+"."+secrets.token_hex(5)+".tmp")
    with temp.open("w",encoding="utf-8") as f:
        json.dump(value,f);f.flush();os.fsync(f.fileno())
    os.replace(temp,path)
class ServiceLease:
    def __init__(self,directory,name="service.lock"):self.path=directory/name;self.file=None
    def __enter__(self):
        self.file=self.path.open("a+b");self.file.seek(0)
        if not self.file.read(1):self.file.write(b"0");self.file.flush()
        self.file.seek(0)
        try:
            if os.name=="nt":
                import msvcrt
                msvcrt.locking(self.file.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(self.file,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError:
            self.file.close();self.file=None;raise RuntimeError("This archive already has an active library. Reopen its installed shortcut.")
        return self
    def __exit__(self,*args):
        if self.file:self.file.close()
class Lifetime:
    def __init__(self,server,directory,archive_id):
        self.server=server;self.path=directory/"service.json";self.clients={};self.lock=threading.Lock();self.created=time.monotonic();self.last=self.created;self.seen=False;self.closing=False;self.done=threading.Event()
        self.identity={"app":"archive-loom-library-v2","version":VERSION,"build":build_id(),"archive_id":archive_id,"pid":os.getpid(),"instance":secrets.token_urlsafe(18),"url":"http://127.0.0.1:"+str(server.server_port)+"/"}
        atomic(self.path,self.identity)
        self.thread=threading.Thread(target=self.watch,daemon=True,name="loom-lifetime");self.thread.start()
    def heartbeat(self,client,leaving=False):
        if not isinstance(client,str) or not 1<=len(client)<=80:raise ValueError("Invalid browser session")
        with self.lock:
            self.seen=True;self.last=time.monotonic()
            if leaving:self.clients.pop(client,None)
            else:self.clients[client]=self.last
        return {"closing":self.closing}
    def stop(self):
        if not self.closing:
            self.closing=True
            threading.Thread(target=self.server.shutdown,daemon=True).start()
    def watch(self):
        while not self.done.wait(1):
            with self.lock:
                now=time.monotonic();self.clients={k:v for k,v in self.clients.items() if now-v<90}
                idle=not self.clients and now-self.last>90 if self.seen else now-self.created>180
            if idle:self.stop();return
    def close(self):
        self.done.set()
        try:
            if json.loads(self.path.read_text())["instance"]==self.identity["instance"]:self.path.unlink()
        except (OSError,ValueError,KeyError):pass