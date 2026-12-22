"""Indonesian text normalisation for TTS: numbers, money, time, dates,
ordinals, units, abbreviations and acronyms are written out as words before
G2P (speech models are trained on phonemes of plain words).

The rules follow common Indonesian reading (KBBI/PUEBI number words): "." is
the thousands separator and "," the decimal comma. Ambiguous input is read
in the most common way, e.g. "12.30" after "jam"/"pukul" or in hh.mm form
is a time, "1.000" is one thousand.
"""

from __future__ import annotations

import re

_UNITS = ["nol", "satu", "dua", "tiga", "empat", "lima", "enam", "tujuh", "delapan", "sembilan"]
_SCALES = [(10**12, "triliun"), (10**9, "miliar"), (10**6, "juta"), (10**3, "ribu")]

MONTHS = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus",
          "September", "Oktober", "November", "Desember"]
_MONTH_ABBR = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "mei": 5, "jun": 6, "jul": 7, "agu": 8, "agt": 8, "ags": 8,
    "agus": 8, "sep": 9, "sept": 9, "okt": 10, "nov": 11, "nop": 11, "des": 12,
}

# Abbreviations read as words (lowercase key; trailing dot optional).
ABBREVIATIONS = {
    "dll": "dan lain-lain", "dsb": "dan sebagainya", "dst": "dan seterusnya", "dkk": "dan kawan-kawan",
    "yg": "yang", "dgn": "dengan", "utk": "untuk", "tdk": "tidak", "krn": "karena", "sdh": "sudah",
    "blm": "belum", "jg": "juga", "tgl": "tanggal", "jl": "jalan", "jln": "jalan",
    "bpk": "bapak", "sdr": "saudara", "sdri": "saudari", "kab": "kabupaten", "kec": "kecamatan",
    "kel": "kelurahan", "prov": "provinsi", "hlm": "halaman", "thn": "tahun", "bln": "bulan",
    "mgg": "minggu", "prof": "profesor", "a.n": "atas nama",
    "u.p": "untuk perhatian", "s.d": "sampai dengan", "spt": "seperti",
    "tsb": "tersebut", "lt": "lantai", "kpd": "kepada", "dlm": "dalam", "pd": "pada", "org": "orang", "bbrp": "beberapa",
}

UNITS = {
    "km": "kilometer", "m": "meter", "cm": "sentimeter", "mm": "milimeter", "kg": "kilogram",
    "g": "gram", "gr": "gram", "mg": "miligram", "l": "liter", "ml": "mililiter", "ha": "hektare",
    "jam": "jam", "j": "jam", "mnt": "menit", "dtk": "detik", "s": "detik", "ms": "milidetik",
    "kb": "kilobita", "mb": "megabita", "gb": "gigabita", "tb": "terabita", "mhz": "megahertz",
    "ghz": "gigahertz", "kwh": "kilowatt jam", "w": "watt", "kw": "kilowatt", "v": "volt",
}

SYMBOLS = {"&": " dan ", "+": " plus ", "=": " sama dengan ", "@": " et ", "#": " pagar ", "*": " bintang "}

# All-caps words that are real words, not acronyms to spell out.
_CAPS_WORDS = {"DAN", "YANG", "DI", "KE", "DARI", "INI", "ITU", "ADA", "OKE", "OK", "AKU", "KAMU", "SAYA",
               "IYA", "YA", "TIDAK", "BISA", "MAU", "APA", "SIAPA", "MANA", "HALO", "HAI"}
_LETTER = {"a": "a", "b": "be", "c": "ce", "d": "de", "e": "e", "f": "ef", "g": "ge", "h": "ha", "i": "i",
           "j": "je", "k": "ka", "l": "el", "m": "em", "n": "en", "o": "o", "p": "pe", "q": "ki", "r": "er",
           "s": "es", "t": "te", "u": "u", "v": "fe", "w": "we", "x": "eks", "y": "ye", "z": "zet"}


# Whole words replaced regardless of case.
WORDS = {"ok": "oke", "okay": "oke"}

_ZONES = {"wib": "waktu Indonesia barat", "wita": "waktu Indonesia tengah", "wit": "waktu Indonesia timur"}


