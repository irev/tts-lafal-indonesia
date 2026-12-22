"""Antarmuka untuk proyek lain: teks masuk, gelombang suara keluar."""
import threading
from pathlib import Path
import numpy as np
from .kitten import Voice
from .normalisasi import normalize, split_sentences
from .pilihan import pilihan
from .unduh import WAJIB, kurang
AMAN = "+halus+jc+aman4_10_22+akhir2"
# Setelan terbaik tiap suara menurut pengukuran dan pendengar sampai saat ini.
SUARA = {"eleanor": "eleanor" + AMAN, "grace": "grace+halus+akhir2+es100-0", "serena": "serena" + AMAN, "diana": "diana+halus+akhir2+laju90", "otis": "otis" + AMAN}
SUARA_KOKORO = {"george": "bm_george" + AMAN + "+laju108", "daniel": "bm_daniel" + AMAN, "jessica": "af_jessica" + AMAN, "adam": "am_adam" + AMAN}

class Lafal:
    """Satu suara Inggris yang membaca bahasa Indonesia dan campuran Indonesia-Inggris.

    lafal = Lafal(); audio, laju = lafal.ucapkan("Nanti kita meeting jam tujuh.", suara="eleanor")
    audio: numpy float32 mono antara -1 dan 1; laju: 24000. Aman dipanggil dari beberapa thread (dikerjakan bergantian).
    """
    laju = 24000
    def __init__(self, model=None):
        self.model = Path(model) if model else None; lost = kurang(WAJIB, self.model)
        if lost: raise FileNotFoundError(f"model belum lengkap ({', '.join(lost)}); jalankan: lafal unduh")
        self._voice, self._kokoro, self._lock = Voice(self.model, ketat=False), None, threading.Lock()
    @staticmethod
    def suara(): return [*SUARA, *SUARA_KOKORO]
    def bahasa(self, teks):
        """[(kata, "id"|"en")], untuk memeriksa hasil deteksi bahasa."""
        return [(teks[a:b], l) for a, b, l, _ in self._voice.det.label(teks)]
    def potongan(self, teks, suara="eleanor", tempo=1.0):
        """Suara per kalimat, supaya kalimat pertama bisa diputar lebih dulu. tempo: 1.1 berarti 10% lebih cepat."""
        if suara not in SUARA and suara not in SUARA_KOKORO: raise ValueError(f"suara tidak dikenal: {suara}; pilihan: {', '.join(self.suara())}")
        if not 0.5 <= tempo <= 2: raise ValueError("tempo harus antara 0,5 dan 2")
        who, a = pilihan(SUARA.get(suara) or SUARA_KOKORO[suara]); a["speed"] = a.get("speed", 1.0) * tempo
        for kalimat in split_sentences(normalize(teks)):
            with self._lock:
                if suara in SUARA: x = self._voice.say(kalimat, who, **a)
                else:
                    if self._kokoro is None:
                        from .kokoro import Kokoro
                        self._kokoro = Kokoro(self.model)
                    ipa, native = self._voice.phonemes(kalimat); x = self._kokoro.say(ipa, native, self._voice.is_id, who, **a)
            yield np.asarray(x, np.float32)
    def ucapkan(self, teks, suara="eleanor", tempo=1.0, jeda=0.18):
        """(audio, laju) untuk seluruh teks. jeda: detik senyap di antara kalimat."""
        out = []
        for x in self.potongan(teks, suara, tempo): out += [np.zeros(int(self.laju * jeda), np.float32)] * bool(out) + [x]
        return (np.concatenate(out) if out else np.zeros(0, np.float32)), self.laju
