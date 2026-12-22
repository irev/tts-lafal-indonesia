"""t/p/k di awal ujaran: letupan = awal suara. Bandingkan suara Indonesia asli dengan Kitten. pakai: ukur_bunyi_awal.py [versi,...]"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
from lafal.hembusan import _low, _rms, MS
from lafal.kitten import Voice, pilihan
from lafal.piper_id import PiperIndonesia
from lafal.wav import resample
W = {"t": "Tadi pagi.|Telur ayam.|Tolong saya.|Tidak ada.|Tiga hari.|Tutup saja.|Teman saya.|Tanah luas.|Tujuh orang.|Tembok rumah.".split("|"),
     "p": "Pagi ini.|Pasar baru.|Pintu rumah.|Padi muda.|Pulang saja.|Pedas sekali.|Pohon besar.|Putih semua.".split("|"),
     "k": "Kami ada.|Kopi hangat.|Kucing hitam.|Kamu bisa.|Kota lama.|Kecil sekali.|Kura kura.|Kita di sini.".split("|")}
def initial(x):
    """(VOT ms, desis dB relatif vokal, puncak letupan dB relatif vokal) untuk konsonan pertama."""
    low, hi = _rms(_low(x), 6), _rms(np.diff(x, prepend=x[:1]), 2); on = next(i for i in range(len(hi)) if hi[i] > 0.06 * np.percentile(hi, 95)); b = min(len(low) - 13, on + 250)
    pk = low[on:b].max(); v = next((t for t in range(on, b) if low[t] > .3 * pk and low[t:t + 12].mean() > .3 * pk), None)
    if v is None: return None
    v += 3; vow = np.sqrt(np.mean(np.diff(x[(v + 20) * MS:(v + 70) * MS]) ** 2)) + 1e-9
    seg = np.diff(x[on * MS:max(v - 3, on + 4) * MS]); return v - on, 20 * np.log10(np.sqrt(np.sum(seg ** 2) / (50 * MS)) / vow + 1e-9), 20 * np.log10(hi[on:max(v, on + 3)].max() / vow + 1e-9)
def report(name, say):
    out = []
    for c, L in W.items():
        r = [m for t in L for m in [initial(say(t))] if m]; a = np.array(r); out.append(f"{c}: {np.median(a[:,0]):3.0f} ms, desis {np.median(a[:,1]):5.1f} dB, puncak {np.median(a[:,2]):5.1f} dB")
    print(f"{name:22}", " | ".join(out), flush=True)
if __name__ == "__main__":
    n = PiperIndonesia(); report("Piper Indonesia", lambda t: resample(n.say(t), n.rate, 24000)); v = Voice()
    for kode in (sys.argv[1] if len(sys.argv) > 1 else "eleanor,grace,diana,serena,otis").split(","): who, a = pilihan(kode); report(kode, lambda t: v.say(t, who, **a))
