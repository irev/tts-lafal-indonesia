"""Fonem espeak -> simbol yang dipakai saat melatih Kitten/Kokoro (gaya misaki)."""
import re
US = [("aɪ", "I"), ("aʊ", "W"), ("eɪ", "A"), ("oʊ", "O"), ("ɔɪ", "Y"), ("tʃ", "ʧ"), ("dʒ", "ʤ"), ("ɜː", "ɜɹ"), ("ɚɹ", "əɹ"), ("ɚ", "əɹ"),
      ("ɐ", "ə"), ("ᵻ", "ɪ"), ("ɾ", "T"), ("ː", "")]
def english_us(ipa):
    for a, b in US: ipa = ipa.replace(a, b)
    return ipa
def indonesian(ipa, r="r"):
    return ipa.replace("tʃ", "ʧ").replace("dʒ", "ʤ").replace("r", r)
