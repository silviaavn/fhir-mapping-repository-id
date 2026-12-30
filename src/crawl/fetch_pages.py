"""Unduh halaman playbook SATUSEHAT dan ubah jadi blok (h/p/li/table/img).

Format bloknya sama persis dengan hasil crawl sebelumnya, termasuk penanda
{csN}/{rsN} untuk colspan/rowspan, supaya bisa langsung dipakai parse.py.

  python src/crawl/fetch_pages.py                 # semua modul yang terdaftar
  python src/crawl/fetch_pages.py anc upd         # modul tertentu saja

Perlu domain satusehat.kemkes.go.id diizinkan di Settings > Capabilities.
"""
import json, os, re, sys, time, urllib.request
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = lambda f: os.path.join(ROOT, "data", f)
SITE = "https://satusehat.kemkes.go.id"
BASE = SITE + "/platform/docs/id/interoperability/"
LAMP = SITE + "/platform/docs/id/terminology/lampiran-terminologi/"
# beberapa modul memakai nama lain di halaman lampiran terminologi
LAMPMAP = {"rawat-inap-new": "rawat-inap-fase-2", "neonatus": "neonatus-prio",
           "stroke": "registrasi-stroke", "rme-rawat-jalan": "rme-rawat-jalan1"}

def get(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:
            if i == tries - 1:
                raise
            time.sleep(2 * (i + 1))

def _txt(el):
    return re.sub(r"[ \t]+", " ", el.get_text().replace("\u00a0", " ").strip())

BLOCKISH = {"div", "ul", "ol", "table", "dl", "section", "details", "aside", "blockquote"}

def _is_block(el):
    """Elemen yang isinya diproses sebagai blok tersendiri, bukan teks induknya."""
    if el.name not in BLOCKISH:
        return False
    return bool(el.find(["li", "table", "p", "h1", "h2", "h3", "h4", "h5", "h6"]))

def extract(html):
    """Blok dokumen, urut, dari <article>/<main>."""
    soup = BeautifulSoup(html, "lxml")
    main = soup.find("article") or soup.find("main") or soup.body
    blocks = []

    def one(n):
        tag = n.name.lower()
        if re.fullmatch(r"h[1-6]", tag):
            x = _txt(n)
            if x: blocks.append({"t": "h", "l": int(tag[1]), "x": x})
        elif tag == "p":
            x = _txt(n)
            if x: blocks.append({"t": "p", "x": x})
        elif tag == "li":
            # teks milik li sendiri; daftar/tabel bersarang diproses terpisah.
            # Asciidoctor membungkus sub-daftar dalam <div class="ulist">, jadi
            # yang dicari bukan hanya ul/ol langsung.
            nested = [c for c in n.find_all(recursive=False) if _is_block(c)]
            if nested:
                clone = BeautifulSoup(str(n), "lxml").find("li")
                for sub in [c for c in clone.find_all(recursive=False) if _is_block(c)]:
                    sub.decompose()
                x = _txt(clone)
            else:
                x = _txt(n)
            if x: blocks.append({"t": "li", "x": x})
            for sub in nested:
                one(sub)
        elif tag == "table":
            rows = []
            for tr in n.find_all("tr"):
                cells = []
                for c in tr.find_all(["td", "th"], recursive=False):
                    v = _txt(c)
                    cs, rs = int(c.get("colspan", 1) or 1), int(c.get("rowspan", 1) or 1)
                    if cs > 1: v = "{cs%d}%s" % (cs, v)
                    if rs > 1: v = "{rs%d}%s" % (rs, v)
                    cells.append(v)
                rows.append(cells)
            blocks.append({"t": "table", "rows": rows})
            for cell in n.find_all(["td", "th"]):
                for sub in cell.find_all(["ul", "ol", "table"], recursive=False):
                    one(sub)
        elif tag == "img":
            blocks.append({"t": "img", "x": n.get("src") or ""})
        elif tag == "iframe":
            blocks.append({"t": "iframe", "src": n.get("src") or ""})
        elif tag in ("script", "style", "nav"):
            return
        else:
            for c in n.find_all(recursive=False):
                one(c)

    for c in main.find_all(recursive=False):
        one(c)

    links = [a["href"] + "|" + _txt(a) for a in main.find_all("a", href=True)]
    iframes = [i.get("src") or "" for i in main.find_all("iframe")]
    edited = ""
    m = re.search(r"Terakhir disunting pada ([^\"<]{3,40})", html)
    if m: edited = m.group(1).strip()
    h1 = main.find("h1")
    title = _txt(h1).replace("Terakhir disunting pada " + edited, "").strip() if h1 else ""
    return dict(blocks=blocks, links=links, iframes=iframes, edited=edited, title=title)

def riwayat(page):
    """Baris versi dari tabel Riwayat Perubahan (versi, tanggal, deskripsi, PIC)."""
    for b in page["blocks"]:
        if b["t"] == "table" and b["rows"]:
            hdr = " ".join(str(c) for c in b["rows"][0]).lower()
            if "versi" in hdr and ("tanggal" in hdr or "pembaruan" in hdr or "rilis" in hdr):
                out = []
                for r in b["rows"][1:]:
                    if len(r) >= 2 and r[0].strip():
                        out.append({"versi": r[0].strip(), "tanggal": r[1].strip(),
                                    "perubahan": (r[2].strip() if len(r) > 2 else "")[:2000],
                                    "pic": (r[3].strip() if len(r) > 3 else "")})
                return out
    return []

def index_slugs():
    """Slug modul yang terdaftar di halaman indeks (urut tampil)."""
    soup = BeautifulSoup(get(BASE), "lxml")
    main = soup.find("article") or soup.find("main") or soup.body
    out = []
    for a in main.find_all("a", href=True):
        h = a["href"]
        if h.endswith("/") and "/" not in h[:-1] and h not in ("./", "../") and h not in out:
            out.append(h[:-1])
    return out

def crawl(slugs, lampiran=True):
    pages, lamp = {}, {}
    for s in slugs:
        url = BASE + s + "/"
        p = extract(get(url)); p["url"] = url; p["name"] = p["title"]
        pages[url] = p
        print(f"  {s:28s} blok={len(p['blocks']):5d} disunting={p['edited']}", flush=True)
        if lampiran:
            for alias in dict.fromkeys([s, LAMPMAP.get(s, s)]):
                lu = LAMP + alias + "/"
                if lu in lamp:
                    continue
                try:
                    h = get(lu, tries=1)
                except Exception:
                    continue
                if "Lampiran" in h and "Redirect Notice" not in h[:400]:
                    lp = extract(h); lp["url"] = lu; lp["linkText"] = lp["title"]
                    lamp[lu] = lp
                    print(f"    lampiran {alias}: {len([b for b in lp['blocks'] if b['t']=='table'])} tabel", flush=True)
    return pages, lamp

if __name__ == "__main__":
    slugs = sys.argv[1:] or index_slugs()
    print(f"{len(slugs)} modul")
    pages, lamp = crawl(slugs)
    out = DATA("crawl_baru.json")
    json.dump({"source": BASE, "crawled": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
               "pages": pages, "lampiran": lamp}, open(out, "w"), ensure_ascii=False)
    print("->", out, len(pages), "halaman,", len(lamp), "lampiran")
