"""Unduh model dari sumber resminya dan cocokkan SHA-256. Bagian: kitten dan g2p-id (wajib), kokoro, piper-id (pembanding)."""
import hashlib, urllib.request
from .jalur import MODEL
# (bagian, berkas, alamat, sha256)
BERKAS = [
    ("kitten", "kitten_tts_2_mini.onnx", "https://huggingface.co/KittenML/kitten-tts-2-mini/resolve/8e89ae2a718ee4bb893c67d67657e520e6112faf/kitten_tts_2_mini.onnx", "fa821c1cdd8f7fbfdbd5d1cae0a767673871d62696b85af7db059a9bd26b42d2"),
    ("kitten", "vocab.json", "https://huggingface.co/KittenML/kitten-tts-2-mini/resolve/8e89ae2a718ee4bb893c67d67657e520e6112faf/vocab.json", "b007200ac2a7973ac25c509f8346815076b9d9f33758cb0bfe4de99e2f58f851"),
    ("kitten", "voices_en.npz", "https://huggingface.co/KittenML/kitten-tts-2-mini/resolve/8e89ae2a718ee4bb893c67d67657e520e6112faf/voices_en.npz", "5c18573d075f53f6f218c2056dfc84ad10e976e81e23d55e5a7a6adc6e9135a4"),
    ("kitten", "voices_es.npz", "https://huggingface.co/KittenML/kitten-tts-2-mini/resolve/8e89ae2a718ee4bb893c67d67657e520e6112faf/voices_es.npz", "3de943ddab5eeced04a42c732d39152802df01fd94f194181a7bc5bd60d52c3b"),
    ("kitten", "voices_it.npz", "https://huggingface.co/KittenML/kitten-tts-2-mini/resolve/8e89ae2a718ee4bb893c67d67657e520e6112faf/voices_it.npz", "1c9d98962dd50e240450d5316a1ad80f32d67f9b2919c9419422359d1c4333d6"),
    ("kitten", "voices_ru.npz", "https://huggingface.co/KittenML/kitten-tts-2-mini/resolve/8e89ae2a718ee4bb893c67d67657e520e6112faf/voices_ru.npz", "f998f1fce7b19a0714c47b99aaaa06c8ab94be13e1dfb3acf8a6a6c2b97a05f2"),
    ("g2p-id", "dict.json", "https://raw.githubusercontent.com/Wikidepia/g2p-id/3b499411503e149ff31895f60a78c28db5db1e1b/g2p_id/data/dict.json", "5ebe68a6ae98016c9f123544a1b0eedf1b357e815fa122a2c91e26ce635a9adf"),
    ("g2p-id", "bert_pron.onnx", "https://raw.githubusercontent.com/Wikidepia/g2p-id/3b499411503e149ff31895f60a78c28db5db1e1b/g2p_id/model/bert_pron.onnx", "9bc9b45f1cdeff4dc473f722627e94db4e3ff0ba7a2b066e542a0fa46f49d330"),
    ("kokoro", "config.json", "https://huggingface.co/hexgrad/Kokoro-82M/resolve/f3ff3571791e39611d31c381e3a41a3af07b4987/config.json", "5abb01e2403b072bf03d04fde160443e209d7a0dad49a423be15196b9b43c17f"),
    ("kokoro", "kokoro-v1_0.pth", "https://huggingface.co/hexgrad/Kokoro-82M/resolve/f3ff3571791e39611d31c381e3a41a3af07b4987/kokoro-v1_0.pth", "496dba118d1a58f5f3db2efc88dbdc216e0483fc89fe6e47ee1f2c53f18ad1e4"),
    ("kokoro", "bm_george.pt", "https://huggingface.co/hexgrad/Kokoro-82M/resolve/f3ff3571791e39611d31c381e3a41a3af07b4987/voices/bm_george.pt", "f1bc812213dc59774769e5c80004b13eeb79bd78130b11b2d7f934542dab811b"),
    ("kokoro", "bm_daniel.pt", "https://huggingface.co/hexgrad/Kokoro-82M/resolve/f3ff3571791e39611d31c381e3a41a3af07b4987/voices/bm_daniel.pt", "fc3fce4e9c12ed4dbc8fa9680cfe51ee190a96444ce7c3ad647549a30823fc5d"),
    ("kokoro", "af_jessica.pt", "https://huggingface.co/hexgrad/Kokoro-82M/resolve/f3ff3571791e39611d31c381e3a41a3af07b4987/voices/af_jessica.pt", "cdfdccb8cc975aa34ee6b89642963b0064237675de0e41a30ae64cc958dd4e87"),
    ("kokoro", "am_adam.pt", "https://huggingface.co/hexgrad/Kokoro-82M/resolve/f3ff3571791e39611d31c381e3a41a3af07b4987/voices/am_adam.pt", "ced7e284aba12472891be1da3ab34db84cc05cc02b5889535796dbf2d8b0cb34"),
    ("piper-id", "id_ID-news_tts-medium.onnx", "https://huggingface.co/rhasspy/piper-voices/resolve/main/id/id_ID/news_tts/medium/id_ID-news_tts-medium.onnx", "8c57c071ceef15308b56d7a6860b096d4c85d18195ad62fb118bfa7e7e48163f"),
    ("piper-id", "id_ID-news_tts-medium.onnx.json", "https://huggingface.co/rhasspy/piper-voices/resolve/main/id/id_ID/news_tts/medium/id_ID-news_tts-medium.onnx.json", "aaf5db003f2cfcd478340b52abe7cdea2f68dbdfe503c677f03470fa4f90b8fd"),
]
WAJIB = ("kitten", "g2p-id")

def _hash(p):
    with open(p, "rb") as f: return hashlib.file_digest(f, "sha256").hexdigest()

def kurang(bagian=WAJIB, model=None):
    """Berkas yang belum ada."""
    return [f"{b}/{f}" for b, f, *_ in BERKAS if b in bagian and not ((model or MODEL) / b / f).exists()]

def unduh(bagian=WAJIB, model=None, lapor=lambda s: print(s, flush=True)):
    for b, f, url, sha in BERKAS:
        if b not in bagian: continue
        p = (model or MODEL) / b / f
        if p.exists() and _hash(p) == sha: lapor(f"sudah ada  {b}/{f}"); continue
        p.parent.mkdir(parents=True, exist_ok=True); tmp = p.with_name(p.name + ".part"); lapor(f"mengunduh  {b}/{f}")
        with urllib.request.urlopen(url, timeout=60) as r, open(tmp, "wb") as o:
            while c := r.read(1 << 20): o.write(c)
        if _hash(tmp) != sha: tmp.unlink(); raise RuntimeError(f"isi {b}/{f} tidak cocok dengan SHA-256 yang dicatat")
        tmp.replace(p)
