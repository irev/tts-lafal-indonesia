"""Kokoro-82M dengan suara Inggris. Perlu PyTorch: pip install "tts-lafal-indonesia[kokoro]"."""
import importlib.util, json, sys, types
import numpy as np
from .hembusan import close_finals, cut, soften, soften_affricates, stops
from .jalur import MODEL

class Kokoro:
    rate = 24000
    def __init__(self, model=None):
        import torch
        if "kokoro" not in sys.modules:                              # hanya modelnya; pengolah teks bawaannya tidak dimuat
            spec = importlib.util.find_spec("kokoro")
            if spec is None: raise RuntimeError('paket kokoro belum ada; pasang "tts-lafal-indonesia[kokoro]"')
            pkg = types.ModuleType("kokoro"); pkg.__path__ = list(spec.submodule_search_locations); sys.modules["kokoro"] = pkg
        from loguru import logger; logger.disable("kokoro")          # tanpa ini tiap kalimat mencetak log debug
        from kokoro.model import KModel
        self.torch, self.dir, self.packs = torch, (model or MODEL) / "kokoro", {}
        self.net = KModel(repo_id="hexgrad/Kokoro-82M", config=str(self.dir / "config.json"), model=str(self.dir / "kokoro-v1_0.pth")).eval()
    def pack(self, who):
        """Nama suara; "a~b" berarti rata-rata dua suara."""
        if who not in self.packs: n = who.split("~"); self.packs[who] = sum(self.torch.load(self.dir / f"{x}.pt", weights_only=True) for x in n) / len(n)
        return self.packs[who]
    def say(self, ipa, native, is_id, who, keep=None, soft=None, speed=1.0, final=False, jc=None, safe=(0.0, 0.0), mix=None):
        if mix: raise ValueError("campuran gaya bahasa hanya untuk Kitten")
        lost = {c for c in ipa if c not in self.net.vocab}
        if lost: raise ValueError(f"simbol tidak dikenal: {lost}")
        o = self.net(ipa, self.pack(who)[len(ipa) - 1], speed=speed, return_output=True); wav, dur = o.audio.numpy(), np.append(o.pred_dur.numpy(), 0)
        if final: wav, _ = close_finals(wav, dur, ipa, native, 75 if final == 2 else None)
        f = stops(wav, dur, ipa, native)
        if jc is not None: wav, mv = soften_affricates(wav, dur, ipa, is_id, above=jc); f = [(c, int(mv(b)), int(mv(e))) for c, b, e in f]
        if keep is not None: wav = cut(wav, f, keep, keep + 14)
        if soft is not None: wav = soften(wav, f, above=soft, k_above=safe[0], start_above=safe[1], start_keep=int(safe[2]) if len(safe) > 2 and safe[2] else None)
        return wav / (np.abs(wav).max() or 1) * 0.9
