"""Ukur dan potong hembusan t/p/k di depan vokal pada kata Indonesia. Bobot model tidak disentuh.

Letupan dicari pada lonjakan energi tinggi; awal getar pita suara pada energi < 700 Hz yang sudah setara vokal.
Memotong bagian di antaranya adalah cara baku membuat kontinum VOT dalam fonetik."""
import numpy as np
SR = 24000; MS = SR // 1000
VOW = "aeiouəɛɔɪʊ"

def _low(x):
    f = np.fft.rfft(x); f[np.fft.rfftfreq(len(x), 1 / SR) > 700] = 0; return np.fft.irfft(f, len(x))

def _rms(x, win): 
    c = np.concatenate([[0.0], np.cumsum(x.astype(np.float64) ** 2)]); n = len(x) // MS
    a = np.arange(n) * MS; b = np.minimum(a + win * MS, len(x)); return np.sqrt(np.maximum(c[b] - c[a], 0) / np.maximum(b - a, 1))

def stops(wav, dur, ipa, native):
    """[(huruf, letupan_ms, getar_ms)]. native[i]: huruf i milik kata Indonesia."""
    at = np.concatenate([[0], np.cumsum(dur)]) * (len(wav) / dur.sum()) / MS
    low, high = _rms(_low(wav), 6), _rms(np.diff(wav, prepend=wav[:1]), 2); loud = np.percentile(low, 90); hloud = np.percentile(high, 90); out = []
    for i, c in enumerate(ipa):
        if c not in "tpk" or not native[i]: continue
        j = i + 1 + (ipa[i + 1:i + 2] == "ˈ")
        if ipa[j:j + 1] == "" or ipa[j] not in VOW or i and ipa[i - 1] == "s": continue
        a, b = max(0, int(at[i + 1]) - 90), min(len(low) - 1, int(at[j + 2]) + 30)
        peak = low[a:b].max()                                   # vokal sesudahnya
        # letupan: energi tinggi melonjak dari hampir senyap di frekuensi rendah
        best = None
        for t in range(a + 8, min(b, int(at[i + 1]) + 50)):
            before = high[t - 8:t - 2].mean(); rise = high[t] / (before + 0.01 * hloud)
            if high[t] > 0.05 * hloud and rise > 3 and low[t - 6] < 0.35 * loud and (best is None or rise > best[1] * 1.5): best = (t, rise)
        if best is None: continue
        on = next((t for t in range(best[0], b) if low[t] > 0.3 * peak and low[t:t + 12].mean() > 0.3 * peak), None)
        if on is not None: out.append((c, best[0], on + 3))
    return out

def cut(wav, found, keep=14, only_above=28):
    """Sisakan keep ms setelah letupan; panjang yang dibuang dipindah ke jeda sebelum letupan bila di sana senyap."""
    out, last = [], 0; f = 4 * MS; up = np.sin(np.linspace(0, np.pi / 2, f)) ; loud = np.sqrt(np.mean(wav ** 2))
    for c, b, v in sorted(found, key=lambda x: x[1]):
        if v - b <= only_above: continue
        s, e = (b + keep) * MS, (v - 5) * MS; bb = (b - 3) * MS
        if e - s < 2 * f or bb <= last or s + f > len(wav): continue
        quiet = wav[max(0, bb - 10 * MS):bb]; gap = min(e - s, 25 * MS) if len(quiet) and np.sqrt(np.mean(quiet ** 2)) < 0.06 * loud else 0
        out += [wav[last:bb], np.zeros(gap, wav.dtype), wav[bb:s - f], wav[s - f:s] * up[::-1] + wav[e - f:e] * up]; last = e
    return np.concatenate(out + [wav[last:]]).astype(np.float32)

# Desis t/p/k suara Indonesia (median VITS dan Piper Indonesia, skrip/ukur_bunyi_awal.py), dB terhadap vokal sesudahnya.
TARGET = {"t": -18.5, "p": -27.0, "k": -21.0}

