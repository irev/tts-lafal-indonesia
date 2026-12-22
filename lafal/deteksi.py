"""Bahasa per kata: aturan pasti -> imbuhan -> skor frekuensi/pola huruf -> pengaruh tetangga (forward-backward)."""
from __future__ import annotations
import math, re
from collections import defaultdict
from .jalur import KAMUS
from .kata_inggris import WORDS

RAW = KAMUS
ONLY_EN = 2.5                              # ada di kamus Inggris, tidak di kamus Indonesia
STAY, SWITCH = 0.70, 0.30                  # nilai awal 0,85/0,15 terlalu berat untuk satu kata Inggris di kalimat Indonesia
EN_ABOVE, ID_BELOW = 1.39, -0.01          # di antaranya: ragu, dibaca Indonesia
CAP = 6.0
LOCK = frozenset("""dan di ke yang ini itu dari untuk dengan pada ada tidak bukan akan sudah belum bisa mau aku kamu saya kami kita dia mereka
ya tapi atau juga saja lagi jadi kalau karena sama buat dua tiga empat lima enam tujuh delapan sembilan sepuluh nanti tadi besok kemarin apa siapa mana
kapan kenapa bagaimana sih deh dong kok nih tuh kan pun nya si para per pak bu mas mbak""".split())
# Serapan yang lazim dibaca secara Indonesia walau ejaannya sama dengan Inggris.
LOAN = frozenset("""data film bank bus hotel radio internet video laptop robot drama album atom bar bonus bola kamera plastik persen final
focus group modern normal total moral mental formal lokal sosial digital virtual moderator motor mobil opera organ panel paket pilot piano
program project proyek sport stadion studio taxi taksi tank target tempo tender tiket transfer translator tutor unit universal visa vitamin zebra
gitar genre grup komputer konsep kopi lampu list minus model moment monitor museum oven parade partner pasta pizza poster printer protein pro
sensor serial server siren solo solusi spiral super tenor teras test tradisional trend tumor veteran virus format fokus festival editor
detail dokter diet diesel desain blog baterai bakteri audio artis area agenda alarm album instan insting jaket jeans""".split()) - frozenset("focus group project server test trend moment partner sport translator".split())
# Nama tempat/orang dan kata yang ada di kamus Inggris tetapi dibaca secara Indonesia.
LOCAL = frozenset("""indonesia korea pakistan thailand malaysia arab iran irak india turki muhammad ahmad ali siti jakarta bandung surabaya medan bali
jawa sumatra papua aceh euro rumor dolar rupiah""".split())
NAMES = dict(l.split("\t") for l in (RAW.parent / "nama.tsv").read_text(encoding="utf-8").splitlines() if l and l[0] != "#")
PHRASES = {("air", "conditioner"), ("air", "port"), ("air", "line"), ("traffic", "jam"), ("cat", "food"), ("black", "cat"), ("cute", "cat")}
PREFIX = ("nge", "meng", "men", "mem", "me", "di", "ke", "ter", "ber", "se")
SUFFIX = ("nya", "kan", "an", "in", "ku", "mu", "lah")
WORD = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)*")


def _freq(name):
    rows = [l.split() for l in (RAW / name).read_text(encoding="utf-8").splitlines()]
    total = sum(int(c) for _, c in rows)
    return {w: int(c) * 1e6 / total for w, c in rows}


class Letters:
    """Model pola huruf (1-4 huruf, saling mundur) dari daftar kata, tiap kata berbobot log frekuensinya."""
    def __init__(self, words):
        self.n, self.ctx = defaultdict(float), defaultdict(float)
        for w, f in words:
            k = math.log1p(f); s = "^^^" + w + "$"
            for i in range(3, len(s)):
                for o in range(4): self.n[s[i - o:i + 1]] += k; self.ctx[s[i - o:i]] += k if o else 0
        self.total = sum(v for g, v in self.n.items() if len(g) == 1)
    def logp(self, w):
        s, out = "^^^" + w + "$", 0.0
        for i in range(3, len(s)):
            p = (self.n.get(s[i], 0) + 0.5) / (self.total + 15)
            for o in range(1, 4):
                h = s[i - o:i]; p = (self.n.get(s[i - o:i + 1], 0) + 5 * p) / (self.ctx.get(h, 0) + 5)
            out += math.log(p)
        return out


