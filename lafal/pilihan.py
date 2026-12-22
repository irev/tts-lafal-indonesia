"""Kode versi penyesuaian bunyi, misalnya eleanor+halus+akhir2+laju90."""
import re

def pilihan(kode):
    """'eleanor+halus+akhir2+laju90' -> (nama suara, argumen untuk Voice.say)."""
    who, *opt = kode.split("+"); a = {"final": 2 if "akhir2" in opt else "akhir" in opt}
    for o in opt:
        if o.startswith("potong"): a["keep"] = int(o[6:] or 14)
        elif o.startswith("halus"): a["soft"] = float(o[5:] or 0)
        elif o.startswith("laju"): a["speed"] = int(o[4:]) / 100
        elif o.startswith("jc"): a["jc"] = float(o[2:] or 0)
        elif o.startswith("aman"): a["safe"] = tuple(float(z) for z in o[4:].split("_"))
        elif re.fullmatch(r"(es|it|ru)\d+-\d+", o): x, y = o[2:].split("-"); a["mix"] = {o[:2]: (int(x) / 100, int(y) / 100)}
        elif o not in ("akhir", "akhir2"): raise SystemExit(f"pilihan tidak dikenal: {o}")
    return who, a
