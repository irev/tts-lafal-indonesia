import json, re, sys; sys.stdout.reconfigure(encoding="utf-8")
from pathlib import Path
AKAR = Path(__file__).resolve().parent; M = AKAR / "sumber"; A = json.loads((M / "angka.json").read_text(encoding="utf-8")); CSS = (M / "gaya.css").read_text(encoding="utf-8")
k = lambda x, d=1: f"{x:.{d}f}".replace(".", ",").replace("-", "−")
U, S, C = A["uji-b"], A["setel-b"], A["uji-a"]
NAMA = {"diana+potong": "Kitten, Diana", "grace+potong": "Kitten, Grace", "serena+potong": "Kitten, Serena", "eleanor+potong": "Kitten, Eleanor", "otis+potong": "Kitten, Otis (pria)", "eleanor": "Kitten, Eleanor, desis tidak dipotong",
 "kokoro-bm_daniel+potong": "Kokoro, Daniel (pria)", "kokoro-bm_george+potong": "Kokoro, George (pria)", "kokoro-am_adam+potong": "Kokoro, Adam (pria)", "kokoro-af_jessica+potong": "Kokoro, Jessica", "kokoro-af_heart+potong": "Kokoro, Heart"}
NAMA |= {v.replace("+potong", "+halus"): n for v, n in list(NAMA.items()) if "+potong" in v}
NAMA |= {"diana+halus+laju90": "Kitten, Diana, tempo 0,9", "diana+laju90": "Kitten, Diana, tempo 0,9, desis asli", "grace": "Kitten, Grace, desis asli", "eleanor": "Kitten, Eleanor, desis asli", "piper-id": "<i>Pembanding: suara Piper Indonesia</i>"}
ND = {v + "+akhir": NAMA[v] for v in ("eleanor+halus", "grace+halus", "serena+halus", "otis+halus", "kokoro-am_adam+halus", "kokoro-af_jessica+halus", "kokoro-bm_george+halus")} | {"eleanor+halus": "Kitten, Eleanor, akhir kata asli", "grace+halus": "Kitten, Grace, akhir kata asli", "diana+halus+akhir+laju90": "Kitten, Diana, tempo 0,9", "kokoro-bm_george+halus+akhir+laju108": "Kokoro, George (pria), tempo 1,08", "kokoro-bm_george+halus+akhir+laju115": "Kokoro, George (pria), tempo 1,15"}
N4 = "halus+jc+aman4_10_22+akhir2"
NE = {f"eleanor+{N4}": "Kitten, Eleanor", f"grace+{N4}": "Kitten, Grace", f"serena+{N4}": "Kitten, Serena", f"otis+{N4}": "Kitten, Otis (pria)", f"diana+{N4}+laju90": "Kitten, Diana, tempo 0,9", f"grace+{N4}+es100-0": "Kitten, Grace, gaya Spanyol untuk r", "eleanor+halus+akhir2": "Kitten, Eleanor, j dan c asli", "grace+halus+akhir2": "Kitten, Grace, j dan c asli",
 f"kokoro-bm_george+{N4}+laju108": "Kokoro, George (pria), tempo 1,08", f"kokoro-bm_daniel+{N4}": "Kokoro, Daniel (pria)", f"kokoro-af_jessica+{N4}": "Kokoro, Jessica", "piper-id": NAMA["piper-id"]}
NF = {"grace+halus+akhir2+es100-0": "Kitten, Grace, gaya Spanyol untuk r", "grace+halus+akhir2": "Kitten, Grace", f"eleanor+{N4}": "Kitten, Eleanor, j dan c diperbaiki", "diana+halus+akhir2+laju90": "Kitten, Diana, tempo 0,9", "diana+halus+aman4_10_22+akhir2+laju90": "Kitten, Diana, tempo 0,9, awal kalimat dilindungi", f"serena+{N4}": "Kitten, Serena, j dan c diperbaiki", "serena+halus+akhir2": "Kitten, Serena", f"otis+{N4}": "Kitten, Otis (pria), j dan c diperbaiki", "otis+halus+akhir2": "Kitten, Otis (pria)", "piper-id": NAMA["piper-id"]}
def rows(T, names):
    return "".join(f"<tr><td>{names[v]}</td><td class=n>{k(x['cer'][0])}%</td><td class=n>{k(x['cer'][1])}–{k(x['cer'][2])}</td><td class=n>{k(x['id'])}%</td><td class=n>{k(x['mix'])}%</td><td class=n>{x['tepat']:.0f}%</td></tr>" for v, x in sorted(T.items(), key=lambda a: a[1]["cer"][0]) if v in names)
