"""Letak data, model, dan keluaran. Folder model dapat diganti dengan variabel lingkungan LAFAL_MODEL."""
import os
from pathlib import Path
KAMUS = Path(__file__).resolve().parent / "data/kamus"
MODEL = Path(os.environ.get("LAFAL_MODEL") or Path.home() / ".lafal/model")
# Hanya ada di repo penelitian, tidak ikut paket yang dipasang.
AKAR = Path(__file__).resolve().parent.parent
UJI, HASIL, KELUARAN = AKAR / "data/uji", AKAR / "data/hasil", AKAR / "keluaran"

def baris(berkas):
    """Kalimat dari berkas uji, tanpa komentar. Nama tanpa folder dicari di data/uji."""
    p = Path(berkas); p = p if p.exists() else UJI / p.name
    return [l for l in p.read_text(encoding="utf-8").splitlines() if l and l[0] != "#"]
