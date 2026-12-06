"""Fejlesztői szerver: web/ -> /, export/ -> /data/   (python -m generator.serve [port])"""
import http.server, os, sys
from . import config

class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        p = path.split("?", 1)[0].split("#", 1)[0]
        if p.startswith("/data/"): base, p = config.EXPORT_DIR, p[6:]
        else: base = config.WEB
        p = os.path.normpath(p.lstrip("/"))
        if p.startswith(".."): p = ""
        return str(base / p) if p != "." else str(base)
    def end_headers(self): self.send_header("Cache-Control", "no-cache"); super().end_headers()

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"http://localhost:{port}/"); http.server.ThreadingHTTPServer(("", port), H).serve_forever()