def _below_thousand(n: int) -> str:
    words = []
    hundreds, rest = divmod(n, 100)
    if hundreds == 1:
        words.append("seratus")
    elif hundreds > 1:
        words.append(_UNITS[hundreds] + " ratus")
    if rest:
        if rest < 10:
            words.append(_UNITS[rest])
        elif rest == 10:
            words.append("sepuluh")
        elif rest == 11:
            words.append("sebelas")
        elif rest < 20:
            words.append(_UNITS[rest - 10] + " belas")
        else:
            tens, ones = divmod(rest, 10)
            words.append(_UNITS[tens] + " puluh" + (" " + _UNITS[ones] if ones else ""))
    return " ".join(words)


def number_words(n: int) -> str:
    """Cardinal number in words, e.g. 1250 -> 'seribu dua ratus lima puluh'."""
    if n < 0:
        return "minus " + number_words(-n)
    if n == 0:
        return "nol"
    if n >= 10**15:
        return digits_words(str(n))
    words = []
    for scale, name in _SCALES:
        count, n = divmod(n, scale)
        if count:
            words.append("seribu" if scale == 1000 and count == 1 else f"{number_words(count)} {name}")
    if n:
        words.append(_below_thousand(n))
    return " ".join(words)


def digits_words(s: str) -> str:
    """Digit by digit, e.g. '0812' -> 'nol delapan satu dua'."""
    return " ".join(_UNITS[int(c)] for c in s if c.isdigit())


def ordinal_words(n: int) -> str:
    return "pertama" if n == 1 else "ke" + number_words(n)


def _int(s: str) -> int:
    return int(s.replace(".", ""))


def decimal_words(s: str) -> str:
    """'1.250,75' -> 'seribu dua ratus lima puluh koma tujuh lima'."""
    whole, _, frac = s.partition(",")
    out = number_words(_int(whole)) if whole else "nol"
    if frac:
        out += " koma " + digits_words(frac)
    return out


# A number: thousands groups with '.', optional decimal ','.
_NUM = r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?"


def _minutes(m: str) -> str:
    """'15' -> 'lima belas', '05' -> 'nol lima', '00' -> ''."""
    if int(m) == 0:
        return ""
    if m.startswith("0"):
        return "nol " + _UNITS[int(m)]
    return number_words(int(m))


def _time(h: str, m: str, s: str | None = None) -> str:
    """News-style reading: '07.15' -> 'tujuh lima belas', '12.00' -> 'dua belas'."""
    out = number_words(int(h))
    if _minutes(m):
        out += " " + _minutes(m)
    if s and int(s):
        out += " " + number_words(int(s)) + " detik"
    return out


def _date(d: int, m: int, y: str | None) -> str | None:
    if not (1 <= d <= 31 and 1 <= m <= 12):
        return None
    out = f"{number_words(d)} {MONTHS[m - 1]}"
    if y:
        out += " " + number_words(int(y))
    return out


def _spell(word: str) -> str:
    return " ".join(_LETTER.get(c, c) for c in word.lower())


_RULES: list[tuple[re.Pattern[str], object]] = []


def _rule(pattern: str, flags: int = re.I):
    def deco(fn):
        _RULES.append((re.compile(pattern, flags), fn))
        return fn
    return deco


# --- order matters: specific patterns first ----------------------------------

@_rule(r"\b(?:https?://)?(?:www\.)?([a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|id|net|org|co|go|ac|sch|io|ai|app|dev))\b(/\S*)?")
def _domain(m: re.Match[str]) -> str:
    host = m.group(1).replace("-", " strip ")
    return " " + " titik ".join(host.split(".")) + " "


@_rule(r"(?<![\w.,])(\d{1,2})/(\d{1,2})/(\d{4}|\d{2})(?![\w/])")
def _date_slash(m: re.Match[str]) -> str:
    return _date(int(m.group(1)), int(m.group(2)), m.group(3)) or m.group(0).replace("/", " garis miring ")


@_rule(r"(?<![\w.,])(\d{1,2})-(\d{1,2})-(\d{4})(?![\w-])")
def _date_dash(m: re.Match[str]) -> str:
    return _date(int(m.group(1)), int(m.group(2)), m.group(3)) or m.group(0)


