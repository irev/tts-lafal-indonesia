"""k/t/p di akhir ujaran: seberapa keras letupan penutupnya dibanding vokal? pakai: ukur_bunyi_akhir.py [versi,...]"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
from lafal.hembusan import _low, _rms, MS
from lafal.kitten import Voice, pilihan
from lafal.piper_id import PiperIndonesia
from lafal.wav import resample
W = {"k": "Ini kakek.|Itu bapak.|Saya tidak.|Dia naik.|Itu anak.|Hari esok.|Ibu masak.|Itu baik.|Dia duduk.|Itu rusak.".split("|"), "t": "Dia sakit.|Itu berat.|Dia dekat.|Itu surat.|Sudah lewat.|Itu coklat.".split("|"), "p": "Itu atap.|Sudah siap.|Itu asap.|Dia hidup.|Itu lengkap.|Sudah tutup.".split("|")}
def final(x):
    low, hi = _rms(_low(x), 16), _rms(np.diff(x, prepend=x[:1]), 3); mx = low.max()
    v = max(t for t in range(len(low) - 40) if low[t:t + 40].min() > .04 * mx) + 40        # ujung bagian bersuara terakhir (>= 40 ms)
    while v < len(low) - 1 and low[v] > .04 * mx: v += 1
    vow = np.sqrt(np.mean(np.diff(x[max(0, v - 75) * MS:(v - 20) * MS]) ** 2)) + 1e-9; a = v + 15
    if a >= len(hi) - 5: return -60.0, 0
    j = a + int(np.argmax(hi[a:])); return max(-60.0, 20 * np.log10(hi[j] / vow + 1e-9)), j - v

def report(name, say):
    o = []
    for c, L in W.items():
        r = np.array([final(say(t)) for t in L]); o.append(f"{c}: {np.median(r[:,0]):5.1f} dB, {np.median(r[:,1]):3.0f} ms")
    print(f"{name:26}", " | ".join(o), flush=True)
if __name__ == "__main__":
    n = PiperIndonesia(); report("Piper Indonesia", lambda t: resample(n.say(t), n.rate, 24000)); v = Voice()
    for kode in (sys.argv[1] if len(sys.argv) > 1 else "eleanor,grace,diana,serena,otis").split(","): who, a = pilihan(kode); report(kode, lambda t: v.say(t, who, **a))
