#!/usr/bin/env python3
"""slidi_harvest.py: find sources on the open web, take their figures, keep the ledger.

The deck's figures should come from published sources, and published sources are
beyond arXiv. This searches the open web, downloads what it finds, runs the
phased extractor over it, records provenance, and deletes the source file.

  search   -> a ranked list of candidate URLs (PDF and image)
  fetch    -> download, hash, record in the ledger
  reap     -> extract figures, then delete the downloaded PDF
  ledger   -> append-only JSONL of everything ever downloaded

Search backends, in order of preference, none of which needs an API key:

  1. DuckDuckGo HTML endpoint      general web and filetype:pdf
  2. Bing HTML endpoint            fallback when DDG rate-limits
  3. openalex.org REST             scholarly works with open-access PDF links
  4. arxiv.org REST                preprints
  5. Wikimedia Commons REST        freely licensed images and diagrams

Everything downloaded is recorded before it is used and deleted after, so the
ledger is the record of what the deck was built from even though the sources are
no longer on disk.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.parse as up
from datetime import datetime, timezone
from pathlib import Path

import requests

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/122 Safari/537.36")
HEADERS = {"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"}

ROOT = Path(os.environ.get("SLIDI_ROOT", Path.home() / "Slidi"))
LEDGER = ROOT / "ledger" / "downloads.jsonl"
CORPUS = ROOT / "corpus"


# --------------------------------------------------------------------------- #
#  ledger
# --------------------------------------------------------------------------- #

def ledger_append(rec: dict) -> None:
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    rec = dict(rec)
    rec.setdefault("when", datetime.now(timezone.utc).isoformat(timespec="seconds"))
    with LEDGER.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


def ledger_seen() -> set[str]:
    if not LEDGER.exists():
        return set()
    out = set()
    for line in LEDGER.read_text(encoding="utf-8").splitlines():
        try:
            out.add(json.loads(line).get("url", ""))
        except Exception:
            continue
    return out


# --------------------------------------------------------------------------- #
#  search backends
# --------------------------------------------------------------------------- #

def _get(url: str, **kw):
    kw.setdefault("headers", HEADERS)
    kw.setdefault("timeout", 25)
    return requests.get(url, **kw)


def search_ddg(query: str, limit: int = 20) -> list[dict]:
    """DuckDuckGo's HTML endpoint. No key, no JS, stable enough."""
    out = []
    try:
        r = _get("https://html.duckduckgo.com/html/",
                 params={"q": query}, timeout=25)
        if r.status_code != 200:
            return out
        # result links arrive percent-encoded inside a redirect wrapper
        for m in re.finditer(r'href="(//duckduckgo\.com/l/\?uddg=[^"]+)"', r.text):
            raw = up.unquote(m.group(1))
            mm = re.search(r"uddg=([^&]+)", raw)
            if not mm:
                continue
            u = up.unquote(mm.group(1))
            if u.startswith("http") and u not in [o["url"] for o in out]:
                out.append({"url": u, "via": "ddg"})
            if len(out) >= limit:
                break
        if not out:  # newer markup emits plain hrefs
            for m in re.finditer(r'class="result__a"[^>]*href="(http[^"]+)"', r.text):
                out.append({"url": m.group(1), "via": "ddg"})
                if len(out) >= limit:
                    break
    except Exception:
        pass
    return out


def search_bing(query: str, limit: int = 20) -> list[dict]:
    out = []
    try:
        r = _get("https://www.bing.com/search", params={"q": query, "count": limit})
        if r.status_code != 200:
            return out
        for m in re.finditer(r'<h2><a href="(http[^"]+)"', r.text):
            u = m.group(1)
            if u not in [o["url"] for o in out]:
                out.append({"url": u, "via": "bing"})
            if len(out) >= limit:
                break
    except Exception:
        pass
    return out


def search_openalex(query: str, limit: int = 15) -> list[dict]:
    """Scholarly works with an open-access PDF location."""
    out = []
    try:
        r = _get("https://api.openalex.org/works",
                 params={"search": query, "per-page": limit,
                         "filter": "has_fulltext:true,open_access.is_oa:true"})
        for w in r.json().get("results", []):
            loc = (w.get("best_oa_location") or {})
            u = loc.get("pdf_url") or loc.get("landing_page_url")
            if u:
                out.append({"url": u, "via": "openalex",
                            "title": (w.get("title") or "")[:180],
                            "year": w.get("publication_year")})
    except Exception:
        pass
    return out


