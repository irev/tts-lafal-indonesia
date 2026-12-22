"""Semua angka makalah dihitung di sini dari transkripsi mentah -> makalah/sumber/angka.json"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.stdout.reconfigure(encoding="utf-8")
import json, numpy as np
from lafal.jalur import HASIL
from lafal.ukur import muat, rentang as q
PAIRS = [("grace+halus+akhir2+es100-0", "grace+halus+akhir2"), ("grace+halus+akhir2+es100-0", "piper-id"), ("diana+halus+aman4_10_22+akhir2+laju90", "diana+halus+akhir2+laju90"), ("serena+halus+jc+aman4_10_22+akhir2", "serena+halus+akhir2"), ("otis+halus+jc+aman4_10_22+akhir2", "otis+halus+akhir2"), ("diana+halus+laju90", "diana+laju90"), ("grace+halus", "grace"), ("eleanor+halus", "eleanor"), ("grace+halus", "piper-id"), ("eleanor+halus+akhir", "eleanor+halus"), ("grace+halus+akhir", "grace+halus"), ("kokoro-bm_george+halus+akhir+laju108", "kokoro-bm_george+halus+akhir"), ("kokoro-bm_george+halus+akhir+laju115", "kokoro-bm_george+halus+akhir"), ("grace+halus+akhir", "piper-id"), ("eleanor+halus+akhir", "piper-id"), ("diana+halus+laju90", "piper-id"), ("eleanor+halus", "piper-id"), ("eleanor+halus+jc+aman4_10_22+akhir2", "eleanor+halus+akhir2"), ("grace+halus+jc+aman4_10_22+akhir2", "grace+halus+akhir2"), ("grace+halus+jc+aman4_10_22+akhir2+es100-0", "grace+halus+jc+aman4_10_22+akhir2"), ("grace+halus+jc+aman4_10_22+akhir2+es100-0", "grace+halus+akhir2"), ("eleanor+halus+jc+aman4_10_22+akhir2", "piper-id"), ("grace+halus+akhir2", "piper-id")]; beda = {}; murni = {}; tanpa11 = {}
def table(nama):
    L, T, mx, M, S = muat(f"{nama}.txt", json.loads((HASIL / f"transkripsi/{nama}.json").read_text(encoding="utf-8")))
    for a, b in PAIRS:
        if a in M and b in M: y = M[a] - M[b]; beda[f"{nama}: {a} - {b}"] = q(y); murni[f"{nama}: {a} - {b}"] = q(y[~mx])
    if nama == "uji-e": tanpa11.update({v: 100 * float(np.delete(x, 10).mean()) for v, x in M.items()})   # kalimat 11: Whisper menulis kalimat yang tidak diucapkan
    return {v: {"cer": q(x), "id": 100 * float(x[~mx].mean()), "mix": 100 * float(x[mx].mean()) if mx.any() else None, "tepat": 100 * float(np.mean([np.mean(np.array(S[v][i]) == 0) for i in range(len(T))]))} for v, x in M.items()}
out = {n: table(n) for n in ("uji-a", "setel-b", "uji-b", "uji-c", "uji-d", "uji-e", "uji-f")}; out |= {"beda": beda, "murni": murni, "tanpa11": tanpa11}
(Path(__file__).parent / "sumber/angka.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
for n in ("uji-e", "uji-f"):
    print(n)
    for v, x in sorted(out[n].items(), key=lambda a: a[1]["cer"][0]): print(f"  {v:54} %.1f%% (%.1f-%.1f)" % tuple(x["cer"]))
