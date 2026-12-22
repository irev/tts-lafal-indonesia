"""Gambar 1 makalah: desis pada kata \"telur\" sebelum dan sesudah dipotong."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.stdout.reconfigure(encoding="utf-8")
import struct, zlib, numpy as np
from scipy.signal import spectrogram
from lafal.kitten import Voice
from lafal.hembusan import cut, stops
def png(path, im):
    raw = b"".join(b"\0" + r.tobytes() for r in im); ch = lambda a, b: struct.pack(">I", len(b)) + a + b + struct.pack(">I", zlib.crc32(a + b))
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", im.shape[1], im.shape[0], 8, 0, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw)) + ch(b"IEND", b""))
v = Voice(); ipa, nat = v.phonemes("Telur itu."); k = v.kitten; tok = [0] + [k.vocab[c] for c in ipa] + [10, 0]
wav, dur = k.net.run(None, {"input_ids": np.array([tok], np.int64), "style": k.packs["en"]["eleanor"][len(tok) - 1][None].astype(np.float32), "speed": np.ones(1, np.float32)}); wav, dur = wav.reshape(-1), dur.reshape(-1)
f = stops(wav, dur, ipa, nat); print(ipa, [(c, b, e, e - b) for c, b, e in f]); t0 = f[0][1] - 40
for name, w in (("sebelum", wav), ("sesudah", cut(wav, f))):
    fr, t, s = spectrogram(w, 24000, nperseg=192, noverlap=168, nfft=512); s = 10 * np.log10(s + 1e-12); s = np.clip((s - s.max() + 65) / 65, 0, 1)
    img = (255 * (1 - s[:160][::-1])).astype(np.uint8)[:, t0:t0 + 330]; png(Path(__file__).resolve().parents[1] / f"makalah/sumber/spektro-{name}.png", np.repeat(np.repeat(img, 2, 0), 3, 1))