def search_arxiv(query: str, limit: int = 15) -> list[dict]:
    out = []
    try:
        r = _get("http://export.arxiv.org/api/query",
                 params={"search_query": f"all:{query}", "max_results": limit})
        for m in re.finditer(r"<id>(http://arxiv\.org/abs/([^<]+))</id>", r.text):
            aid = m.group(2)
            out.append({"url": f"https://arxiv.org/pdf/{aid}",
                        "via": "arxiv", "title": aid})
    except Exception:
        pass
    return out


def search_commons(query: str, limit: int = 20) -> list[dict]:
    """Wikimedia Commons: freely licensed images, with the licence recorded."""
    out = []
    try:
        r = _get("https://commons.wikimedia.org/w/api.php",
                 params={"action": "query", "format": "json",
                         "generator": "search", "gsrnamespace": 6,
                         "gsrsearch": query, "gsrlimit": limit,
                         "prop": "imageinfo", "iiprop": "url|extmetadata"})
        for page in (r.json().get("query", {}).get("pages", {}) or {}).values():
            info = (page.get("imageinfo") or [{}])[0]
            u = info.get("url")
            if not u:
                continue
            meta = info.get("extmetadata", {})
            out.append({"url": u, "via": "commons",
                        "title": page.get("title", ""),
                        "licence": (meta.get("LicenseShortName", {}) or {}).get("value", ""),
                        "artist": re.sub(r"<[^>]+>", "",
                                         (meta.get("Artist", {}) or {}).get("value", ""))[:120]})
    except Exception:
        pass
    return out


def find_pdfs(query: str, limit: int = 12) -> list[dict]:
    """PDF candidates across every backend, deduplicated, PDFs first."""
    cands: list[dict] = []
    cands += search_openalex(query, limit)
    cands += search_arxiv(query, limit)
    cands += search_ddg(f"{query} filetype:pdf", limit)
    if len(cands) < 4:
        cands += search_bing(f"{query} filetype:pdf", limit)

    seen, out = set(), []
    for c in cands:
        u = c["url"].split("#")[0]
        if u in seen:
            continue
        seen.add(u)
        c["is_pdf"] = u.lower().endswith(".pdf") or "/pdf/" in u.lower()
        out.append(c)
    out.sort(key=lambda c: (not c["is_pdf"],))
    return out[:limit]


# --------------------------------------------------------------------------- #
#  fetch
# --------------------------------------------------------------------------- #

def fetch(url: str, dest: Path, want: str = "pdf") -> dict | None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        r = _get(url, stream=True, timeout=60)
        if r.status_code != 200:
            return None
        ct = r.headers.get("content-type", "").lower()
        if want == "pdf" and "pdf" not in ct and not url.lower().endswith(".pdf"):
            return None
        if want == "image" and not ct.startswith("image/"):
            return None

        h = hashlib.sha256()
        size = 0
        with dest.open("wb") as fh:
            for chunk in r.iter_content(1 << 15):
                if not chunk:
                    continue
                size += len(chunk)
                if size > 120 << 20:              # 120 MB ceiling
                    fh.close()
                    dest.unlink(missing_ok=True)
                    return None
                h.update(chunk)
                fh.write(chunk)

        if want == "pdf" and dest.read_bytes()[:5] != b"%PDF-":
            dest.unlink(missing_ok=True)
            return None

        return {"url": url, "path": str(dest), "bytes": size,
                "sha256": h.hexdigest(), "content_type": ct}
    except Exception:
        dest.unlink(missing_ok=True)
        return None


# --------------------------------------------------------------------------- #
#  reap: extract then delete
# --------------------------------------------------------------------------- #

