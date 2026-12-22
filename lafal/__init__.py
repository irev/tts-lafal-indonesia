"""Mendekatkan pelafalan model TTS non-Indonesia ke bahasa Indonesia tanpa melatih ulang."""
__version__ = "0.1.0"
__all__ = ["Lafal"]

def __getattr__(nama):                                              # model dan ONNX Runtime hanya dimuat bila dipakai
    if nama == "Lafal":
        from .suara import Lafal
        return Lafal
    raise AttributeError(nama)