@_rule(r"(?<![\w.,-])(\d{4})-(\d{1,2})-(\d{1,2})(?![\w-])")
def _date_iso(m: re.Match[str]) -> str:
    return _date(int(m.group(3)), int(m.group(2)), m.group(1)) or m.group(0)


@_rule(r"\b(\d{1,2})\s+(" + "|".join(sorted(_MONTH_ABBR, key=len, reverse=True)) + r")\.?\s+(\d{4})\b")
def _date_abbr(m: re.Match[str]) -> str:
    return _date(int(m.group(1)), _MONTH_ABBR[m.group(2).lower()], m.group(3)) or m.group(0)


@_rule(r"\b(?:(pukul|jam)\s+)?(\d{1,2})(?:[.:]([0-5]\d))?\s*(am|pm)\b")
def _ampm(m: re.Match[str]) -> str:
    h = int(m.group(2))
    if h > 12:
        return m.group(0)
    pm = m.group(4).lower() == "pm"
    if pm:
        part = "siang" if h in (12, 1, 2) else "sore" if h < 6 else "malam"
    else:
        part = "malam" if h == 12 else "siang" if h == 11 else "pagi"
    word = (m.group(1) or "pukul").lower()
    return f"{word} {_time(str(h), m.group(3) or '00')} {part}"


# Two-digit hour, or any hour after "pukul"/"jam" ("7.15" alone may be a decimal).
@_rule(r"(?<![\w.,:])(?:(pukul|jam)\s+(\d{1,2})|(\d{2}))[:.]([0-5]\d)(?:[:.]([0-5]\d))?(?!\d|[.,:]\d)"
       r"(\s*(?:wib|wita|wit)\b)?")
def _clock(m: re.Match[str]) -> str:
    h = m.group(2) or m.group(3)
    if int(h) > 23:
        return m.group(0)
    out = (m.group(1) or "pukul").lower() + " " + _time(h, m.group(4), m.group(5))
    if m.group(6):
        out += " " + _ZONES[m.group(6).strip().lower()]
    return out


@_rule(r"\(0\d{1,3}\)\s*\d{3,4}[\s-]?\d{3,4}(?!\d)")
def _landline(m: re.Match[str]) -> str:
    return digits_words(m.group(0))


# Numbers that are identifiers are read digit by digit.
@_rule(r"\b(kode pos|kode|pin|nik|npwp|no\.? rek(?:ening)?|nomor rekening|rekening|otp)\s*:?\s*(\d[\d\s-]*\d|\d)\b")
def _identifier(m: re.Match[str]) -> str:
    return f"{m.group(1)} {digits_words(m.group(2))}"


@_rule(r"(?<![\w])(?:\+62|62|0)[\s-]?8\d{1,3}(?:[\s-]?\d{3,4}){2,3}(?!\d)")
def _phone(m: re.Match[str]) -> str:
    s = m.group(0)
    prefix = "plus " if s.startswith("+") else ""
    return prefix + digits_words(s)


@_rule(r"(?<![\w])(-\s?)?rp\.?\s?(-\s?)?(" + _NUM + r")(?:,-)?(?:\s?(rb|ribu|k|jt|juta|m|miliar|t|triliun))?(?!\w)")
def _money(m: re.Match[str]) -> str:
    sign = "minus " if (m.group(1) or m.group(2)) else ""
    return sign + _money_words(m.group(3), (m.group(4) or "").lower())


def _money_words(amount: str, suffix: str) -> str:
    scale = {"rb": "ribu", "ribu": "ribu", "k": "ribu", "jt": "juta", "juta": "juta", "m": "miliar",
             "miliar": "miliar", "t": "triliun", "triliun": "triliun"}.get(suffix)
    whole, _, frac = amount.partition(",")
    if scale:
        words = decimal_words(amount)
        return ("se" + scale if words == "satu" else f"{words} {scale}") + " rupiah"
    words = number_words(_int(whole)) + " rupiah"
    if frac and int(frac):
        # Two decimals are cents ("sen"); ",00" is dropped; other lengths are a decimal.
        words += f" {number_words(int(frac))} sen" if len(frac) == 2 else f" koma {digits_words(frac)}"
    return words