HEAD = "<thead><tr><th>Suara</th><th class=n>CER</th><th class=n>Rentang 95%</th><th class=n>Indonesia murni</th><th class=n>Campuran</th><th class=n>Tertulis tepat</th></tr></thead>"
XE = A["uji-e"]; XF = A["uji-f"]; kok = {v[7:]: x["cer"][0] for v, x in S.items() if v.startswith("kokoro") and "~" not in v}
F = dict(uji=rows(U, NAMA), u100=rows(C, {"otomatis": "Kitten Eleanor, bahasa dideteksi otomatis", "tangan": "Kitten Eleanor, bahasa ditandai tangan"}), ujic=rows(A["uji-c"], NAMA), ujid=rows(A["uji-d"], NAMA | ND), ujie=rows(XE, NE), ujif=rows(XF, NF), HEAD=HEAD,
 diana=k(U["diana+potong"]["cer"][0]), dci=f"{k(U['diana+potong']['cer'][1])}–{k(U['diana+potong']['cer'][2])}",
 **{n: "%s (rentang %s sampai %s)" % tuple(k(x) for x in A["beda"][m]) for n, m in (("b_diana", "uji-c: diana+halus+laju90 - diana+laju90"), ("b_grace", "uji-c: grace+halus - grace"), ("b_el", "uji-c: eleanor+halus - eleanor"), ("b_gp", "uji-c: grace+halus - piper-id"), ("d_el", "uji-d: eleanor+halus+akhir - eleanor+halus"), ("d_gr", "uji-d: grace+halus+akhir - grace+halus"), ("d_108", "uji-d: kokoro-bm_george+halus+akhir+laju108 - kokoro-bm_george+halus+akhir"), ("d_115", "uji-d: kokoro-bm_george+halus+akhir+laju115 - kokoro-bm_george+halus+akhir"), ("d_ep", "uji-d: eleanor+halus+akhir - piper-id"), ("d_gp", "uji-d: grace+halus+akhir - piper-id"))},
 grace=k(A["uji-c"]["grace+halus"]["cer"][0]), gci="%s–%s" % tuple(k(x) for x in A["uji-c"]["grace+halus"]["cer"][1:]), pid=k(A["uji-c"]["piper-id"]["cer"][0]), george3=k(A["uji-c"]["kokoro-bm_george+halus"]["cer"][0]),
 **{f"D_{n}": k(A["uji-d"][v]["cer"][0]) for n, v in (("el", "eleanor+halus+akhir"), ("gr", "grace+halus+akhir"), ("ge", "kokoro-bm_george+halus+akhir+laju108"), ("pi", "piper-id"), ("el2", "eleanor+halus+akhir2"), ("gr2", "grace+halus+akhir2"), ("se", "serena+halus+akhir"), ("se2", "serena+halus+akhir2"))},
 D_eci="%s–%s" % tuple(k(x) for x in A["uji-d"]["eleanor+halus+akhir"]["cer"][1:]),
 o=k(C["otomatis"]["cer"][0]),
 **{f"E_{n}": k(XE[v]["cer"][0]) for n, v in (("el", f"eleanor+{N4}"), ("el0", "eleanor+halus+akhir2"), ("gr", f"grace+{N4}"), ("gr0", "grace+halus+akhir2"), ("pi", "piper-id"), ("ge", f"kokoro-bm_george+{N4}+laju108"), ("se", f"serena+{N4}"), ("ot", f"otis+{N4}"))},
 F_gr=k(XF["grace+halus+akhir2+es100-0"]["cer"][0]), F_gr0=k(XF["grace+halus+akhir2"]["cer"][0]), F_pi=k(XF["piper-id"]["cer"][0]), F_el=k(XF[f"eleanor+{N4}"]["cer"][0]), F_grid=k(XF["grace+halus+akhir2+es100-0"]["id"]), F_piid=k(XF["piper-id"]["id"]),
 **{n: "%s (rentang %s sampai %s)" % tuple(k(x) for x in A[s][f"uji-f: {m}"]) for n, s, m in (("f_es", "beda", "grace+halus+akhir2+es100-0 - grace+halus+akhir2"), ("f_gp", "beda", "grace+halus+akhir2+es100-0 - piper-id"), ("f_gpm", "murni", "grace+halus+akhir2+es100-0 - piper-id"), ("f_di", "beda", "diana+halus+aman4_10_22+akhir2+laju90 - diana+halus+akhir2+laju90"), ("f_se", "beda", f"serena+{N4} - serena+halus+akhir2"), ("f_ot", "beda", f"otis+{N4} - otis+halus+akhir2"))},
 E_se11=k(A["tanpa11"][f"serena+{N4}"]), E_ot11=k(A["tanpa11"][f"otis+{N4}"]), E_elid=k(XE[f"eleanor+{N4}"]["id"]), E_piid=k(XE["piper-id"]["id"]),
 **{n: "%s (rentang %s sampai %s)" % tuple(k(x) for x in A[s][f"uji-e: {m}"]) for n, s, m in (("e_el", "beda", f"eleanor+{N4} - eleanor+halus+akhir2"), ("e_gr", "beda", f"grace+{N4} - grace+halus+akhir2"), ("e_es", "beda", f"grace+{N4}+es100-0 - grace+{N4}"), ("e_ep", "beda", f"eleanor+{N4} - piper-id"), ("e_epm", "murni", f"eleanor+{N4} - piper-id"))},
 nk=len(kok), kmin=k(min(kok.values())), kmax=k(max(kok.values())), george1=k(kok["bm_george"]), george2=k(U["kokoro-bm_george+potong"]["cer"][0]), heart1=k(kok["af_heart"]), heart2=k(U["kokoro-af_heart+potong"]["cer"][0]),
 potong="".join(f"<tr><td>{n}</td><td class=n>{t} ms</td><td class=n>{p} ms</td><td class=n>{q} ms</td><td class=n>{k(S[a]['cer'][0])}%</td><td class=n>{k(S[b]['cer'][0])}%</td></tr>" for n, t, p, q, a, b in [("Eleanor", 52, 42, 56, "dasar", "eleanor+potong"), ("Serena", 42, 33, 44, "suara-serena", "serena+potong"), ("Grace", 42, 33, 45, "suara-grace", "grace+potong"), ("Diana", 35, 22, 35, "suara-diana", "diana+potong"), ("Otis", 26, 3, 36, "suara-otis", "otis+potong")]))
