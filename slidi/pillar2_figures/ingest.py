#!/usr/bin/env python3
"""Read the source manifest, fetch each source, and record it in the ledger.

sources.yaml names where to harvest from and, for each repository, two rights kept apart:
ingest, meaning download and index, and reuse, meaning embed a figure in a published deck.
This stage reads that manifest, turns one source into files on disk, pulls its figures with
extract.py, resolves its license, and appends one row to ledger/downloads.jsonl. The append
is the record of provenance: url, path, bytes, sha-256, license, and the figure filenames.

What runs today and what waits on a tool or the network:

    hashing, size, figure extraction, the ledger row     real, runs now, no network
    a web page to markdown                               clients.WebToMarkdown, Jina, stub
    a pdf to text markdown                               clients.PdfToMarkdown, MinerU, stub
    downloading a remote url                             _download, needs the network

`ingest_local` handles a source already on disk and runs end to end with no network, which
is how the selftest exercises the whole chain. `ingest_url` adds the fetch in front of it.

Licensing follows the manifest. A repository with a blanket license and reuse true stamps
that license on its items. A per_item repository needs the item's own license, since the
default license of an arXiv paper or a Wikimedia file does not grant reuse on its own. A
reuse:false repository is reference only, so its figures are indexed but never embedded.
The reuse decision itself is made later by policy.py from the license this stage records.
"""
from __future__ import annotations

import hashlib
import os
import sys

import ledger
import policy
from extract import extract_pdf, _sha256_file
from schema import slugify

try:
    import yaml
except ImportError:  # pragma: no cover
    print("needs PyYAML: pip install pyyaml", file=sys.stderr)
    raise SystemExit(2)

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SOURCES = os.path.join(HERE, "sources.yaml")
DEFAULT_FIG_ROOT = os.path.join(HERE, "work", "figures")


class Sources:
    """The parsed manifest, with the lookups ingest needs."""

    def __init__(self, path: str = DEFAULT_SOURCES):
        with open(path, encoding="utf-8") as f:
            self.doc = yaml.safe_load(f) or {}
        self.by_id = {r["id"]: r for r in self.doc.get("repositories", []) if "id" in r}

    def repo(self, repo_id: str) -> dict:
        if repo_id not in self.by_id:
            raise KeyError(f"no repository {repo_id!r} in the manifest")
        return self.by_id[repo_id]

    def ingestable(self) -> list:
        return [r for r in self.by_id.values() if r.get("ingest")]

    def priority_domains(self) -> list:
        return self.doc.get("priority_domains", [])


def resolve_license(repo: dict, item_license: str | None = None) -> str:
    """Decide the license string to record for one item from its repository policy.

    A blanket license with reuse true applies to every item. A per_item repository trusts
    the item's own license and falls back to unknown, which the gate reads as no reuse. A
    reuse:false repository records the item license if known, or all-rights-reserved, and
    either way the gate keeps it reference only."""
    reuse = repo.get("reuse")
    blanket = repo.get("license")
    if reuse is True and blanket:
        return blanket
    if reuse == "per_item":
        return item_license or "unknown"
    if reuse is False:
        return item_license or "all-rights-reserved"
    # reuse true without a blanket license, or anything unexpected, defers to the item.
    return item_license or blanket or "unknown"


def _figures_dir(source_sha256: str, title: str | None, root: str) -> str:
    stem = slugify(title or "") or source_sha256[:12]
    return os.path.join(root, f"{stem}-{source_sha256[:8]}")


def ingest_local(
    path: str,
    *,
    repo_id: str,
    sources: Sources | None = None,
    url: str | None = None,
    title: str | None = None,
    item_license: str | None = None,
    query: str = "",
    fig_root: str = DEFAULT_FIG_ROOT,
    ledger_path: str = ledger.DEFAULT_LEDGER,
    save_figures: bool = True,
) -> dict:
    """Ingest one file already on disk. Extracts its figures, resolves its license, and
    appends a ledger row. Returns a dict with the row and the extracted records. A source
    already in the ledger by sha-256 is not added twice, and its existing row is returned.
    """
    sources = sources or Sources()
    repo = sources.repo(repo_id)
    sha = _sha256_file(path)
    nbytes = os.path.getsize(path)

    existing = ledger.find_by_sha256(sha, ledger_path)
    if existing is not None:
        return {"row": existing, "records": [], "skipped": "already in ledger"}

    url = url or f"file://{os.path.abspath(path)}"
    title = title if title is not None else os.path.basename(path)
    lic = resolve_license(repo, item_license)

    out_dir = _figures_dir(sha, title, fig_root)
    records = []
    if path.lower().endswith(".pdf"):
        records = extract_pdf(
            path, out_dir,
            source_sha256=sha, source_url=url, source_title=title,
            save=save_figures,
        )
    figures = [r.figure_file for r in records]

    row = ledger.make_row(
        url=url, path=os.path.abspath(path), sha256=sha, nbytes=nbytes,
        content_type="application/pdf" if path.lower().endswith(".pdf") else "",
        query=query, via=f"ingest:{repo_id}", title=title,
        figures=figures, license=lic, pdf_deleted=False,
    )
    ledger.append_row(row, ledger_path)
    return {"row": row, "records": records, "license": lic,
            "reuse": policy.may_reuse(lic), "figures_dir": out_dir}


