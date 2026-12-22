"""Fonem untuk Kokoro. pakai: ekspor_fonem.py <berkas uji> ... -> keluaran/<nama>.fonem.json"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.stdout.reconfigure(encoding="utf-8")
import json
from lafal.jalur import KELUARAN, baris
from lafal.kitten import Voice, parse
v = Voice(); KELUARAN.mkdir(exist_ok=True)
for f in sys.argv[1:]:
    out = []
    for l in baris(f): t = parse(l)[0]; ipa, nat = v.phonemes(t); out.append({"text": t, "ipa": ipa, "native": nat, "jc": v.is_id})
    (KELUARAN / f"{Path(f).stem}.fonem.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8"); print(f, len(out))
