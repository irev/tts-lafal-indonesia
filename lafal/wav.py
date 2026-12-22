"""WAV 16-bit dan perubahan laju sampel."""
import wave
from pathlib import Path
import numpy as np

def read_wav(path):
    with wave.open(str(path), "rb") as w:
        if w.getsampwidth() != 2: raise ValueError("hanya WAV PCM 16-bit")
        sr, ch = w.getframerate(), w.getnchannels(); x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768.0
    return (x.reshape(-1, ch).mean(axis=1) if ch > 1 else x), sr

def resample(audio, src, dst):
    if src == dst or audio.size == 0: return audio.astype(np.float32)
    n = int(round(audio.size * dst / src)); x = np.linspace(0, audio.size - 1, num=n, dtype=np.float64)
    return np.interp(x, np.arange(audio.size), audio).astype(np.float32)

def write_wav(path, audio, sr):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True); peak = float(np.max(np.abs(audio))) if audio.size else 0.0
    if peak > 1.0: audio = audio / peak
    with wave.open(str(path), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(audio, -1.0, 1.0) * 32767).astype("<i2").tobytes())