@_rule(r"(" + _NUM + r")\s?(rb|ribu|jt|juta)\b")
def _number_scale(m: re.Match[str]) -> str:
    scale = {"rb": "ribu", "ribu": "ribu", "jt": "juta", "juta": "juta"}[m.group(2).lower()]
    words = decimal_words(m.group(1))
    return "se" + scale if words == "satu" else f"{words} {scale}"


@_rule(r"(" + _NUM + r")\s?-\s?(" + _NUM + r")\s?%")
def _percent_range(m: re.Match[str]) -> str:
    return f"{decimal_words(m.group(1))} sampai {decimal_words(m.group(2))} persen"


@_rule(r"(?<![\d.,])(-?)(" + _NUM + r")\s?%")
def _percent(m: re.Match[str]) -> str:
    return ("minus " if m.group(1) else "") + decimal_words(m.group(2)) + " persen"


@_rule(r"(-?)(" + _NUM + r")\s?°\s?([cfk])\b")
def _temperature(m: re.Match[str]) -> str:
    unit = {"c": "celsius", "f": "fahrenheit", "k": "kelvin"}[m.group(3).lower()]
    return ("minus " if m.group(1) else "") + decimal_words(m.group(2)) + " derajat " + unit


@_rule(r"\bke-(\d+)\b")
def _ordinal(m: re.Match[str]) -> str:
    # Only with a hyphen: "ke 3 tempat" means "to 3 places", not "third".
    return ordinal_words(int(m.group(1)))


@_rule(r"\bno\.?\s*(?=\d)")
def _nomor(m: re.Match[str]) -> str:
    return "nomor "


@_rule(r"\bdr\.\s+(?=[A-Z])", 0)
def _doctor(m: re.Match[str]) -> str:
    return "dokter "


_OPS = {"+": "plus", "-": "minus", "x": "kali", "×": "kali", "*": "kali", "/": "bagi", ":": "bagi"}


# "10 - 3 = 7": an equation, so "-" is minus, not a range.
@_rule(r"(" + _NUM + r")\s*([+\-x×*/:])\s*(" + _NUM + r")\s*=\s*(-?)(" + _NUM + r")")
def _equation(m: re.Match[str]) -> str:
    result = ("minus " if m.group(4) else "") + _number_text(m.group(5))
    return f"{_number_text(m.group(1))} {_OPS[m.group(2)]} {_number_text(m.group(3))} sama dengan {result}"


@_rule(r"(?<![\d/.,])(\d{1,2})/(\d{1,2})(?![\d/])")
def _fraction(m: re.Match[str]) -> str:
    a, b = int(m.group(1)), int(m.group(2))
    if b == 0:
        return m.group(0)
    if (a, b) == (1, 2):
        return "setengah"
    return f"{number_words(a)} per {number_words(b)}"


_UNIT_ALT = "|".join(sorted(UNITS, key=len, reverse=True))


@_rule(r"(?<![\d.,])(" + _NUM + r")\s?-\s?(" + _NUM + r")(?:\s?(" + _UNIT_ALT + r")\b)?(?![\d])")
def _range(m: re.Match[str]) -> str:
    out = f"{_number_text(m.group(1))} sampai {_number_text(m.group(2))}"
    if m.group(3):
        out += " " + UNITS[m.group(3).lower()]
    return out


@_rule(r"(" + _NUM + r")\s?(" + "|".join(sorted(UNITS, key=len, reverse=True)) + r")(?:/(jam|j|dtk|s|mnt))?\b")
def _unit(m: re.Match[str]) -> str:
    out = decimal_words(m.group(1)) + " " + UNITS[m.group(2).lower()]
    if m.group(3):
        out += " per " + UNITS[m.group(3).lower()]
    return out


@_rule(r"(?<![\w.,])-(" + _NUM + r")(?![\w])")
def _negative(m: re.Match[str]) -> str:
    return "minus " + decimal_words(m.group(1))


@_rule(r"([a-z]+)-?(\d+)\b")
def _word_number(m: re.Match[str]) -> str:
    word = m.group(1)
    return f"{_acronym(word)} {_number_text(m.group(2))}"


