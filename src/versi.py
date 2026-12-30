"""Penandaan versi variabel: apa yang baru, apa yang hilang dari playbook.

Dipanggil model.py tepat setelah id variabel diberikan. Fungsinya:

* membandingkan kumpulan variabel sekarang dengan snapshot sebelumnya
  (data/riwayat-variabel.json, dibangun dari dataset terstruktur terdahulu);
* variabel yang hilang dari situs SATUSEHAT **tidak dibuang**: isinya
  dikembalikan ke dalam dataset dan ditandai `hilang_sejak`, supaya versi
  lamanya tetap bisa dibaca;
* variabel yang baru muncul ditandai `baru_sejak`.

Riwayatnya kumulatif: sekali sebuah variabel tercatat, tanggal kemunculan
pertamanya tidak pernah berubah.
"""
import json, os, re

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_D = lambda f: os.path.join(_ROOT, "data", f)
RIWAYAT = _D("riwayat-variabel.json")

# daftar pilihan milik variabel arsip, diisi oleh terapkan()
DAFTAR_ARSIP = {}

def key(title, var, res):
    """Kunci stabil sebuah variabel: use case + nama + resource."""
    n = re.sub(r"[^a-z0-9]+", " ", (var or "").lower()).strip()
    r = re.sub(r"[^a-z0-9+]+", "", (res or "").lower())
    return f"{title}|{n}|{r}"

def _load():
    if os.path.exists(RIWAYAT):
        return json.load(open(RIWAYAT))
    return {"dibuat": None, "snapshot": [], "variabel": {}}

def terapkan(ALL, tanggal, versi_modul=None):
    """Tandai ALL dengan versi, hidupkan lagi variabel yang hilang.

    Mengembalikan (ALL_baru, ringkasan).
    """
    H = _load()
    V = H.setdefault("variabel", {})
    versi_modul = versi_modul or {}
    sekarang = {}
    for v in ALL:
        if v.get("syn"):
            continue
        sekarang[key(v["title"], v["var"], v["res"])] = v

    baru, hilang, hidup_lagi = [], [], []
    for k, v in sekarang.items():
        rec = V.get(k)
        if rec is None:
            # Pada pembuatan riwayat pertama kali, semua variabel yang sudah ada
            # dianggap "sejak awal" supaya tidak semuanya terlihat baru.
            V[k] = {"id": v["id"], "use_case": v["title"], "var": v["var"], "res": v["res"],
                    "ada_sejak": tanggal if H["snapshot"] else "awal",
                    "terlihat": tanggal, "hilang_sejak": None}
            if H["snapshot"]:
                v["baru_sejak"] = tanggal
                baru.append(v)
        else:
            if rec.get("hilang_sejak"):
                rec["hilang_sejak"] = None
                v["kembali_sejak"] = tanggal
                hidup_lagi.append(v)
            rec["terlihat"] = tanggal
            rec["id"] = v["id"]
            if rec.get("ada_sejak") and rec["ada_sejak"] != "awal":
                v["baru_sejak"] = rec["ada_sejak"]

    # variabel yang dulu ada, sekarang tidak ditemukan lagi
    for k, rec in V.items():
        if k in sekarang or rec.get("terlihat") == tanggal:
            continue
        simpan = rec.get("isi")
        if not simpan:
            continue
        if not rec.get("hilang_sejak"):
            rec["hilang_sejak"] = tanggal
        g = dict(simpan)
        # id lamanya bisa bentrok dengan variabel baru di use case yang sama,
        # jadi arsip memakai akhiran -A supaya tautan tetap unik
        g["id"] = str(g.get("id", "")) + "-A"
        g["hilang_sejak"] = rec["hilang_sejak"]
        g["id_lama"] = simpan.get("id")
        g["cat"] = (("Variabel ini ada pada playbook versi sebelumnya (terakhir terlihat "
                     + str(rec.get("terlihat", "?")) + ") tetapi tidak lagi ditemukan di situs SATUSEHAT. "
                     "Isinya dipertahankan di sini sebagai arsip. ") + (g.get("cat") or "")).strip()
        g["el"] = [tuple(e) for e in g.get("el", [])]
        ALL.append(g)
        hilang.append(g)

    # simpan isi variabel sekarang supaya bisa dibangkitkan lagi kalau hilang
    for k, v in sekarang.items():
        V[k]["isi"] = {kk: v[kk] for kk in ("id", "title", "tahap", "kel", "var", "res",
                                            "cat", "frek", "auto") if kk in v}
        V[k]["isi"]["el"] = [list(e) for e in v["el"]]

    # daftar pilihan yang masih dirujuk variabel arsip ikut dipertahankan
    dipakai = set()
    for g in hilang:
        for e in g.get("el", []):
            if len(e) > 3 and e[3]:
                dipakai.add(e[3])
    DAFTAR_ARSIP.clear()
    for k in dipakai:
        d = (H.get("daftar") or {}).get(k)
        if d: DAFTAR_ARSIP[k] = d

    H["snapshot"] = [s for s in H["snapshot"] if s.get("tanggal") != tanggal]
    H["snapshot"].append({"tanggal": tanggal, "variabel": len(sekarang),
                          "baru": len(baru), "hilang": len(hilang)})
    H["snapshot"].sort(key=lambda s: s["tanggal"])
    H["dibuat"] = H.get("dibuat") or tanggal
    H["versi_modul"] = versi_modul or H.get("versi_modul", {})
    json.dump(H, open(RIWAYAT, "w"), ensure_ascii=False)
    return ALL, {"baru": len(baru), "hilang": len(hilang), "kembali": len(hidup_lagi),
                 "total": len(sekarang), "snapshot": H["snapshot"]}