def reap(pdf: Path, figs: Path, dpi: int, keep_pdf: bool,
         slide_body_px: float, display_w_px: float) -> dict:
    figs.mkdir(parents=True, exist_ok=True)
    before = {p.name for p in figs.glob("*.png")}
    cmd = [sys.executable, str(Path(__file__).with_name("slidi_extract.py")),
           str(pdf), "-o", str(figs), "--dpi", str(dpi),
           "--slide-body-px", str(slide_body_px),
           "--display-width-px", str(display_w_px)]
    try:
        subprocess.run(cmd, check=False, capture_output=True, timeout=900)
    except subprocess.TimeoutExpired:
        pass
    after = {p.name for p in figs.glob("*.png")}
    new = sorted(after - before)
    if not keep_pdf:
        pdf.unlink(missing_ok=True)
    return {"figures": new, "n_figures": len(new), "pdf_deleted": not keep_pdf}


# --------------------------------------------------------------------------- #

def harvest(queries: list[str], figs: Path, per_query: int, dpi: int,
            keep_pdf: bool, slide_body_px: float, display_w_px: float) -> None:
    seen = ledger_seen()
    tmp = CORPUS / "_tmp"
    tmp.mkdir(parents=True, exist_ok=True)

    for q in queries:
        print(f"\n=== {q}")
        cands = find_pdfs(q, per_query * 3)
        got = 0
        for c in cands:
            if got >= per_query:
                break
            if c["url"] in seen:
                continue
            name = re.sub(r"[^a-zA-Z0-9._-]", "_", c["url"].split("/")[-1])[:80]
            if not name.lower().endswith(".pdf"):
                name += ".pdf"
            dest = tmp / name
            meta = fetch(c["url"], dest, "pdf")
            if not meta:
                continue
            seen.add(c["url"])
            r = reap(dest, figs, dpi, keep_pdf, slide_body_px, display_w_px)
            ledger_append({**meta, "query": q, "via": c.get("via"),
                           "title": c.get("title"), **r})
            got += 1
            print(f"  {c.get('via','?'):9} {r['n_figures']:3} figs  "
                  f"{meta['bytes']//1024:6} kB  {c['url'][:78]}")
            time.sleep(1.2)                       # be a polite client
    shutil.rmtree(tmp, ignore_errors=True)


def harvest_images(queries: list[str], dest: Path, per_query: int) -> None:
    """Freely licensed images from Wikimedia Commons, licence recorded."""
    dest.mkdir(parents=True, exist_ok=True)
    seen = ledger_seen()
    for q in queries:
        print(f"\n=== image: {q}")
        for c in search_commons(q, per_query * 2)[: per_query * 2]:
            if c["url"] in seen:
                continue
            ext = Path(up.urlparse(c["url"]).path).suffix.lower() or ".jpg"
            if ext not in {".jpg", ".jpeg", ".png", ".svg", ".gif"}:
                continue
            name = re.sub(r"[^a-zA-Z0-9._-]", "_", c.get("title", "img"))[:70] + ext
            meta = fetch(c["url"], dest / name, "image")
            if not meta:
                continue
            seen.add(c["url"])
            ledger_append({**meta, "query": q, "via": "commons",
                           "title": c.get("title"), "licence": c.get("licence"),
                           "artist": c.get("artist")})
            print(f"  {c.get('licence','?')[:18]:20} {name[:56]}")
            time.sleep(0.6)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("queries", nargs="+")
    ap.add_argument("--figs", default=str(ROOT / "corpus" / "figs"))
    ap.add_argument("--images", action="store_true",
                    help="harvest freely licensed images instead of PDFs")
    ap.add_argument("--image-dir", default=str(ROOT / "assets" / "photos"))
    ap.add_argument("-n", "--per-query", type=int, default=3)
    ap.add_argument("--dpi", type=int, default=250)
    ap.add_argument("--keep-pdf", action="store_true")
    ap.add_argument("--slide-body-px", type=float, default=17.0)
    ap.add_argument("--display-width-px", type=float, default=480.0)
    a = ap.parse_args()

    if a.images:
        harvest_images(a.queries, Path(a.image_dir), a.per_query)
    else:
        harvest(a.queries, Path(a.figs), a.per_query, a.dpi, a.keep_pdf,
                a.slide_body_px, a.display_width_px)

    if LEDGER.exists():
        n = len(LEDGER.read_text().splitlines())
        print(f"\nledger: {n} entries -> {LEDGER}")


if __name__ == "__main__":
    main()
