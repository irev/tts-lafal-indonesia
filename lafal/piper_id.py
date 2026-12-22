"""Pembanding: suara Piper Indonesia (id_ID-news_tts-medium). Kata Inggris dipetakan ke bunyi Indonesia."""
import numpy as np
from piper_tts import PiperVoice
from piper_tts.phonemize_espeak import EspeakPhonemizer
from .deteksi import Detector
from .jalur import MODEL
EN_TO_ID = {
    "ː": "", "æ": "ɛ", "ʌ": "a", "ɑ": "a", "ɐ": "a", "ɹ": "r", "ɾ": "t", "ɚ": "ər", "ɜ": "ə",
    "ð": "d", "θ": "t", "v": "f", "ᵻ": "ɪ",
}

class PiperIndonesia:
    def __init__(self, det=None):
        f = MODEL / "piper-id/id_ID-news_tts-medium.onnx"; self.voice = PiperVoice.load(str(f), config_path=f"{f}.json")
        self.espeak, self.det, self.rate = EspeakPhonemizer(), det or Detector(), self.voice.config.sample_rate; self.known = set(self.voice.config.phoneme_id_map)
    def _espeak(self, voice, text): return " ".join("".join(s) for s in self.espeak.phonemize(voice, text)).strip()
    def ipa(self, t):
        lang = ["id"] * len(t)
        for a, b, l, _ in self.det.label(t): lang[a:b] = [l] * (b - a)
        out, i = "", 0
        while i < len(t):
            j = i
            if t[i].isalpha():
                while j < len(t) and t[j].isalpha() and lang[j] == lang[i]: j += 1
                w = self._espeak("en-us" if lang[i] == "en" else "id", t[i:j]); out += "".join(EN_TO_ID.get(c, c) for c in w) if lang[i] == "en" else w
            else: j += 1; out += t[i] if t[i] in " .,?!" else " "
            i = j
        lost = {c for c in out if c not in self.known}
        if lost: raise SystemExit(f"simbol tidak dikenal: {lost}")
        return out
    def say(self, t):
        x = np.asarray(self.voice.phoneme_ids_to_audio(self.voice.phonemes_to_ids(list(self.ipa(t)))), np.float32).reshape(-1); return x / np.abs(x).max() * 0.9
