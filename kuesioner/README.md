# Kuesioner suara

`python kuesioner/server.py` membuka halaman penilaian di http://127.0.0.1:8791, hanya untuk komputer yang sama. Jawaban tersimpan di `kuesioner/jawaban.db` dan tidak ikut git.

Buat dulu `kuesioner/butir.json`. Letak `berkas` dihitung dari folder `keluaran/`:

```json
[{"id": "p-1", "jenis": "halus", "judul": "Pasangan 1",
  "klip": [{"label": "A", "teks": "Kalimat.", "berkas": "uji/eleanor/001-1.wav"},
           {"label": "B", "teks": "Kalimat.", "berkas": "uji/eleanor+halus/001-1.wav"}]}]
```

Jenis yang tersedia: `suara`, `halus`, `kakhir`, `jc`, `er`, `tempo`, `tempo3`, `desis`, dan `akhir`. Nama suara tidak dikirim ke halaman, kecuali pada `akhir`.
