"""Lampiran: semua kalimat uji dan transkripsinya, serta data/hasil/hasil-lengkap.csv."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.stdout.reconfigure(encoding="utf-8")
import csv, html, json
from lafal.jalur import HASIL, baris
from lafal.kitten import parse
from lafal.ukur import cer
M = Path(__file__).resolve().parent
SETS = [("A", "uji-a", "otomatis", "Kitten Eleanor, versi awal"), ("B", "uji-b", "eleanor+potong", "Kitten Eleanor, desis versi pertama"), ("C", "uji-c", "eleanor+halus", "Kitten Eleanor, desis versi kedua"), ("D", "uji-d", "eleanor+halus+akhir", "Kitten Eleanor, dengan perbaikan akhir kata"), ("E", "uji-e", "eleanor+halus+jc+aman4_10_22+akhir2", "Kitten Eleanor, dengan perbaikan j dan c"), ("F", "uji-f", "grace+halus+akhir2+es100-0", "Kitten Grace, gaya Spanyol untuk r")]
out = ['<p class=jenis>Lampiran data</p><h1>Kalimat uji dan hasil transkripsinya</h1><p class=info>23 Desember 2026. Dibuat otomatis dari data pengukuran.</p><p>Setiap tabel memuat kalimat uji, tulisan Whisper dari satu suara contoh, dan persentase huruf yang salah. Hasil semua suara ada di <code>data/hasil/hasil-lengkap.csv</code>. Dalam kalimat, <code>{kata}</code> menandai kata Inggris, <code>(nama)</code> nama asing, dan <code>&lt;kata&gt;</code> serapan yang boleh dibaca dengan dua cara. Tanda itu tidak diberikan kepada program yang diuji.</p><p>Sebelum dibandingkan, huruf besar, spasi, dan tanda baca diabaikan, dan angka diubah menjadi kata. Karena itu "10 malam" dapat dinilai sama dengan "sepuluh malam".</p>']; rows = []
for name, src, show, label in SETS:
    L = baris(f"{src}.txt"); J = json.loads((HASIL / f"transkripsi/{src}.json").read_text(encoding="utf-8"))
    for k, h in sorted(J.items()):
        v, n = k.split("/"); i, t = n.split("-")
        rows.append([f"Uji {name}", int(i), L[int(i) - 1], v, int(t), h.replace("\n", " "), round(100 * cer(parse(L[int(i) - 1])[0], h), 1)])
    out.append(f"<h2>Uji {name}: {len(L)} kalimat</h2><p>Suara contoh: {label}. Kode versi: <code>{show}</code>.</p><table><thead><tr><th>No.</th><th style='width:44%'>Kalimat</th><th>Tulisan Whisper</th><th class=n>Salah</th></tr></thead><tbody>")
    for i, l in enumerate(L, 1): h = J[f"{show}/{i:03}-1"].replace("\n", " "); out.append(f"<tr><td>{i}</td><td>{html.escape(l)}</td><td>{html.escape(h)}</td><td class=n>{100 * cer(parse(l)[0], h):.0f}%</td></tr>")
    out.append("</tbody></table>")
P1, P2 = [[l.split() for l in baris(f)] for f in ("pasangan-awal.txt", "pasangan-akhir.txt")]
out.append("<h2>Pasangan kata mirip</h2><p><b>Awal kata (24):</b> " + ", ".join("/".join(p) for p in P1) + ".</p><p><b>Akhir kata (16):</b> " + ", ".join("/".join(p) for p in P2) + ".</p><p>Tiap kata diucapkan dalam \"Ini kata X, X.\" Sebagian bentuk bukan kata baku dan hanya dipakai sebagai pasangan bunyi.</p>")
(M / "sumber/lampiran.isi.html").write_text("\n".join(out).replace("<table>", "<table class=panjang>"), encoding="utf-8")
with open(HASIL / "hasil-lengkap.csv", "w", encoding="utf-8-sig", newline="") as f: w = csv.writer(f); w.writerow(["kumpulan", "nomor", "kalimat", "versi", "ulangan", "tulisan_whisper", "cer_persen"]); w.writerows(rows)
print(len(rows), "baris CSV")