def _download(url: str, dest_dir: str) -> str:
    """Fetch a remote file to disk. Real, but it needs the network, so it is not run in the
    selftest. Uses a plain GET and streams to a file named from the url."""
    import requests  # local import so the module imports with no network stack present

    os.makedirs(dest_dir, exist_ok=True)
    name = slugify(url.rsplit("/", 1)[-1]) or hashlib.sha1(url.encode()).hexdigest()[:16]
    if not name.endswith(".pdf") and url.lower().endswith(".pdf"):
        name += ".pdf"
    dest = os.path.join(dest_dir, name)
    with requests.get(url, stream=True, timeout=60) as resp:
        resp.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in resp.iter_content(1 << 16):
                f.write(chunk)
    return dest


def ingest_url(
    url: str,
    *,
    repo_id: str,
    sources: Sources | None = None,
    item_license: str | None = None,
    query: str = "",
    tmp_dir: str | None = None,
    **kw,
) -> dict:
    """Fetch a remote source, then ingest it. A web page goes through the Jina Reader
    boundary and is stored as markdown. A pdf is downloaded and ingested like a local file.
    The fetch clients are stubs until credentials are set, so this raises there with a clear
    message, while ingest_local runs today."""
    sources = sources or Sources()
    tmp_dir = tmp_dir or os.path.join(HERE, "work", "downloads")

    if url.lower().endswith(".pdf"):
        path = _download(url, tmp_dir)
        return ingest_local(path, repo_id=repo_id, sources=sources, url=url,
                            item_license=item_license, query=query, **kw)

    # A web page. Jina Reader turns it into markdown. That client is a stub for now.
    import clients
    markdown = clients.web_to_markdown.fetch(url)   # raises NotConfigured until attached
    os.makedirs(tmp_dir, exist_ok=True)
    name = (slugify(url) or "page") + ".md"
    dest = os.path.join(tmp_dir, name)
    with open(dest, "w", encoding="utf-8") as f:
        f.write(markdown)
    sha = _sha256_file(dest)
    lic = resolve_license(sources.repo(repo_id), item_license)
    row = ledger.make_row(
        url=url, path=dest, sha256=sha, nbytes=os.path.getsize(dest),
        content_type="text/markdown", query=query, via=f"ingest:{repo_id}",
        title=None, figures=[], license=lic,
    )
    ledger.append_row(row, kw.get("ledger_path", ledger.DEFAULT_LEDGER))
    return {"row": row, "records": [], "license": lic, "reuse": policy.may_reuse(lic)}


def _selftest() -> int:
    """Ingest one real corpus pdf into a temp ledger and confirm the row and figures. No
    network, no model, so this proves the deterministic chain end to end."""
    import tempfile

    candidates = [
        "/home/hex/Slidi/sources/papers/costello-pairings-for-beginners.pdf",
        "/home/hex/Slidi/sources/consortium_healthcare_zkp_paper (4).pdf",
    ]
    pdf = next((p for p in candidates if os.path.exists(p)), None)
    if pdf is None:
        print("ingest selftest SKIP: no sample pdf found")
        return 0

    ok = True
    with tempfile.TemporaryDirectory() as d:
        led = os.path.join(d, "downloads.jsonl")
        figs = os.path.join(d, "figures")
        # publisher-textbooks is reuse:false, so the license must land reference only.
        res = ingest_local(pdf, repo_id="publisher-textbooks",
                           ledger_path=led, fig_root=figs)
        row = res["row"]
        print(f"ingested {os.path.basename(pdf)}: {row['n_figures']} figures, "
              f"license {res['license']!r}, reuse {res['reuse']}")
        if res["reuse"] is not False:
            ok = False
            print("MISMATCH publisher-textbooks must be reference only")
        if row["n_figures"] != len(row["figures"]):
            ok = False
            print("MISMATCH n_figures does not match figures list")
        if row.get("license") is None:
            ok = False
            print("MISMATCH license not recorded")
        rows = list(ledger.iter_records(led))
        if len(rows) != 1:
            ok = False
            print("MISMATCH expected one ledger row, got", len(rows))
        # A second ingest of the same file must be skipped by sha.
        res2 = ingest_local(pdf, repo_id="publisher-textbooks", ledger_path=led, fig_root=figs)
        if "skipped" not in res2:
            ok = False
            print("MISMATCH duplicate ingest was not skipped")

    # A blanket-licensed reuse:true repository must produce a reusable license.
    src = Sources()
    lic = resolve_license(src.repo("openstax"))
    if not policy.may_reuse(lic):
        ok = False
        print("MISMATCH openstax blanket license should permit reuse, got", lic)

    print("ingest selftest", "OK" if ok else "BROKEN")
    return 0 if ok else 1


def main(argv: list) -> int:
    if argv and argv[0] == "--selftest":
        return _selftest()
    if len(argv) >= 2 and argv[0] == "--local":
        # ingest.py --local REPO_ID FILE.pdf   (writes to the real ledger, use with care)
        repo_id, path = argv[1], argv[2]
        res = ingest_local(path, repo_id=repo_id)
        row = res.get("row", {})
        print(f"ingested into ledger: {row.get('n_figures', 0)} figures, "
              f"license {res.get('license')!r}, reuse {res.get('reuse')}")
        return 0
    src = Sources()
    print("source manifest:", DEFAULT_SOURCES)
    for r in src.ingestable():
        print(f"  {r['id']:<22} kind={r.get('kind','?'):<11} reuse={r.get('reuse')}")
    print("\npriority domains:")
    for d in src.priority_domains():
        print(f"  - {d}")
    print("\nrun --selftest to ingest a sample pdf into a temp ledger.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
