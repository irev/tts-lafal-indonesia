# TTS Lafal Indonesia

Membuat suara TTS Inggris membaca bahasa Indonesia, termasuk kalimat campuran, **tanpa melatih ulang modelnya**. Repo ini berisi makalah, data uji, dan paket Python yang siap dipakai di proyek lain.

## Hasil singkat

Persentase huruf yang salah menurut Whisper, pada dua kumpulan uji terkunci berisi 32 kalimat:

| Suara | Uji D | Uji E (bunyi sulit) |
|---|---:|---:|
| *Pembanding: Piper, dilatih bahasa Indonesia* | 2,2% | 2,4% |
| Kitten Eleanor | 2,3% | 2,3% |
| Kitten Grace, setelan paket | 2,1%* | 2,1% |

\* Diukur ulang setelah kalimatnya dibuka, jadi bukan hasil uji yang bersih.

Pada kalimat Indonesia murni di Uji E, suara Indonesia masih lebih jelas. Penilaian telinga baru berasal dari satu orang. Rinciannya ada di [makalah](makalah/pdf/makalah.pdf).

## Memakai di proyek lain

Perlu Python 3.11 atau lebih baru. Semua berjalan di CPU.

```bash
pip install tts_lafal_indonesia-0.1.0-py3-none-any.whl
lafal unduh
lafal ucapkan "Nanti kita meeting jam 7, jangan telat ya." -o hasil.wav
```

`lafal unduh` mengambil model sekitar 110 MB ke `~/.lafal/model` dan mencocokkan SHA-256-nya. Folder lain dapat dipilih dengan variabel lingkungan `LAFAL_MODEL`.

```python
from lafal import Lafal

lafal = Lafal()                       # muat sekali, pakai berulang
audio, laju = lafal.ucapkan("Filenya sudah aku download.", suara="grace", tempo=1.0)

for potongan in lafal.potongan(teks_panjang):   # per kalimat, supaya cepat mulai berbunyi
    putar(potongan, lafal.laju)
```

`audio` berupa numpy `float32` mono 24 kHz, bernilai −1 sampai 1. Angka, jam, dan singkatan diubah menjadi kata lebih dulu. Bagian itu belum diuji dengan suara ini.

| Suara | Model | Tambahan |
|---|---|---|
| `eleanor`, `grace`, `serena`, `diana`, `otis` | Kitten TTS 2 Mini | – |
| `george`, `daniel`, `jessica`, `adam` | Kokoro-82M | `pip install "tts_lafal_indonesia-0.1.0-py3-none-any.whl[kokoro]"`, lalu `lafal unduh --kokoro` |

**Perhatikan lisensinya.** Kamus fonem Indonesia yang diunduh bersifat nonkomersial, dan espeak-ng berlisensi GPL-3.0. Baca [ATRIBUSI.md](ATRIBUSI.md) sebelum menjual atau menyebarkan hasilnya.

## Isi repo

| Folder | Isi |
|---|---|
| `lafal/` | Paket Python: deteksi bahasa, fonem, sintesis, dan penyesuaian bunyi |
| `makalah/pdf/` | Makalah, ringkasan, dokumen teknis, lampiran, protokol uji pendengar, lisensi |
| `makalah/sumber/` | Naskah HTML dan gambar |
| `data/uji/` | Kalimat penyetelan dan uji, beserta SHA-256-nya |
| `data/hasil/` | Transkripsi Whisper, penilaian pendengar tanpa identitas, dan semua hasil dalam CSV |
| `skrip/` | Program percobaan dan pengukuran |
| `kuesioner/` | Halaman penilaian suara lokal |
| `tests/` | Tes otomatis |

## Menghitung ulang

```bash
pip install -e ".[penelitian]"
pytest
python makalah/angka.py && python makalah/lampiran.py && python makalah/buat.py
pwsh makalah/cetak.ps1
```

Semua tabel CER dihitung ulang dari transkripsi yang tersimpan, kecuali Tabel 2 yang angkanya ditulis langsung. Untuk membuat audio dan transkripsi baru, isi `WHISPER_SERVER` dengan letak `whisper-server` dari whisper.cpp dan taruh model Whisper di `~/.lafal/model/whisper`. Perintahnya ada di [dokumen teknis](makalah/pdf/teknis.pdf). Keluaran model mengandung unsur acak, jadi angka baru dapat sedikit berbeda.

**Yang tidak dapat diulang dari repo ini:** ukuran bunyi "Suara Indonesia: VITS" pada Tabel 4 sampai 6. Modelnya nonkomersial dan tidak disertakan.

## Lisensi

| Bagian | Lisensi |
|---|---|
| Kode (`lafal/`, `skrip/`, `kuesioner/`, `tests/`, dan program di `makalah/`) | [MIT](LICENSE) |
| Makalah dan dokumen (`makalah/pdf/`, `makalah/sumber/`), serta kalimat uji dan hasil (`data/`) | [CC BY 4.0](LICENSE-CC-BY-4.0) |
| Kamus di `lafal/data/kamus/`, bagian kode yang diadaptasi, dan model yang diunduh | [Lisensi masing-masing](ATRIBUSI.md) |

Lisensi ini juga berlaku untuk rilis v0.1.0, yang terbit sebelum berkas lisensinya ditambahkan.

**Lisensi MIT hanya mencakup kode repo ini.** Kamus fonem Indonesia yang wajib diunduh berlisensi CC BY-NC-SA 4.0 (nonkomersial), dan espeak-ng berlisensi GPL-3.0. Untuk pemakaian komersial, ganti dulu kamus fonemnya dan penuhi atau hindari kewajiban GPL.
