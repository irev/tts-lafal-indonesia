"""Audio Kitten atau pembanding. pakai: buat_audio.py <berkas uji> <versi,versi> ; contoh versi: eleanor+halus+akhir2, piper-id"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.stdout.reconfigure(encoding="utf-8")
from lafal.jalur import KELUARAN, baris
from lafal.kitten import Voice, parse, pilihan
from lafal.wav import write_wav
src, versi = sys.argv[1], sys.argv[2].split(","); T = [parse(l)[0] for l in baris(src)]; voice = None
for v in versi:
    out = KELUARAN / Path(src).stem / v
    if v == "piper-id":
        from lafal.piper_id import PiperIndonesia
        e = PiperIndonesia()
        for n, t in enumerate(T, 1):
            for ulang in (1, 2, 3): write_wav(out / f"{n:03}-{ulang}.wav", e.say(t), e.rate)
    else:
        voice = voice or Voice(); who, a = pilihan(v)
        for n, t in enumerate(T, 1): write_wav(out / f"{n:03}-1.wav", voice.say(t, who, **a), 24000)
    print(v, "selesai", flush=True)
