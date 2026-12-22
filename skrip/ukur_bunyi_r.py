"""r sebelum konsonan (pergi). r Inggris menurunkan forman ketiga (F3); r Indonesia tidak. Ukur F3 terendah pada suku pertama dan banyaknya getaran. pakai: ukur_bunyi_r.py [versi,...]"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
from scipy.linalg import solve_toeplitz
from lafal.hembusan import _low, _rms, MS
from lafal.kitten import Voice, pilihan
from lafal.piper_id import PiperIndonesia
from lafal.wav import resample
W = "Pergi.|Kerja.|Terbang.|Harga.|Warna.|Kertas.|Sarjana.|Berdiri.|Murni.|Karpet.".split("|")
def f3(seg, sr):
    x = np.append(seg[0], seg[1:] - .95 * seg[:-1]) * np.hamming(len(seg)); r = np.correlate(x, x, "full")[len(x) - 1:][:13]
    a = np.concatenate([[1], -solve_toeplitz(r[:-1] + np.r_[r[0] * 1e-4, np.zeros(11)], r[1:])]); z = np.roots(a); z = z[z.imag > 0]; f = np.angle(z) * sr / 2 / np.pi; b = -np.log(np.abs(z)) * sr / np.pi
    f = np.sort(f[(b < 500) & (f > 250)]); return f[2] if len(f) > 2 else np.nan
def measure(x):
    low = _rms(_low(x), 12); pk = low.max(); a = next(t for t in range(len(low)) if low[t] > .3 * pk); e = next((t for t in range(a + 40, len(low)) if low[t] < .12 * pk), len(low) - 1)
    y = resample(x.astype(np.float32), 24000, 11000); F = [f3(y[int(t * 11):int((t + 30) * 11)], 11000) for t in range(a, max(a + 31, e - 25), 5)]; F = np.array([v for v in F if np.isfinite(v)])
    env = _rms(x, 4)[a:e]; k = sum(1 for i in range(6, len(env) - 6) if env[i] == env[i - 6:i + 7].min() and env[i] < .6 * min(env[max(0, i - 15):i].max(), env[i:i + 15].max()))
    return np.percentile(F, 15) if len(F) else np.nan, k
def report(name, say):
    r = np.array([measure(say(t)) for t in W]); print(f"{name:26} F3 rendah {np.nanmedian(r[:,0]):5.0f} Hz | lekukan getar {r[:,1].mean():.1f}", flush=True)
if __name__ == "__main__":
    n = PiperIndonesia(); report("Piper Indonesia", lambda t: resample(n.say(t), n.rate, 24000)); v = Voice()
    for kode in (sys.argv[1] if len(sys.argv) > 1 else "eleanor,grace,diana,serena,otis").split(","): who, a = pilihan(kode); report(kode, lambda t: v.say(t, who, **a))
