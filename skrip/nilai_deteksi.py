"""Salah bahasa per kata: pendeteksi baru dan pendeteksi sederhana. pakai: nilai_deteksi.py uji-a.txt"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.stdout.reconfigure(encoding="utf-8")
import json, math, re, time
from lafal.deteksi import Detector
from lafal.jalur import MODEL, baris
from lafal.kata_inggris import split_languages
TAG = re.compile(r"\{([^}]+)\}|<([^>]+)>|\(([^)]+)\)|\[([^|\]]+)\|[^\]]+\]|([^{<(\[]+)")
def parse(line):
    text, want = "", []
    for en, any_, name, idn, rest in TAG.findall(line):
        s, l = (en, "en") if en else (any_, "?") if any_ else (name, "en") if name else (idn, "id") if idn else (rest, "id")
        text += s; want += [l] * len(s)
    return text, want
t0 = time.perf_counter(); det = Detector(); load = time.perf_counter() - t0
g2p = json.loads((MODEL / "g2p-id/dict.json").read_text(encoding="utf-8"))
def new(text):
    got = ["id"] * len(text)
    for a, b, l, _ in det.label(text): got[a:b] = [l] * (b - a)
    return got
def old(text):
    got, i = ["id"] * len(text), 0
    for l, part in split_languages(text, g2p):
        for c in part:
            while i < len(text) and text[i] != c: i += 1
            if i < len(text): got[i] = l; i += 1
    return got
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; m = p + z * z / 2 / n; r = z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n); return (m - r) / d, (m + r) / d
lines = baris(sys.argv[1])
for name, f in (("pendeteksi sederhana", old), ("pendeteksi baru", new)):
    n = {}; bad = {}; t = 0; wrong = []; okline = 0
    for line in lines:
        text, want = parse(line); s = time.perf_counter(); got = f(text); t += time.perf_counter() - s; clean = True
        for m in re.finditer(r"[A-Za-z]+(?:['’][A-Za-z]+)*", text):
            w = [want[i] for i in range(*m.span()) if want[i] != "?"]
            if not w: continue
            k = "berimbuhan" if len(set(w)) > 1 else "Inggris/nama asing" if w[0] == "en" else "Indonesia"
            n[k] = n.get(k, 0) + 1
            if any(want[i] != "?" and want[i] != got[i] for i in range(*m.span())):
                bad[k] = bad.get(k, 0) + 1; clean = False; wrong.append(f"{m.group()}({k[0]}: {''.join('E' if g == 'en' else 'i' for g in got[m.start():m.end()])})")
        okline += clean
    N, B = sum(n.values()), sum(bad.values()); lo, hi = wilson(B, N)
    print(f"\n{name}: salah {B}/{N} = {B/N:.1%} (95% {lo:.1%}-{hi:.1%}); kalimat bersih {okline}/{len(lines)}; {1000*t/len(lines):.2f} ms/kalimat")
    print("  ", {k: f"{bad.get(k, 0)}/{v}" for k, v in n.items()}); print("  ", ", ".join(wrong))
print(f"\nmuat pendeteksi {load:.1f} dtk")
