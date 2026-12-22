"""Audio Kokoro dari fonem (jalankan ekspor_fonem.py dulu). pakai: buat_audio_kokoro.py <berkas uji> <bm_george+halus+akhir2+laju108,...>"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.stdout.reconfigure(encoding="utf-8")
import json
from lafal.jalur import KELUARAN
from lafal.kokoro import Kokoro
from lafal.pilihan import pilihan
from lafal.wav import write_wav
stem = Path(sys.argv[1]).stem; items = json.loads((KELUARAN / f"{stem}.fonem.json").read_text(encoding="utf-8")); k = Kokoro()
for v in sys.argv[2].split(","):
    who, a = pilihan(v)
    for n, it in enumerate(items, 1): write_wav(KELUARAN / stem / f"kokoro-{v}/{n:03}-1.wav", k.say(it["ipa"], it["native"], it["jc"], who, **a), 24000)
    print(v, "selesai", flush=True)