@_rule(r"(\d+)([a-z]+)\b")
def _number_word(m: re.Match[str]) -> str:
    return f"{_number_text(m.group(1))} {m.group(2)}"


def _number_text(s: str) -> str:
    # Leading zero (codes, ids): digit by digit.
    if len(s) > 1 and s[0] == "0" and "," not in s:
        return digits_words(s)
    return decimal_words(s)


# "7.15" cannot be a thousands group (those have 3 digits): an English-style
# decimal, read like "7,15". Two-digit hours were already read as a time.
@_rule(r"(?<![\w.,])(\d+)\.(\d{1,2})(?![\d.,])")
def _dot_decimal(m: re.Match[str]) -> str:
    return f"{number_words(int(m.group(1)))} koma {digits_words(m.group(2))}"


@_rule(r"(?<![\w])(" + _NUM + r")(?![\w])")
def _number(m: re.Match[str]) -> str:
    return _number_text(m.group(1))


def _acronym(word: str) -> str:
    """Spell short or vowel-poor acronyms (KTP, API, BPJS); read
    pronounceable ones as words (COVID, NASA, ASEAN)."""
    if word.isupper() and 2 <= len(word) <= 5 and word not in _CAPS_WORDS:
        vowels = sum(c in "AIUEO" for c in word)
        if len(word) <= 3 or vowels <= 1:
            return _spell(word)
        return word.lower()
    if len(word) == 1:
        return _spell(word)
    return word


def _abbreviations(text: str) -> str:
    def repl(m: re.Match[str]) -> str:
        full = ABBREVIATIONS.get(m.group(1).lower())
        if not full:
            return m.group(0)
        # Keep the period when the abbreviation ends a sentence ("..., dll."),
        # but not when the text is only the abbreviation.
        if m.group(0).endswith(".") and not text[m.end():].strip() and text[: m.start()].strip():
            full += "."
        return full

    keys = sorted(ABBREVIATIONS, key=len, reverse=True)
    pattern = r"\b(" + "|".join(re.escape(k) for k in keys) + r")\.?(?=\s|$|[,;:!?)])"
    return re.sub(pattern, repl, text, flags=re.I)


def normalize(text: str) -> str:
    """Return text with every number, symbol and abbreviation as words."""
    text = text.replace("\u00a0", " ").replace("–", "-").replace("—", " - ")
    text = re.sub(r"[“”«»]", '"', text)
    text = re.sub(r"[‘’`´]", "'", text)
    text = _abbreviations(text)
    for pattern, fn in _RULES:
        text = pattern.sub(fn, text)  # type: ignore[arg-type]
    # Acronyms in all caps (TTS, API, PLN) are spelled letter by letter.
    text = re.sub(r"\b[A-Z]{2,5}\b", lambda m: _acronym(m.group(0)), text)
    for sym, word in SYMBOLS.items():
        text = text.replace(sym, word)
    text = text.replace("/", " atau ")
    text = re.sub(r"\b(atau)(?:\s+atau\b)+", r"\1", text, flags=re.I)
    text = re.sub(r"\b(" + "|".join(WORDS) + r")\b", lambda m: WORDS[m.group(1).lower()], text, flags=re.I)
    # A sentence that starts right after a period ("pagi.Kami") needs a space.
    text = re.sub(r"([a-zA-Z])([.!?])([A-Za-z])", r"\1\2 \3", text)
    text = re.sub(r"[()\[\]{}\"]", " ", text)
    text = re.sub(r"\s*;\s*", ", ", text)
    text = re.sub(r"\s*:\s*", ", ", text)
    return re.sub(r"\s+", " ", text).strip()


def split_sentences(text: str, max_chars: int = 220) -> list[str]:
    """Split normalised text into sentences; long sentences are split at
    commas, then at spaces, so each chunk stays below max_chars."""
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    out: list[str] = []
    for part in parts:
        while len(part) > max_chars:
            cut = part.rfind(", ", 0, max_chars)
            if cut < max_chars // 3:
                cut = part.rfind(" ", 0, max_chars)
            if cut <= 0:
                cut = max_chars
            out.append(part[: cut + 1].strip())
            part = part[cut + 1 :].strip()
        if part:
            out.append(part)
    return [p for p in out if re.search(r"\w", p)]
