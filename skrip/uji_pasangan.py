"""Apakah t/p/k tetap berbeda dari d/b/g? Whisper memilih kata yang lebih dekat dari pasangannya. pakai: uji_pasangan.py <versi,...> [pasangan-awal.txt|pasangan-akhir.txt]"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.stdout.reconfigure(encoding="utf-8")
import re, numpy as np
from difflib import SequenceMatcher
from lafal.jalur import KELUARAN, baris
from lafal.kitten import Voice, pilihan
from lafal.ukur import hear, server
from lafal.wav import resample, write_wav
P = [l.split() for l in baris(sys.argv[2] if len(sys.argv) > 2 else "pasangan-awal.txt")]; v = Voice(); proc, port = server(); tmp = KELUARAN / "_pasangan.wav"; out = {}
near = lambda w, h: max((SequenceMatcher(None, w, x).ratio() for x in re.findall("[a-z]+", h.lower())), default=0)
try:
    for name in sys.argv[1].split(","):
        who, kw = pilihan(name)
        r = {"keras": [], "lunak": []}; salah = []
        for a, b in P:
            for kind, w, other in (("keras", a, b), ("lunak", b, a)):
                write_wav(tmp, resample(v.say(f"Ini kata {w}, {w}.", who, **kw), 24000, 16000), 16000); h = hear(port, tmp.read_bytes()); h2 = re.sub(r"^\W*ini kata", "", h.lower()); s, t = near(w, h2), near(other, h2)
                r[kind].append(1 if s > t else 0.5 if s == t else 0)
                if s <= t: salah.append(f"{w}→{h2.strip(' .')}")
        out[name] = {k: float(np.mean(x)) for k, x in r.items()}; print(f"{name:26} t/p/k benar {np.mean(r['keras']):.0%}  d/b/g benar {np.mean(r['lunak']):.0%}  | {'; '.join(salah)}", flush=True)
finally: proc.kill(); tmp.unlink(missing_ok=True)