B = json.loads((AKAR.parent / "data/hasil/penilaian.json").read_text(encoding="utf-8")); J = {b["id"]: b["jawaban"] for b in B}
for b in B:
    for x in b["klip"]: x["berkas"] = x["versi"]
rated = [(b, J[b["id"]]) for b in B if b["jenis"] == "suara" and J.get(b["id"], {}).get("kejelasan")]; LIMA = ["kejelasan", "kealamian", "indonesia", "inggris", "campuran"]
rated.sort(key=lambda x: (-sum(int(x[1].get(f, 0)) for f in LIMA)))
nm = lambda v: NAMA[v]
F["nilai"] = "".join("<tr><td>" + nm(b["suara"]) + "</td>" + "".join(f"<td class=n>{a.get(f, '–')}</td>" for f in LIMA) + f"<td>{a.get('tempo', '–')}</td><td>{a.get('desis', '–')}</td><td>{a.get('pakai', '–')}</td><td>{a.get('janggal', '–') or '–'}</td></tr>" for b, a in rated)
sisa = [nm(b["suara"]) for b in B if b["jenis"] == "suara" and not J.get(b["id"], {}).get("kejelasan")]
fav = next((b for b in B if b["judul"] == J.get("akhir", {}).get("favorit")), None); F["favorit"] = J.get("favorit-2", {}).get("favorit") or (nm(fav["suara"]) if fav else "belum diisi")
W2 = [(b, J.get(b["id"], {})) for b in B if b["jenis"] == "halus"]; pick = [("sama" if a.get("pilihan") == "Sama saja" else b["klip"]["AB".index(a["pilihan"])]["berkas"].rsplit("-", 1)[1][:-4]) for b, a in W2 if a.get("pilihan")]
F |= {"h_menang": pick.count("halus"), "h_kalah": pick.count("potong"), "h_sama": pick.count("sama"), "h_hilang": sum(a.get("desis") == "Sudah hilang" for _, a in W2), "h_sedikit": sum(a.get("desis") == "Sedikit" for _, a in W2)}
def pilih(jenis):
    o = []
    for b in B:
        a = J.get(b["id"], {})
        if b["jenis"] == jenis and a.get("pilihan"): o.append("sama" if a["pilihan"] == "Sama saja" else b["klip"]["ABC".index(a["pilihan"])]["berkas"].split("/")[2])
    return o
KA, GE = pilih("kakhir"), pilih("tempo3"); F |= {"ka_menang": sum("akhir2" in x for x in KA), "ka_sama": KA.count("sama"), "ka_kalah": sum(x != "sama" and "akhir2" not in x for x in KA), "ka_ya": sum(J.get(b["id"], {}).get("kejelasan") == "Ya" for b in B if b["jenis"] == "kakhir"), "ge_108": sum("laju108" in x for x in GE)}
F["kedua"] = J.get("favorit-2", {}).get("kedua") or "belum diisi"
F["sisa"] = "Semua suara sudah dinilai." if not sisa else "Penilaian ini belum lengkap. Yang belum dinilai: " + "; ".join(sisa) + "."
for name, title in (("makalah", "Mendekatkan lafal suara Inggris ke bahasa Indonesia tanpa melatih ulang model"), ("teknis", "Dokumen teknis"), ("ringkasan", "Ringkasan penelitian"), ("protokol", "Protokol uji pendengar"), ("lisensi", "Lisensi dan atribusi"), ("lampiran", "Lampiran data")):
    body = (M / f"{name}.isi.html").read_text(encoding="utf-8"); body = re.sub(r"\[\[(\w+)\]\]", lambda m: str(F[m[1]]), body)
    (M / f"{name}.html").write_text(f'<!doctype html><html lang="id"><head><meta charset="utf-8"><title>{title}</title><style>{CSS}</style></head><body>{body}</body></html>', encoding="utf-8")
print("6 dokumen HTML dibuat di makalah/sumber; lanjutkan dengan cetak.ps1")
