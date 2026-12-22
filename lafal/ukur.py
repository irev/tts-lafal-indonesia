"""Tulis ulang audio dengan Whisper dan hitung persentase huruf yang salah (CER)."""
import json, os, re, shutil, socket, subprocess, time, urllib.request, uuid
import numpy as np
from .kitten import parse
from .jalur import MODEL, baris
from .normalisasi import normalize
def clean(t): return re.sub(r"[^a-z0-9]", "", normalize(t).lower())
def cer(ref, hyp):
    a, b = clean(ref), clean(hyp); row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, row[0] = row[0], i
        for j, y in enumerate(b, 1): prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (x != y))
    return row[-1] / len(a)
def server():
    exe = os.environ.get("WHISPER_SERVER") or shutil.which("whisper-server")
    if not exe: raise SystemExit("whisper-server tidak ditemukan; isi WHISPER_SERVER dengan letaknya")
    with socket.socket() as s: s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    model = next((MODEL / "whisper").glob("*.bin"))
    p = subprocess.Popen([str(exe), "-m", str(model), "--host", "127.0.0.1", "--port", str(port), "-l", "id", "-t", "4", "-fa"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(160):
        try: socket.create_connection(("127.0.0.1", port), 0.5).close(); return p, port
        except OSError:
            if p.poll() is not None: raise SystemExit("whisper-server berhenti")
            time.sleep(0.25)
    p.kill(); raise SystemExit("whisper-server tidak siap")
def hear(port, wav):
    b = uuid.uuid4().hex
    body = b"".join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in {"response_format": "json", "language": "id", "temperature": "0"}.items())
    body += f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="a.wav"\r\n\r\n'.encode() + wav + f"\r\n--{b}--\r\n".encode()
    r = urllib.request.Request(f"http://127.0.0.1:{port}/inference", body, {"Content-Type": f"multipart/form-data; boundary={b}"})
    return json.load(urllib.request.urlopen(r, timeout=60))["text"].strip()

def muat(berkas, rows):
    """(kalimat bertanda, teks, apakah campuran, {versi: CER tiap kalimat})"""
    L = baris(berkas); T = [parse(l)[0] for l in L]; mixed = np.array(["{" in l or "(" in l for l in L]); S = {}
    for k, h in rows.items(): v, n = k.split("/"); i = int(n.split("-")[0]) - 1; S.setdefault(v, {}).setdefault(i, []).append(cer(T[i], h))
    return L, T, mixed, {v: np.array([np.mean(s[i]) for i in range(len(T))]) for v, s in S.items() if len(s) == len(T)}, S

def rentang(x, n=10000):
    """Rata-rata dan rentang 95% (bootstrap per kalimat), dalam persen."""
    d = np.random.default_rng(0).integers(0, len(x), (n, len(x))); return [100 * float(y) for y in (x.mean(), *np.percentile(x[d].mean(1), [2.5, 97.5]))]
