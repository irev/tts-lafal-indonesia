"""CER tiap versi audio. Transkripsi disimpan di keluaran/<nama>/ukur.json. pakai: ukur_cer.py <berkas uji> [versi untuk dirinci ...]"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.stdout.reconfigure(encoding="utf-8")
import json, numpy as np
from lafal.jalur import KELUARAN
from lafal.ukur import hear, muat, rentang, server
from lafal.wav import read_wav, resample, write_wav
R = KELUARAN / Path(sys.argv[1]).stem; C = R / "ukur.json"; rows = json.loads(C.read_text(encoding="utf-8")) if C.exists() else {}
todo = [f for f in sorted(R.glob("*/*.wav")) if f"{f.parent.name}/{f.stem}" not in rows]
if todo:
    proc, port = server(); tmp = R / "_16k.wav"
    try:
        for f in todo: x, sr = read_wav(f); write_wav(tmp, resample(x, sr, 16000), 16000); rows[f"{f.parent.name}/{f.stem}"] = hear(port, tmp.read_bytes())
    finally: proc.kill(); tmp.unlink(missing_ok=True); C.write_text(json.dumps(rows, ensure_ascii=False, indent=0), encoding="utf-8")
L, T, mixed, M, _ = muat(sys.argv[1], rows)
for v, x in sorted(M.items(), key=lambda a: a[1].mean()):
    print(f"{v:48} CER %.1f%% (%.1f-%.1f)" % tuple(rentang(x)), f" Indonesia {x[~mixed].mean():.1%}", f" campuran {x[mixed].mean():.1%}" if mixed.any() else "", f" tepat {np.mean(x == 0):.0%}")
for v in sys.argv[2:]:
    print("##", v)
    for i in np.argsort(-M[v])[:10]: print(f"{M[v][i]:4.0%} {T[i]} => {rows[f'{v}/{i + 1:03}-1']!r}")