def soften(wav, found, keep=7, above=0.0, limit=24.0, k_above=0.0, start_above=0.0, start_keep=None):
    """Pendekkan DAN pelankan desis sampai TARGET + above (dB), paling banyak limit dB."""
    out, last = [], 0; f = 4 * MS; up = np.sin(np.linspace(0, np.pi / 2, f)); loud = np.sqrt(np.mean(wav ** 2)); d = np.diff(wav, prepend=wav[:1])
    for c, b, v in sorted(found, key=lambda x: x[1]):
        bb, e = (b - 3) * MS, (v - 4) * MS
        first = np.sqrt(np.mean(wav[max(0, bb - 120 * MS):max(1, bb - 5 * MS)] ** 2)) < 0.05 * loud   # setelah jeda: petunjuk k/t/p ada di desisnya
        s = (b + (start_keep if first and start_keep else keep)) * MS
        if bb <= last or e + 60 * MS > len(wav): continue
        if e - s < 2 * f: s = e                                     # sudah pendek: cukup dipelankan
        vow = np.sqrt(np.mean(d[(v + 17) * MS:(v + 67) * MS] ** 2)) + 1e-9
        kept = np.concatenate([d[bb:s], d[e - f:e]]) if s < e else d[bb:e]
        now = 20 * np.log10(np.sqrt(np.sum(kept ** 2) / (50 * MS)) / vow + 1e-9); g = 10 ** (-min(limit, max(0.0, now - TARGET[c] - above - (k_above if c == "k" else 0) - (start_above if first else 0))) / 20)
        quiet = wav[max(0, bb - 10 * MS):bb]; gap = min(e - s, 25 * MS) if s < e and len(quiet) and np.sqrt(np.mean(quiet ** 2)) < 0.06 * loud else 0
        body = np.concatenate([wav[bb:s - f], wav[s - f:s] * up[::-1] + wav[e - f:e] * up]) if s < e else wav[bb:e].copy()
        r = min(2 * MS, len(body) // 3); env = np.full(len(body), g); env[:r] = np.linspace(1, g, r)
        tail = np.linspace(g, 1, 6 * MS)                            # kembali ke volume penuh di awal vokal
        out += [wav[last:bb], np.zeros(gap, wav.dtype), body * env, wav[e:e + 6 * MS] * tail]; last = e + 6 * MS
    return np.concatenate(out + [wav[last:]]).astype(np.float32)

FINAL = -38.0   # letupan k/t/p akhir pada suara Indonesia, dB terhadap vokal (skrip/ukur_bunyi_akhir.py)

def close_finals(wav, dur, ipa, native, lead=None):
    """Hilangkan letupan k/t/p di akhir kata Indonesia (bila sesudahnya bukan vokal). Panjang audio tetap.
    lead: ms sebelum penanda bunyi berikutnya yang tidak disentuh. Versi pertama (25-45) memotong awal s; 75 menjaganya."""
    at = np.concatenate([[0], np.cumsum(dur)]) * (len(wav) / dur.sum()) / MS; wav = wav.copy(); low, d = _rms(_low(wav), 16), np.diff(wav, prepend=wav[:1]); n = len(low); found = 0
    for i, c in enumerate(ipa):
        if c not in "tpk" or not native[i] or i == 0 or ipa[i - 1] not in VOW: continue
        j = i + 1
        while j < len(ipa) and ipa[j] in " ˈˌ": j += 1
        nxt = ipa[j] if j < len(ipa) else "."; pause = nxt in ".,?!"
        if ipa[i + 1:i + 2] not in ("", " ", ".", ",", "?", "!") or nxt in VOW: continue
        a, m = max(0, int(at[i]) - 50), min(n - 1, int(at[i + 1]) + 60); pk = low[a:m].max()   # vokal sebelum konsonan
        v = max((t for t in range(a, m) if low[t] > 0.3 * pk), default=None)
        # vokal berakhir di jurang pertama setelah puncak
        top = a + int(np.argmax(low[a:m])); v = next((t for t in range(top, m) if low[t] < 0.3 * pk), v)
        if v is None: continue
        s = v + 14; stop = s + 260 if pause else int(at[j + 1]) - (lead or (45 if nxt in "tpkʧ" else 25))
        e = next((t for t in range(s + 10, min(n, stop)) if t + 45 < n and low[t:t + 45].min() > 0.3 * pk), min(n, stop))
        if e - s < 15: continue
        vow = np.sqrt(np.mean(d[max(0, v - 60) * MS:max(1, v - 10) * MS] ** 2)) + 1e-9; hi = _rms(d[s * MS:e * MS], 3).max() / vow
        g = min(1.0, 10 ** (FINAL / 20) / (hi + 1e-9)); L = (e - s) * MS; r = min(4 * MS, L // 3); env = np.full(L, g); env[:r] = np.linspace(1, g, r)
        if not pause: env[-r:] = np.linspace(g, 1, r)
        wav[s * MS:e * MS] *= env.astype(wav.dtype); found += 1
    return wav, found

# j/c: (panjang ms, desis > 2,5 kHz terhadap vokal, dB) dari suara Indonesia (skrip/ukur_bunyi_jc.py).
AFFRICATE = {"ʤ": (37, -8.0), "ʧ": (38, 3.0)}

def _split(x):
    f = np.fft.rfft(x); hz = np.fft.rfftfreq(len(x), 1 / SR); w = np.clip((hz - 2000) / 1000, 0, 1); hi = np.fft.irfft(f * w, len(x)); return x - hi, hi

def soften_affricates(wav, dur, ipa, native, above=0.0, limit=18.0):
    """Pelankan desis j/c kata Indonesia, dan pendekkan c yang terlalu panjang. native: apakah tiap simbol milik kata Indonesia."""
    at = np.concatenate([[0], np.cumsum(dur)]) * (len(wav) / dur.sum()) / MS; lo, hi = _split(wav.astype(np.float64)); H, low = _rms(hi, 4), _rms(_low(wav), 10); n = len(H); cuts = []; hi = hi.copy()
    for i, c in enumerate(ipa):
        if c not in AFFRICATE or not native[i]: continue
        j = i + 1 + (ipa[i + 1:i + 2] == "ˈ")
        if ipa[j:j + 1] == "" or ipa[j] not in VOW: continue
        length, target = AFFRICATE[c]; a, m = max(0, int(at[i + 1]) - 70), min(n - 1, int(at[j + 1]) + 25); t = a + int(np.argmax(H[a:m])); b = t
        while b > a and H[b - 1] > 0.2 * H[t]: b -= 1
        pk = low[t:min(n, t + 160)].max(); v = next((q for q in range(t, min(n - 20, t + 150)) if low[q] > .5 * pk and low[q:q + 15].min() > .5 * pk), None)
        if v is None or v - b < 10 or v + 75 >= n: continue
        now = 20 * np.log10((np.sqrt(np.mean(hi[b * MS:v * MS] ** 2)) + 1e-9) / (np.sqrt(np.mean(hi[(v + 25) * MS:(v + 75) * MS] ** 2)) + 1e-9)); g = 10 ** (-min(limit, max(0.0, now - target - above)) / 20)
        s, e = max(0, b - 3) * MS, (v + 4) * MS; env = np.full(e - s, g); r = 3 * MS; env[:r] = np.linspace(1, g, r); env[-2 * r:] = np.linspace(g, 1, 2 * r); hi[s:e] *= env
        extra = (v - b) - int(length * 1.25)
        if extra > 8: cuts.append(((b + 14) * MS, (b + 14 + extra) * MS))
    out = lo + hi; f = 4 * MS; up = np.sin(np.linspace(0, np.pi / 2, f)); parts, last = [], 0
    for s, e in cuts: parts += [out[last:s], out[s:s + f] * up[::-1] + out[e:e + f] * up]; last = e + f
    # peta waktu supaya tahap berikutnya tetap tahu letak bunyinya
    def moved(ms): return ms - sum(min(max(0, ms * MS - s), e - s) for s, e in cuts) / MS
    return np.concatenate(parts + [out[last:]]).astype(np.float32), moved