class Detector:
    def __init__(self):
        self.id, self.en = _freq("id_50k.txt"), _freq("en_50k.txt")
        self.id_lex = {l.split("\t")[0].lower() for l in (RAW / "lexicon_id.tsv").read_text(encoding="utf-8").splitlines()}
        self.id_lex |= {l.split(",")[0].lower() for l in (RAW / "schwa_dict.csv").read_text(encoding="utf-8").splitlines()[1:]}
        self.en_lex = {re.sub(r"\(\d+\)$", "", l.split()[0]) for l in (RAW / "cmudict.dict").read_text(encoding="utf-8").splitlines() if l.strip()}
        ok = lambda w: w.isascii() and w.isalpha()
        self.lm_id = Letters((w, f) for w, f in self.id.items() if ok(w) and f > 3 * self.en.get(w, 0))
        self.lm_en = Letters((w, f) for w, f in self.en.items() if ok(w) and f > 3 * self.id.get(w, 0) and w in self.en_lex)

    def score(self, w):
        """> 0 condong Inggris."""
        fi, fe = self.id.get(w, 0), self.en.get(w, 0)
        letters = max(-CAP, min(CAP, self.lm_en.logp(w) - self.lm_id.logp(w))) if w.isalpha() else CAP
        seen = max(fi, fe); s = math.log((fe + 0.3) / (fi + 0.3)); lam = seen / (seen + 1)
        s = lam * s + (1 - lam) * letters
        if w not in self.en_lex: s = min(s, 0.0)               # tidak ada di kamus Inggris: jangan pernah menebak Inggris
        elif w not in self.id_lex: s += ONLY_EN
        if w in WORDS and fe > fi / 2: s += 2.0                 # daftar kata Inggris umum
        if w in self.id_lex: s -= 1.5
        return max(-CAP, min(CAP, s))

    def split(self, w, hyphen=False):
        """(awalan, akar, akhiran) bila akarnya Inggris; None bila bukan."""
        if w in self.id_lex or w in LOCK or w in self.en_lex and self.score(w) > 1.69: return None
        best = None
        for p in ("",) + PREFIX:
            for x in ("",) + SUFFIX:
                if not (p or x) or not (w.startswith(p) and w.endswith(x)): continue
                root = w[len(p):len(w) - len(x)]
                if len(root) < 3 or root not in self.en_lex or root in LOAN or root in LOCK: continue
                s = self.score(root)
                if s > (0.69 if hyphen else 1.69) and (best is None or s + 0.1 * len(root) > best[0]):
                    best = (s + 0.1 * len(root), p, root, x)
        return best and best[1:]

    def label(self, text):
        """[(awal, akhir, 'id'|'en', L)] untuk tiap kata; kata berimbuhan menjadi beberapa potongan."""
        m = list(WORD.finditer(text)); w = [x.group().lower().replace("’", "'") for x in m]
        e, cut = [], {}
        for i, x in enumerate(w):
            pair = (i and (w[i - 1], x) in PHRASES) or (i + 1 < len(w) and (x, w[i + 1]) in PHRASES)
            s = CAP + 2 if pair or NAMES.get(x) == 'en' else -CAP - 2 if x in NAMES else -CAP - 2 if x in LOCK or x in LOAN or x in LOCAL else None
            if s is None:
                near = (i and text[m[i - 1].end():m[i].start()] == "-") or (i + 1 < len(w) and text[m[i].end():m[i + 1].start()] == "-")
                parts = self.split(x, bool(near))
                if parts: cut[i] = parts; s = 0.0
                else: s = self.score(x)
            e.append(s)
        n = len(w)
        turn = [0.5 if re.search(r"[.,!?;:()\"]", text[m[i].end():m[i + 1].start()]) else SWITCH for i in range(n - 1)]
        def move(L, t):  # log-odds setelah satu perpindahan
            p = 1 / (1 + math.exp(-max(-30, min(30, L)))); q = p * (1 - t) + (1 - p) * t
            return math.log(q / (1 - q))
        fwd, bwd = [0.0] * n, [0.0] * n
        for i in range(1, n): fwd[i] = move(fwd[i - 1] + e[i - 1], turn[i - 1])
        for i in range(n - 2, -1, -1): bwd[i] = move(bwd[i + 1] + e[i + 1], turn[i])
        out = []
        for i, x in enumerate(m):
            if i in cut:
                a = x.start(); p, r, s = cut[i]
                if p: out.append((a, a + len(p), "id", -CAP))
                out.append((a + len(p), a + len(p) + len(r), "en", CAP))
                if s: out.append((a + len(p) + len(r), x.end(), "id", -CAP))
                continue
            L = fwd[i] + bwd[i] + e[i]
            out.append((x.start(), x.end(), "en" if L > EN_ABOVE else "id", L))
        return out
