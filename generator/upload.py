"""SFTP (paramiko, alap) vagy FTP/FTPS feltöltés. Csak a változott fájl megy fel; .part -> átnevezés; a manifest.json mindig utolsó.
.env: CSIGA_PROTO (sftp|ftp|ftps), CSIGA_FTP_HOST/PORT/USER/PASS/KEY/DIR (DIR relatív útvonal a tárhely gyökeréhez)."""
import hashlib, json, os, re
from . import config

STATE = config.DATA / "upload_state.json"

def load_env(path=None):
    env = dict(os.environ); p = path or config.ROOT / ".env"
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                v = re.split(r"\s#", v, 1)[0].strip().strip('"').strip("'")     # sor végi "# megjegyzés" levágása
                env.setdefault(k.strip(), v)
    return env

def sha(path): return hashlib.sha256(open(path, "rb").read()).hexdigest()

def pending(files, state):
    """Változott fájlok; a manifest.json a lista végén."""
    ch = [(p, rel) for p, rel in files if state.get(rel) != sha(p)]
    return sorted(ch, key=lambda x: x[1] == "manifest.json")

class SFTP:
    def __init__(self, e):
        import paramiko
        self.t = paramiko.Transport((e["CSIGA_FTP_HOST"], int(e.get("CSIGA_FTP_PORT") or 22)))
        kw = {"username": e["CSIGA_FTP_USER"]}
        if e.get("CSIGA_FTP_KEY"): kw["pkey"] = paramiko.RSAKey.from_private_key_file(e["CSIGA_FTP_KEY"])
        else: kw["password"] = e.get("CSIGA_FTP_PASS", "")
        self.t.connect(**kw); self.c = paramiko.SFTPClient.from_transport(self.t); self.dir = (e.get("CSIGA_FTP_DIR") or "").strip("/")
        self.mkdirs()
    def mkdirs(self):
        cur = ""
        for part in [x for x in self.dir.split("/") if x]:
            cur = f"{cur}/{part}" if cur else part
            try: self.c.stat(cur)
            except IOError: self.c.mkdir(cur)
    def put(self, local, rel):
        dst = f"{self.dir}/{rel}" if self.dir else rel; tmp = dst + ".part"
        self.c.put(local, tmp)
        try: self.c.posix_rename(tmp, dst)
        except Exception:
            try: self.c.remove(dst)
            except IOError: pass
            self.c.rename(tmp, dst)
    def count(self): return len(self.c.listdir(self.dir or "."))
    def put_parent(self, local, name, force=False):
        parent = self.dir.rsplit("/", 1)[0] if "/" in self.dir else ""
        dst = f"{parent}/{name}" if parent else name
        try: self.c.stat(dst); exists = True
        except IOError: exists = False
        if exists and not force: return None
        self.c.put(local, dst + ".part")
        try: self.c.posix_rename(dst + ".part", dst)
        except Exception:
            try: self.c.remove(dst)
            except IOError: pass
            self.c.rename(dst + ".part", dst)
        return dst
    def close(self): self.c.close(); self.t.close()

class FTP:
    def __init__(self, e):
        import ftplib
        cls = ftplib.FTP_TLS if e.get("CSIGA_PROTO") == "ftps" else ftplib.FTP
        self.f = cls(); self.f.connect(e["CSIGA_FTP_HOST"], int(e.get("CSIGA_FTP_PORT") or 21), timeout=60)
        self.f.login(e["CSIGA_FTP_USER"], e.get("CSIGA_FTP_PASS", ""))
        if hasattr(self.f, "prot_p"): self.f.prot_p()
        for part in [x for x in (e.get("CSIGA_FTP_DIR") or "").strip("/").split("/") if x]:
            try: self.f.cwd(part)
            except Exception: self.f.mkd(part); self.f.cwd(part)
    def put(self, local, rel):
        with open(local, "rb") as fh: self.f.storbinary(f"STOR {rel}.part", fh)
        try: self.f.delete(rel)
        except Exception: pass
        self.f.rename(rel + ".part", rel)
    def count(self): return len(self.f.nlst())
    def put_parent(self, local, name, force=False):
        self.f.cwd("..")
        if name in self.f.nlst() and not force: return None
        with open(local, "rb") as fh: self.f.storbinary(f"STOR {name}.part", fh)
        try: self.f.delete(name)
        except Exception: pass
        self.f.rename(name + ".part", name); return name
    def close(self):
        try: self.f.quit()
        except Exception: pass

def upload(files, dry_run=False, env=None, client=None, log=print):
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    todo = pending(files, state)
    if dry_run:
        log(f"[dry-run] feltöltendő: {len(todo)} fájl"); [log(f"  {rel}  ({os.path.getsize(p)} B)") for p, rel in todo]; return todo
    if not todo: log("upload: nincs változás"); return todo
    env = env or load_env()
    for k in ("CSIGA_FTP_HOST", "CSIGA_FTP_USER"):
        if not env.get(k): raise SystemExit(f"Hiányzó beállítás a .env-ben: {k}")
    cl = client or (FTP(env) if env.get("CSIGA_PROTO", "sftp") in ("ftp", "ftps") else SFTP(env))
    try:
        for p, rel in todo:
            cl.put(str(p), rel); state[rel] = sha(p); STATE.parent.mkdir(exist_ok=True); STATE.write_text(json.dumps(state))
            log(f"  feltöltve: {rel}")
    finally: cl.close()
    return todo


def make_client(env): return FTP(env) if env.get("CSIGA_PROTO", "sftp") in ("ftp", "ftps") else SFTP(env)

def main(argv=None):
    """python -m generator.upload --test | --index [--force]"""
    import argparse, sys
    ap = argparse.ArgumentParser(); ap.add_argument("--test", action="store_true"); ap.add_argument("--index", action="store_true"); ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv); env = load_env()
    try:
        cl = make_client(env)
        try:
            if a.test: print(f"Kapcsolat rendben, a(z) '{env.get('CSIGA_FTP_DIR') or '/'}' mappa elérhető ({cl.count()} elem benne).")
            if a.index:
                r = cl.put_parent(str(config.WEB / "index.html"), "index.html", a.force)
                if r is None: print("MÁR_VAN"); return 3
                print(f"index.html feltöltve: {r}")
        finally: cl.close()
    except SystemExit: raise
    except Exception as e:
        print(f"Hiba: {type(e).__name__}: {e}"); return 1
    return 0

if __name__ == "__main__":
    import sys; sys.exit(main())
