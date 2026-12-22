# Atribusi dan lisensi komponen

Kode repo ini berlisensi MIT, sedangkan makalah serta data ujinya CC BY 4.0. Daftar di bawah memuat komponen pihak ketiga.

Uraian lengkapnya ada di `makalah/pdf/lisensi.pdf` pada repo. Dokumen ini bukan nasihat hukum.

## Ikut di dalam repo dan paket

| Berkas | Asal | Lisensi |
|---|---|---|
| `lafal/data/kamus/id_50k.txt`, `en_50k.txt` | [FrequencyWords 2018](https://github.com/hermitdave/FrequencyWords), Hermit Dave | CC BY-SA 4.0 |
| `lafal/data/kamus/cmudict.dict` | [CMUdict](https://github.com/cmusphinx/cmudict), Carnegie Mellon University | Bergaya BSD |
| `lafal/data/kamus/lexicon_id.tsv` | [g2p_id](https://github.com/bookbot-kids/g2p_id), Bookbot | Apache-2.0 |
| `lafal/data/kamus/schwa_dict.csv` | [g2p-id](https://github.com/Wikidepia/g2p-id), Wikidepia | MIT |
| `lafal/g2p.py` | Diadaptasi dari g2p-id, Wikidepia. Pola tokennya dari NLTK 3.9.1 | MIT; Apache-2.0 |
| `lafal/suku_kata.py` | [syllable_splitter](https://github.com/fahadh4ilyas/syllable_splitter) | MIT |

Teks lisensinya ada di folder `lisensi/`.

## Diunduh atau dipasang terpisah

| Komponen | Lisensi | Catatan |
|---|---|---|
| Kitten TTS 2 Mini, KittenML | Apache-2.0 | |
| Kokoro-82M, hexgrad | Apache-2.0 | |
| `dict.json` dan `bert_pron.onnx` dari g2p-id versi 2022 | CC BY-NC-SA 4.0 | **Nonkomersial**, dan wajib agar paket berjalan |
| piper-tts, berisi espeak-ng | GPL-3.0 | Kewajiban GPL berlaku bila hasilnya disebarkan |
| Suara Piper `id_ID-news_tts` | Data CC BY-NC-SA 4.0 | Hanya pembanding penelitian |
| Whisper large-v3-turbo | MIT | Hanya alat ukur |
