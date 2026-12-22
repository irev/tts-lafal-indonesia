"""Kitten TTS 2 Mini dengan suara Inggris: kalimat -> bahasa per kata -> fonem -> suara -> penyesuaian bunyi."""
import json, re
import numpy as np, onnxruntime
from piper_tts.phonemize_espeak import EspeakPhonemizer
from .bunyi import english_us, indonesian
from .deteksi import NAMES, Detector
from .g2p import G2P
from .hembusan import close_finals, cut, soften, soften_affricates, stops
from .jalur import MODEL
from .pilihan import pilihan
V = "aeiouəɛɔɪʊ"
TAG = re.compile(r"\{([^}]+)\}|<([^>]+)>|\(([^)]+)\)|([^{<(]+)")
# Penanda sementara: t, p, k, j, c milik kata Indonesia.
MARK = str.maketrans("tpkʤʧ", "\x02\x03\x04\x05\x06"); BACK = str.maketrans("\x02\x03\x04\x05\x06", "tpkʤʧ")

def parse(line):
    text, want = "", []
    for en, any_, name, rest in TAG.findall(line):
        s = en or any_ or name or rest; text += s; want += ["en" if en or name else "id"] * len(s)
    return text, want

class Kitten:
    rate = 24000
    def __init__(self, model=None):
        d = (model or MODEL) / "kitten"
        self.vocab = json.loads((d / "vocab.json").read_text(encoding="utf-8"))
        so = onnxruntime.SessionOptions(); so.intra_op_num_threads = 4
        self.net = onnxruntime.InferenceSession(str(d / "kitten_tts_2_mini.onnx"), so, providers=["CPUExecutionProvider"])
        self.packs = {l: np.load(d / f"voices_{l}.npz") for l in ("en", "es", "it", "ru")}
    def say(self, ipa, langs, voice="eleanor"):
        lost = {c for c in ipa if c not in self.vocab}
        if lost: raise SystemExit(f"simbol tidak dikenal Kitten: {lost} di {ipa}")
        tok = [0] + [self.vocab[c] for c in ipa] + [10, 0]
        style = np.mean([self.packs[l][voice][min(len(tok) - 1, 509)] for l in langs], axis=0)[None].astype(np.float32)
        wav, dur = self.net.run(None, {"input_ids": np.array([tok], np.int64), "style": style, "speed": np.ones(1, np.float32)})
        trail = max(0, int(dur.reshape(-1)[-1]) - 1) * round(wav.size / dur.sum())
        return wav.reshape(-1)[: wav.size - trail or None]

class Speaker:
    def __init__(self, model=None):
        g = (model or MODEL) / "g2p-id"
        self.g2p, self.espeak, self.kitten = G2P(g / "bert_pron.onnx", g / "dict.json"), EspeakPhonemizer(), Kitten(model)
    bunyi = staticmethod(indonesian)
    def word(self, w):
        say = NAMES.get(w.lower(), w); say = w if say == "en" else say
        return self.bunyi(say.strip("/") if say[0] == "/" else re.sub(rf"ˈ([^{V}]+)", r"\1ˈ", self.g2p(say))).replace("ʔ", "k")
    def ipa(self, text, lang):
        """lang: bahasa tiap huruf. Kata Inggris berurutan diubah sebagai satu frasa."""
        out, runs = "", []
        for i, c in enumerate(text):
            kind = "p" if not c.isalpha() and c not in "'’" else lang[i]
            if c == " " and runs and runs[-1][0] == "en" and i + 1 < len(text) and text[i + 1].isalpha() and lang[i + 1] == "en": kind = "en"
            if runs and runs[-1][0] == kind: runs[-1][1] += c
            else: runs.append([kind, c])
        for kind, s in runs:
            if kind == "en": out += english_us(" ".join("".join(x) for x in self.espeak.phonemize("en-us", s)).strip())
            elif kind == "id": out += " ".join(self.word(w) for w in s.split())
            else: out += re.sub(r"[^ .,?!]", " ", s)
        return out

class Voice(Speaker):
    def __init__(self, model=None, ketat=True):
        """ketat: berhenti bila ada simbol yang tidak dikenal model. Bila False, simbol itu dilewati."""
        super().__init__(model); self.det, self.ketat = Detector(), ketat
    bunyi = staticmethod(lambda s: indonesian(s).replace("ʔ", "k").translate(MARK))
    def phonemes(self, text):
        """(IPA, apakah tiap t/p/k milik kata Indonesia)"""
        lang = ["id"] * len(text)
        for a, b, l, _ in self.det.label(text): lang[a:b] = [l] * (b - a)
        s = self.ipa(text, lang)
        if not self.ketat: s = "".join(c for c in s if c.translate(BACK) in self.kitten.vocab)
        self.is_id = [c in "\x05\x06" for c in s]
        return s.translate(BACK), [c in "\x02\x03\x04" for c in s]
    def style(self, who, n, mix):
        """mix: {bahasa: (porsi warna, porsi irama)} dari gaya bahasa lain milik suara yang sama."""
        i = min(n - 1, 509); P = self.kitten.packs; e = P["en"][who][i]; o = e.copy()
        for l, (a, b) in (mix or {}).items(): o[:128] += a * (P[l][who][i][:128] - e[:128]); o[128:] += b * (P[l][who][i][128:] - e[128:])
        return o[None].astype(np.float32)
    def say(self, text, who="eleanor", keep=None, soft=None, speed=1.0, final=False, jc=None, safe=(0.0, 0.0), mix=None):
        """keep: potong saja (versi lama). soft: pendekkan dan pelankan; nilainya dB di atas target Indonesia."""
        ipa, native = self.phonemes(text); k = self.kitten; tok = [0] + [k.vocab[c] for c in ipa] + [10, 0]
        wav, dur = k.net.run(None, {"input_ids": np.array([tok], np.int64), "style": self.style(who, len(tok), mix), "speed": np.array([speed], np.float32)})
        wav, dur = wav.reshape(-1), dur.reshape(-1); trail = max(0, int(dur[-1]) - 1) * round(len(wav) / dur.sum())
        if final: wav, self.finals = close_finals(wav, dur, ipa, native, 75 if final == 2 else None)
        if jc is not None:
            f0 = stops(wav, dur, ipa, native); wav, moved = soften_affricates(wav, dur, ipa, self.is_id, above=jc); found = [(c, int(moved(b)), int(moved(e))) for c, b, e in f0]
        if keep is not None:
            n = len(wav); wav2 = cut(wav, stops(wav, dur, ipa, native), keep, keep + 14); wav = wav2
        if soft is not None: wav = soften(wav, found if jc is not None else stops(wav, dur, ipa, native), above=soft, k_above=safe[0], start_above=safe[1], start_keep=int(safe[2]) if len(safe) > 2 else None)
        wav = wav[:len(wav) - trail or None]; return wav / (np.abs(wav).max() or 1) * 0.9
