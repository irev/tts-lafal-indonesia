"""j/c di awal ujaran: panjang dan keras desis sebelum vokal bersuara penuh. pakai: ukur_bunyi_jc.py [versi,...]"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
from lafal.hembusan import _low, _rms, MS
from lafal.kitten import Voice, pilihan
from lafal.piper_id import PiperIndonesia
from lafal.wav import resample
W = {"j": "Jalan raya.|Jangan lupa.|Jari tangan.|Jauh sekali.|Jadi begini.|Jam dua.|Jika ada.|Jeruk manis.".split("|"), "c": "Cari dulu.|Cuaca cerah.|Coba lagi.|Cinta damai.|Cepat pulang.|Cabai merah.|Cukup jauh.|Cicak kecil.".split("|")}
def initial(x):
    low, hi = _rms(_low(x), 10), _rms(np.diff(x, prepend=x[:1]), 3); on = next(i for i in range(len(hi)) if hi[i] > .08 * np.percentile(hi, 95)); b = min(len(low) - 13, on + 300); pk = low[on:b].max()
    v = next((t for t in range(on, b) if low[t] > .5 * pk and low[t:t + 15].min() > .5 * pk), on + 1); X = np.diff(x)
    f = lambda a, z: 10 * np.log10(np.sum(np.abs(np.fft.rfft(x[a * MS:z * MS] * np.hanning((z - a) * MS)))[np.fft.rfftfreq((z - a) * MS, 1 / 24000) > 2500] ** 2) / (z - a) + 1e-9)
    if v - on < 6: return v - on, -40.0
    return v - on, max(-40.0, f(on, v) - f(v + 25, v + 75))
def report(name, say):
    o = []
    for c, L in W.items(): r = np.array([initial(say(t)) for t in L]); o.append(f"{c}: {np.median(r[:,0]):3.0f} ms, desis {np.median(r[:,1]):5.1f} dB")
    print(f"{name:24}", " | ".join(o), flush=True)
if __name__ == "__main__":
    n = PiperIndonesia(); report("Piper Indonesia", lambda t: resample(n.say(t), n.rate, 24000)); v = Voice()
    for kode in (sys.argv[1] if len(sys.argv) > 1 else "eleanor,grace,diana,serena,otis").split(","): who, a = pilihan(kode); report(kode, lambda t: v.say(t, who, **a))
