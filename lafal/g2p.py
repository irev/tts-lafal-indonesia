"""Indonesian grapheme-to-phoneme conversion.

Ported from g2p-id by Wikidepia (https://github.com/Wikidepia/g2p-id, code
MIT licensed; the BERT model and dictionary are CC BY-NC-SA 4.0 and are read
from the model folder, not copied). Changes from the original:

- nltk ``TweetTokenizer`` and sacremoses ``MosesDetokenizer`` are replaced by
  equivalent regular expressions, so no extra dependencies are needed.
- Model and dictionary paths are passed in instead of being package-relative.
- A per-instance cache avoids running the BERT predictor twice for a word.
- Words longer than the predictor's 32-token input are kept as written
  (the original raises an ONNX dimension error and the whole call fails).
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import onnxruntime

from .suku_kata import SyllableSplitter

ABJAD_MAPPING = {
    "a": "a", "b": "bé", "c": "cé", "d": "dé", "e": "é", "f": "èf", "g": "gé",
    "h": "ha", "i": "i", "j": "jé", "k": "ka", "l": "èl", "m": "èm", "n": "èn",
    "o": "o", "p": "pé", "q": "ki", "r": "èr", "s": "ès", "t": "té", "u": "u",
    "v": "vé", "w": "wé", "x": "èks", "y": "yé", "z": "zèt",
}

PHONETIC_MAPPING = {
    "sy": "ʃ", "ny": "ɲ", "ng": "ŋ", "dj": "dʒ", "'": "ʔ", "c": "tʃ", "é": "e",
    "è": "ɛ", "ê": "ə", "g": "ɡ", "I": "ɪ", "j": "dʒ", "ô": "ɔ", "q": "k",
    "U": "ʊ", "v": "f", "x": "ks", "y": "j",
}

# Regular expressions copied verbatim from nltk 3.9.1 (nltk/tokenize/casual.py,
# Apache License 2.0, Copyright (C) 2001-2024 NLTK Project) — only the
# alternatives that can still match after G2P's input filter ([ a-z0-9'.,?!])
# are kept, in TweetTokenizer's order: URLs (naked domains), phone numbers,
# emoticons, then words/numbers/ellipses/other.
_NLTK_URLS = '\t\t\t# Capture 1: entire matched URL\n  (?:\n  https?:\t\t\t\t# URL protocol and colon\n    (?:\n      /{1,3}\t\t\t\t# 1-3 slashes\n      |\t\t\t\t\t#   or\n      [a-z0-9%]\t\t\t\t# Single letter or digit or \'%\'\n                                       # (Trying not to match e.g. "URI::Escape")\n    )\n    |\t\t\t\t\t#   or\n                                       # looks like domain name followed by a slash:\n    [a-z0-9.\\-]+[.]\n    (?:[a-z]{2,13})\n    /\n  )\n  (?:\t\t\t\t\t# One or more:\n    [^\\s()<>{}\\[\\]]+\t\t\t# Run of non-space, non-()<>{}[]\n    |\t\t\t\t\t#   or\n    \\([^\\s()]*?\\([^\\s()]+\\)[^\\s()]*?\\) # balanced parens, one level deep: (...(...)...)\n    |\n    \\([^\\s]+?\\)\t\t\t\t# balanced parens, non-recursive: (...)\n  )+\n  (?:\t\t\t\t\t# End with:\n    \\([^\\s()]*?\\([^\\s()]+\\)[^\\s()]*?\\) # balanced parens, one level deep: (...(...)...)\n    |\n    \\([^\\s]+?\\)\t\t\t\t# balanced parens, non-recursive: (...)\n    |\t\t\t\t\t#   or\n    [^\\s`!()\\[\\]{};:\'".,<>?«»“”‘’]\t# not a space or one of these punct chars\n  )\n  |\t\t\t\t\t# OR, the following to match naked domains:\n  (?:\n  \t(?<!@)\t\t\t        # not preceded by a @, avoid matching foo@_gmail.com_\n    [a-z0-9]+\n    (?:[.\\-][a-z0-9]+)*\n    [.]\n    (?:[a-z]{2,13})\n    \\b\n    /?\n    (?!@)\t\t\t        # not succeeded by a @,\n                            # avoid matching "foo.na" in "foo.na@example.com"\n  )\n'
_NLTK_PHONE = '\n    (?:\n      (?:            # (international)\n        \\+?[01]\n        [ *\\-.\\)]*\n      )?\n      (?:            # (area code)\n        [\\(]?\n        \\d{3}\n        [ *\\-.\\)]*\n      )?\n      \\d{3}          # exchange\n      [ *\\-.\\)]*\n      \\d{4}          # base\n    )'
_NLTK_EMOTICONS = "\n    (?:\n      [<>]?\n      [:;=8]                     # eyes\n      [\\-o\\*\\']?                 # optional nose\n      [\\)\\]\\(\\[dDpP/\\:\\}\\{@\\|\\\\] # mouth\n      |\n      [\\)\\]\\(\\[dDpP/\\:\\}\\{@\\|\\\\] # mouth\n      [\\-o\\*\\']?                 # optional nose\n      [:;=8]                     # eyes\n      [<>]?\n      |\n      </?3                       # heart\n    )"
_NLTK_WORDS = "\n    (?:[^\\W\\d_](?:[^\\W\\d_]|['\\-_])+[^\\W\\d_]) # Words with apostrophes or dashes.\n    |\n    (?:[+\\-]?\\d+[,/.:-]\\d+[+\\-]?)  # Numbers, including fractions, decimals.\n    |\n    (?:[\\w_]+)                     # Words without apostrophes or dashes.\n    |\n    (?:\\.(?:\\s*\\.){1,})            # Ellipsis dots.\n    |\n    (?:\\S)                         # Everything else that isn't whitespace.\n    "
_TOKEN = re.compile(
    "(" + "|".join((_NLTK_URLS, _NLTK_PHONE, _NLTK_EMOTICONS, _NLTK_WORDS)) + ")",
    re.VERBOSE | re.I | re.UNICODE,
)
# TweetTokenizer shortens runs of 4+ identical non-alphanumeric characters.
_HANG = re.compile('([^a-zA-Z0-9])\\1{3,}')


def tokenize(text: str) -> list[str]:
    return _TOKEN.findall(_HANG.sub(r"\1\1\1", text))


def detokenize(tokens: list[str]) -> str:
    """Join like MosesDetokenizer(lang="id") does for this character set:
    sentence punctuation attaches to the previous token."""
    out = ""
    for tok in tokens:
        if not out:
            out = tok
        elif re.fullmatch(r"[.,?!]+|\.(?:\s*\.)+", tok):
            out += tok
        else:
            out += " " + tok
    return out


MAX_PREDICT_LEN = 32


class Predictor:
    """Predicts which 'e' sound a word uses with a masked BERT model."""

    vocab = ['', '[UNK]', 'a', 'n', 'ê', 'e', 'i', 'r', 'k', 's', 't', 'g', 'm', 'u', 'l',
             'p', 'o', 'd', 'b', 'h', 'c', 'j', 'y', 'f', 'w', 'v', 'z', 'x', 'q', '[mask]']

    def __init__(self, model_path: str | Path, threads: int = 1):
        self.mask_token_id = self.vocab.index("[mask]")
        opts = onnxruntime.SessionOptions()
        opts.intra_op_num_threads = threads
        self.session = onnxruntime.InferenceSession(str(model_path), opts, providers=["CPUExecutionProvider"])

    def predict(self, word: str) -> str:
        text = [self.vocab.index(c) if c != "e" else self.mask_token_id for c in word]
        text.extend([0] * (32 - len(text)))
        inputs = np.array([text], dtype=np.int64)
        (predictions,) = self.session.run(None, {"input_4": inputs})
        _, masked_index = np.where(inputs == self.mask_token_id)
        predicted_ids = np.argmax(predictions[0][masked_index], axis=1)
        for i, idx in enumerate(masked_index):
            text[idx] = predicted_ids[i]
        return "".join(self.vocab[i] for i in text if i != 0)


class G2P:
    def __init__(self, model_path: str | Path, dict_path: str | Path, threads: int = 1):
        with open(dict_path, encoding="utf-8") as f:
            self.dict: dict[str, str] = json.load(f)
        self.predictor = Predictor(model_path, threads)
        self.syllable_splitter = SyllableSplitter()
        self._cache: dict[str, str] = {}

    def __call__(self, text: str) -> str:
        text = text.lower()
        text = re.sub(r"[^ a-z0-9'\.,?!-]", "", text)
        text = text.replace("-", " ")
        prons = [self.word(w) for w in tokenize(text)]
        return detokenize(prons)

    def word(self, word: str) -> str:
        cached = self._cache.get(word)
        if cached is None:
            cached = self._word(word)
            if len(self._cache) < 50_000:
                self._cache[word] = cached
        return cached

    def _word(self, word: str) -> str:
        # PUEBI pronunciation
        if word in self.dict:
            pron = self.dict[word]
        elif len(word) == 1 and word in ABJAD_MAPPING:
            pron = ABJAD_MAPPING[word]
        elif "e" not in word or not word.isalpha() or len(word) > MAX_PREDICT_LEN:
            pron = word
        else:
            pron = self.predictor.predict(word)

        pron = pron.replace("é", "e").replace("è", "e")
        if pron.startswith("x"):
            pron = "s" + pron[1:]

        sylls = self.syllable_splitter.split_syllables(pron)
        stress_loc = len(sylls) - 1
        if len(sylls) > 1 and "ê" in sylls[-2]:
            if "ê" in sylls[-1]:
                stress_loc = len(sylls) - 2
            else:
                stress_loc = len(sylls)

        alophone = {"e": "é", "o": "o"}
        alophone_map = {"i": "I", "u": "U", "e": "è", "o": "ô"}
        for i, syll in enumerate(sylls, start=1):
            if i == stress_loc:
                syll = "ˈ" + syll
            for v in ["e", "o"]:
                if v in syll and not syll.endswith(v) and i == len(sylls):
                    alophone[v] = alophone_map[v]
            for v in ["i", "u"]:
                if (
                    v in syll
                    and not syll.startswith("ˈ")
                    and not syll.endswith(v)
                    and (not any(syll.endswith(x) for x in ["m", "n", "ng"]) or i == len(sylls))
                ):
                    syll = syll.replace(v, alophone_map[v])
            if syll.endswith("nk"):
                syll = syll[:-2] + "ng"
            elif syll.endswith("d"):
                syll = syll[:-1] + "t"
            elif syll.endswith("b"):
                syll = syll[:-1] + "p"
            elif syll.endswith("k") or (syll.endswith("g") and not syll.endswith("ng")):
                syll = syll[:-1] + "'"
            sylls[i - 1] = syll

        pron = "".join(sylls)
        for v in alophone:
            if v == "o" and pron.count("o") == 1:
                continue
            pron = pron.replace(v, alophone[v])
        for g, p in PHONETIC_MAPPING.items():
            pron = pron.replace(g, p)
        return pron.replace("kh", "x")
