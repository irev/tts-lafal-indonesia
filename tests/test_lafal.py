"""Tes cepat. Tes suara dilewati bila model belum diunduh."""
import hashlib, json
import numpy as np, pytest
from lafal.deteksi import Detector
from lafal.jalur import AKAR, HASIL, UJI, baris
from lafal.pilihan import pilihan
from lafal.ukur import cer, muat
from lafal.unduh import kurang

@pytest.fixture(scope="module")
def det(): return Detector()

@pytest.mark.parametrize("teks,inggris", [("Nanti kita meeting di coffee shop.", ["meeting", "coffee", "shop"]), ("Saya sudah download filenya.", ["download", "file"]), ("Saya mau minum air dingin.", []), ("Tolong nyalakan air conditioner.", ["air", "conditioner"])])
def test_deteksi(det, teks, inggris): assert [teks[a:b] for a, b, l, _ in det.label(teks) if l == "en"] == inggris

def test_cer():
    assert cer("sepuluh malam", "10 malam") == 0
    assert cer("tari", "dari") == 0.25

def test_pilihan():
    assert pilihan("diana+halus+akhir2+laju90") == ("diana", {"final": 2, "soft": 0.0, "speed": 0.9})
    with pytest.raises(SystemExit): pilihan("diana+salah")

def test_kalimat_uji_tidak_berubah():
    for l in (UJI / "SHA256SUMS").read_text().splitlines(): h, f = l.split(" *"); assert hashlib.sha256((UJI / f).read_bytes()).hexdigest() == h

@pytest.mark.parametrize("nama,versi,persen", [("uji-d", "eleanor+halus+akhir", 2.3), ("uji-e", "piper-id", 2.4), ("uji-c", "grace+halus", 1.3), ("uji-f", "grace+halus+akhir2+es100-0", 0.5)])
def test_angka_makalah(nama, versi, persen):
    M = muat(f"{nama}.txt", json.loads((HASIL / f"transkripsi/{nama}.json").read_text(encoding="utf-8")))[3]; assert round(100 * M[versi].mean(), 1) == persen

@pytest.fixture(scope="module")
def lafal():
    if kurang(): pytest.skip("model belum diunduh")
    from lafal import Lafal
    return Lafal()

@pytest.mark.parametrize("suara", ["eleanor", "grace", "diana", "serena", "otis"])
def test_ucapkan(lafal, suara):
    x, sr = lafal.ucapkan("Kakek pergi ke pasar. Nanti kita meeting jam 7.", suara)
    assert sr == 24000 and x.dtype == np.float32 and 2 < x.size / sr < 9 and 0.5 < np.abs(x).max() <= 1

@pytest.mark.parametrize("teks", ["", "   ", "...", "😀", "Harga €5 di café 日本, oke?", "C'est la vie, señor!"])
def test_masukan_aneh(lafal, teks): x, _ = lafal.ucapkan(teks); assert np.isfinite(x).all()

def test_suara_salah(lafal):
    with pytest.raises(ValueError): lafal.ucapkan("Halo.", "tidakada")
