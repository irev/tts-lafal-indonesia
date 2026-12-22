"""Kuesioner suara lokal. Jawaban tersimpan otomatis di kuesioner/jawaban.db. pakai: python server.py [port]
Hanya melayani komputer ini (127.0.0.1)."""
import json, sqlite3, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
H = Path(__file__).resolve().parent; ROOT = H.parent / "keluaran"; PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8791
FIELDS = set("kejelasan kealamian indonesia inggris campuran aksen desis tempo lama pakai janggal catatan pilihan favorit kedua".split())

def db():
    c = sqlite3.connect(H / "jawaban.db", timeout=10)
    c.execute("CREATE TABLE IF NOT EXISTS jawaban(butir TEXT, bidang TEXT, nilai TEXT, waktu TEXT, PRIMARY KEY(butir, bidang))")
    c.execute("CREATE TABLE IF NOT EXISTS log(id INTEGER PRIMARY KEY, butir TEXT, bidang TEXT, nilai TEXT, waktu TEXT)")
    return c

def items(): return json.loads((H / "butir.json").read_text(encoding="utf-8"))

class Web(BaseHTTPRequestHandler):
    def reply(self, code, body, kind="application/json"):
        body = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code); self.send_header("Content-Type", kind + ("; charset=utf-8" if "audio" not in kind else "")); self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(body)
    def local(self): return self.headers.get("Host") in (f"127.0.0.1:{PORT}", f"localhost:{PORT}")
    def do_GET(self):
        if not self.local(): return self.reply(403, {"galat": "hanya lokal"})
        if self.path == "/": return self.reply(200, (H / "halaman.html").read_bytes(), "text/html")
        if self.path == "/butir":  # tanpa nama suara
            c = db(); saved = {f"{a}|{b}": v for a, b, v in c.execute("SELECT butir, bidang, nilai FROM jawaban")}; c.close()
            return self.reply(200, {"butir": [{"id": i["id"], "jenis": i["jenis"], "judul": i["judul"], "klip": [{"label": k["label"], "teks": k["teks"], "url": f"/audio/{i['id']}/{n}"} for n, k in enumerate(i["klip"])]} for i in items()], "jawaban": saved})
        if self.path.startswith("/audio/"):
            try: _, _, a, n = self.path.split("/"); f = next(i for i in items() if i["id"] == a)["klip"][int(n)]["berkas"]; return self.reply(200, (ROOT / f).read_bytes(), "audio/wav")
            except (StopIteration, ValueError, IndexError, OSError): pass
        self.reply(404, {"galat": "tidak ada"})
    def do_POST(self):
        if not self.local() or self.headers.get("Origin") not in (f"http://127.0.0.1:{PORT}", f"http://localhost:{PORT}") or self.path != "/jawab": return self.reply(403, {"galat": "ditolak"})
        try:
            d = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 20000))); b, f, v = d["butir"], d["bidang"], str(d["nilai"])[:4000]
            if f not in FIELDS or b not in {i["id"] for i in items()}: raise ValueError
        except (ValueError, KeyError, TypeError): return self.reply(400, {"galat": "isian tidak dikenal"})
        t = time.strftime("%Y-%m-%dT%H:%M:%S"); c = db()
        with c: c.execute("INSERT OR REPLACE INTO jawaban VALUES(?,?,?,?)", (b, f, v, t)); c.execute("INSERT INTO log(butir,bidang,nilai,waktu) VALUES(?,?,?,?)", (b, f, v, t))
        c.close(); self.reply(200, {"ok": True})
    def log_message(self, *a): pass

if __name__ == "__main__":
    print(f"Kuesioner: http://127.0.0.1:{PORT}", flush=True); ThreadingHTTPServer(("127.0.0.1", PORT), Web).serve_forever()
