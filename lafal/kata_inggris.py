"""Daftar kata Inggris umum, dan pendeteksi sederhana (daftar kata + pola ejaan) yang menjadi pembanding di makalah."""
from __future__ import annotations
import re

WORDS = frozenset("""
the and you your yours was been being with from this that these those what when where which who whom why how
will would shall should could can't cannot don't doesn't didn't isn't aren't wasn't won't let's
his her hers its our their them they she him myself yourself
have has had having does did done get gets got getting make makes made making take takes took taken
go went gone going come comes came coming see sees saw seen look looks looking want wants wanted
know knows knew known think thinks thought say says said tell tells told give gives gave given
find finds found use uses used using work works worked working need needs needed
new old good great best better bad worst big small long short high low first last next previous
more most less least many much few some any every each other another same different
all only just also too very really still even never always often sometimes again ever
not yes please thanks thank sorry hello hi bye welcome
one two three four five six seven eight nine ten hundred thousand million
day days week weekend month year today tonight tomorrow yesterday morning afternoon evening night time now later soon
monday tuesday wednesday thursday friday saturday sunday january february march may june july august october december
weather cloudy sunny rainy rain storm wind cloud clouds sky light heavy hot cold warm cool temperature
movie movies action story stories series season thriller horror comedy romance adventure fantasy
love life live dead death heart world earth war peace king queen lord game games gaming player players
man woman women boy girl kid kids family friend friends people house home city country road way
dark black white red blue green yellow gold silver star stars moon sun fire ice tree stone
song songs music playlist album artist band singer rock jazz release remix cover lyrics
download upload update updated upgrade install installed uninstall setting settings restart shutdown shut
file files password login logout account profile mail website page link links
share shared like likes follow follower followers following subscribe subscriber subscribers comment comments
post posts story reels streaming stream channel content creator influencer vlog podcast trending
software hardware smartphone keyboard mouse speaker speakers headset charger screen screenshot display camera
driver drivers storage backup restore cloud computing network bluetooth wifi hotspot router
app apps application store play stop start close open save delete copy paste cut search find
meeting schedule deadline feedback review reminder task tasks project team teamwork leader meeting
score goal goals match league champion champions cup winner round
google youtube netflix spotify whatsapp instagram facebook tiktok twitter microsoft windows android apple
iphone ipad macbook chrome firefox edge steam discord zoom gmail drive maps translate assistant
free price deal shop shopping delivery payment checkout cart voucher cashback
power off sleep battery unmute brightness
speed test check fix error bug crash loading processing ready
artificial intelligence machine learning deep language science
breaking news latest recommendation recommended popular favorite favourite
feature features version release basic 
happy birthday christmas holiday summer spring autumn
about after before between through without within around under into onto upon
because while until since though although however whether either neither both
here there everywhere somewhere anywhere something anything nothing everything someone anyone nobody everyone
today's stranger things breaking bad squid avengers spider iron captain marvel frozen
are were goes over water winter order sale pause mute email browser folder trailer web
""".split())

# Short words that are only English when they sit next to English words.
JOINERS = frozenset("a i an of on in to is at us me no so do my up it be we he or as by am if".split())

# Read fine as Indonesian; taken into an English phrase they stand between two words of.
BORROWED = frozenset("film data video online offline hotel radio internet final pop drama blog laptop bank mode menu".split())

# Spellings Indonesian does not use (not "ee" or "oo": keenam, koordinator).
SPELLING = re.compile(r"^wh|^th|th$|^wr|ck|ough|ight|[tc]ion$|[^s]sh$|n't$|'(s|re|ll|ve|m|d)$")

TOKEN = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)?|[^A-Za-z]+")


def _kind(word: str, indonesian: dict[str, str] | None) -> str:
    w = word.lower().replace("’", "'")
    if w in WORDS:
        return "en"
    if w in JOINERS:
        return "joiner"
    if w in BORROWED:
        return "borrowed"
    if len(w) > 2 and SPELLING.search(w) and not (indonesian and w in indonesian):
        return "en"
    return "id"


def split_languages(sentence: str, indonesian: dict[str, str] | None = None) -> list[tuple[str, str]]:
    """``[("id"|"en", text), ...]`` covering the sentence in order. indonesian
    is the g2p dictionary: its words are never guessed to be English."""
    tokens = TOKEN.findall(sentence)
    words = [i for i, t in enumerate(tokens) if t[0].isascii() and t[0].isalpha()]
    kinds = [_kind(tokens[i], indonesian) for i in words]
    english = [k == "en" for k in kinds]

    # punctuation between two words ends a phrase
    def joined(a: int, b: int) -> bool:
        return all(not re.search(r"[.!?,;:()\"]", tokens[i]) for i in range(words[a] + 1, words[b]))

    # a sentence that is mostly English is English as a whole
    if len(words) >= 3 and sum(k in ("en", "joiner") for k in kinds) >= 0.7 * len(words) and english.count(True) >= 2:
        english = [True] * len(words)
    else:
        for i, kind in enumerate(kinds):  # "of Us" after "The Last"
            if kind == "joiner" and i and english[i - 1] and joined(i - 1, i):
                english[i] = True
        for i in range(len(kinds) - 2, -1, -1):  # "a" before "new day"
            if kinds[i] == "joiner" and english[i + 1] and joined(i, i + 1):
                english[i] = True
        for i in range(1, len(kinds) - 1):  # "the film festival"
            if kinds[i] == "borrowed" and english[i - 1] and english[i + 1] and joined(i - 1, i) and joined(i, i + 1):
                english[i] = True

    lang = ["id"] * len(tokens)
    for n, i in enumerate(words):
        if english[n]:
            lang[i] = "en"
    # spaces, numbers and punctuation go with the words before them
    last = "id"
    for n, t in enumerate(tokens):
        if n in words:
            last = lang[n]
        else:
            lang[n] = last
    if words and words[0] > 0:  # anything before the first word goes with it
        lang[: words[0]] = [lang[words[0]]] * words[0]

    parts: list[tuple[str, str]] = []
    for code, t in zip(lang, tokens):
        if parts and parts[-1][0] == code:
            parts[-1] = (code, parts[-1][1] + t)
        else:
            parts.append((code, t))
    return [(code, text.strip()) for code, text in parts if text.strip()]
