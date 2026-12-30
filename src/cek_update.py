"""Cek apakah playbook SATUSEHAT sudah berubah sejak crawl terakhir.

  python src/cek_update.py            # cek dan tulis docs/versi-modul.json
  python src/cek_update.py --dry      # cek saja, tidak menulis

Yang dibandingkan per modul: tanggal "Terakhir disunting", versi teratas di
tabel Riwayat Perubahan, dan jumlah blok halaman (untuk menangkap suntingan
senyap yang tidak menambah entri riwayat).
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crawl.fetch_pages import BASE, get, extract, riwayat, index_slugs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda f: os.path.join(ROOT, "data", f)
DOCS = lambda f: os.path.join(ROOT, "docs", f)

# modul yang datanya dikurasi manual: versi playbook yang jadi dasar kurasi
KURASI = {"rme-rawat-jalan": "v6.3", "anc": "v2.5", "hiv": "v1.0 (PDF)"}
SHORT = json.loads(os.environ.get("SHORT_JSON", "{}")) or None

def basis():
    """Keadaan terakhir yang sudah masuk dataset, dari hasil crawl tersimpan."""
    for f in sorted(os.listdir(D("")), reverse=True):
        if f.startswith("satusehat_playbook_raw_") and f.endswith(".json"):
            raw = json.load(open(D(f)))
            out = {}
            for url, p in raw["pages"].items():
                slug = url.rstrip("/").split("/")[-1]
                out[slug] = {"disunting": p.get("edited", ""), "blok": len(p["blocks"]),
                             "versi": (riwayat(p)[0]["versi"] if riwayat(p) else "")}
            return f, raw.get("crawled", "")[:10], out
    return None, "", {}

def cek():
    src_file, crawled, lama = basis()
    slugs = list(dict.fromkeys(index_slugs()))
    hasil, berubah, baru = [], [], []
    for s in slugs:
        try:
            p = extract(get(BASE + s + "/"))
        except Exception as e:
            hasil.append({"slug": s, "galat": str(e)[:120]}); continue
        rw = riwayat(p)
        kini = {"slug": s, "judul": p["title"], "url": BASE + s + "/",
                "disunting": p["edited"], "blok": len(p["blocks"]),
                "versi": rw[0]["versi"] if rw else "",
                "versi_tanggal": rw[0]["tanggal"] if rw else "",
                "versi_perubahan": (rw[0]["perubahan"][:600] if rw else "")}
        old = lama.get(s)
        if not old:
            kini["status"] = "baru"; baru.append(s)
        elif (old["disunting"] != kini["disunting"] or old["versi"] != kini["versi"]
              or old["blok"] != kini["blok"]):
            kini["status"] = "berubah"
            kini["data_kita"] = {"disunting": old["disunting"], "versi": old["versi"], "blok": old["blok"]}
            berubah.append(s)
        else:
            kini["status"] = "terkini"
        if s in KURASI:
            kini["kurasi_manual"] = KURASI[s]
            dasar = KURASI[s].split(" ")[0].lower()
            if kini["versi"] and kini["versi"].lower() != dasar:
                kini["status"] = "tertinggal"
                berubah.append(s)
        hasil.append(kini)
        print(f"  {kini['status']:11s} {s:28s} {kini.get('versi',''):7s} {kini['disunting']}", flush=True)
    return {"dicek_pada": time.strftime("%Y-%m-%d"), "crawl_dataset": crawled,
            "sumber_pembanding": src_file, "modul": hasil,
            "ringkas": {"total": len(hasil), "berubah": len(set(berubah)), "baru": len(baru),
                        "terkini": sum(1 for h in hasil if h.get("status") == "terkini")}}

if __name__ == "__main__":
    out = cek()
    r = out["ringkas"]
    print(f"\n{r['total']} modul: {r['terkini']} terkini, {r['berubah']} berubah/tertinggal, {r['baru']} baru")
    if "--dry" not in sys.argv:
        json.dump(out, open(DOCS("versi-modul.json"), "w"), ensure_ascii=False, indent=1)
        print("->", DOCS("versi-modul.json"))
