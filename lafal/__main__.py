"""Perintah: lafal unduh [--semua|--kokoro] ; lafal ucapkan "teks" -o hasil.wav [--suara eleanor] [--tempo 1.0] ; lafal suara"""
import argparse, sys
from .unduh import BERKAS, WAJIB, unduh

def main():
    sys.stdout.reconfigure(encoding="utf-8"); p = argparse.ArgumentParser(prog="lafal", description="Suara Inggris yang membaca bahasa Indonesia"); s = p.add_subparsers(dest="perintah", required=True)
    u = s.add_parser("unduh", help="unduh model"); u.add_argument("--kokoro", action="store_true", help="sertakan Kokoro (sekitar 330 MB)"); u.add_argument("--semua", action="store_true", help="sertakan Kokoro dan suara pembanding")
    c = s.add_parser("ucapkan", help="teks menjadi berkas WAV"); c.add_argument("teks"); c.add_argument("-o", "--keluaran", default="hasil.wav"); c.add_argument("--suara", default="eleanor"); c.add_argument("--tempo", type=float, default=1.0)
    s.add_parser("suara", help="daftar suara"); a = p.parse_args()
    if a.perintah == "unduh": return unduh({b for b, *_ in BERKAS} if a.semua else (*WAJIB, "kokoro") if a.kokoro else WAJIB)
    from .suara import SUARA, SUARA_KOKORO, Lafal
    if a.perintah == "suara": return print("Kitten:", ", ".join(SUARA), "\nKokoro (perlu PyTorch):", ", ".join(SUARA_KOKORO))
    from .wav import write_wav
    try: x, laju = Lafal().ucapkan(a.teks, a.suara, a.tempo)
    except (FileNotFoundError, ValueError, RuntimeError) as e: raise SystemExit(str(e))
    if not x.size: raise SystemExit("tidak ada yang dapat diucapkan")
    write_wav(a.keluaran, x, laju); print(f"{a.keluaran}: {x.size / laju:.1f} detik")

if __name__ == "__main__": main()
