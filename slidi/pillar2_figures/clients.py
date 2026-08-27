#!/usr/bin/env python3
"""The boundary around everything that needs the network, a model, or a GPU.

The rest of pillar 2 runs today. The parts that reach outside the machine sit behind the
small classes here, each one a `NotConfigured` stub that raises a clear error until a real
client is attached. This mirrors slidi/orchestrator.py, where the model is one interface
with a stub that never guesses.

Attach a real client by subclassing and passing an instance into the pipeline function,
or by assigning to the module default. The deterministic fallbacks that let the pipeline
run without credentials are marked as fallbacks, not as the real thing.

Four boundaries live here:

    WebToMarkdown   a web page to markdown, Jina Reader per DECISIONS.md
    PdfToMarkdown   a pdf to markdown, MinerU or Marker or Baidu Unlimited-OCR
    VLMClient       a figure to a description, Qwen2.5-VL-32B on your GPU
    Embedder        text to a vector, a real model, with a deterministic fallback
"""
from __future__ import annotations

import hashlib
import re


class NotConfigured(RuntimeError):
    """Raised by a stub client. It says what is missing and how to attach the real one."""


# --------------------------------------------------------------------------------------
# Web page to markdown. DECISIONS.md section 3: Jina Reader (r.jina.ai) for web pages.
# --------------------------------------------------------------------------------------

class WebToMarkdown:
    """Fetch a web page and return clean markdown. The real client prepends the page url
    with https://r.jina.ai/ and reads the result, honoring the rate limit and the key."""

    def fetch(self, url: str) -> str:
        raise NotConfigured(
            "WebToMarkdown needs Jina Reader. Attach a client that GETs "
            "https://r.jina.ai/<url> with an optional key in the Authorization header. "
            "See slidi/DECISIONS.md section 3."
        )


# --------------------------------------------------------------------------------------
# PDF to markdown at scale. DECISIONS.md section 3: MinerU default, Marker fallback,
# Baidu Unlimited-OCR for long or scanned documents. Figure pixels come from extract.py
# with PyMuPDF, so this boundary is for the text and table markdown, not the figures.
# --------------------------------------------------------------------------------------

class PdfToMarkdown:
    """Turn a pdf into markdown that keeps tables and equations. `engine` names which of
    the three tools to run. All three need a local install or a GPU, so this is a stub."""

    def convert(self, pdf_path: str, engine: str = "mineru") -> str:
        raise NotConfigured(
            f"PdfToMarkdown[{engine}] needs a local converter. Install MinerU or Marker, "
            "or run baidu/Unlimited-OCR for long or scanned pdfs. See DECISIONS.md."
        )


# --------------------------------------------------------------------------------------
# The vision model that describes a figure. DECISIONS.md section 2: Qwen2.5-VL-32B on
# your own GPU, Claude vision as the fallback for figures the open model reads poorly.
# --------------------------------------------------------------------------------------

# The prompt is fixed here so the description style stays constant across the whole index.
# A constant style makes the embeddings comparable, which is what the search depends on.
DESCRIBE_PROMPT = (
    "Describe this figure for a search index used to teach a topic. "
    "State in plain words what the figure shows and what a reader would learn from it. "
    "Name the objects, the axes or the flow, and the relationship it makes visible. "
    "Do not guess beyond what is drawn. Keep it to four sentences. "
    "If it is a logo, a header, a page number, or decoration, answer exactly: NOT A FIGURE."
)


class VLMClient:
    """Describe one figure image. The real client loads Qwen2.5-VL-32B-Instruct and runs
    the fixed prompt above over the image bytes. Returns a short plain description, or the
    sentinel `NOT A FIGURE` for page furniture the extractor let through."""

    prompt = DESCRIBE_PROMPT

    def describe(self, image_path: str, caption: str = "") -> str:
        raise NotConfigured(
            "VLMClient needs Qwen2.5-VL-32B on a GPU. Attach a client whose describe() "
            "runs the fixed prompt over the image and returns the text. Claude vision is "
            "the fallback. See slidi/DECISIONS.md section 2."
        )


# --------------------------------------------------------------------------------------
# Text to a vector for the index. A real embedder is a model. The fallback below is a
# deterministic hashing embedding, so the index and the ranking run and can be tested
# today. Swap in a real model for quality without changing any caller.
# --------------------------------------------------------------------------------------

_TOKEN = re.compile(r"[a-z0-9]+")


class Embedder:
    """The interface index.py and select.py call. `dim` is the vector length. The default
    here is a real, deterministic fallback, not a stub, so the pipeline runs offline. A
    production embedder subclasses this and overrides `embed`."""

    name = "hash-fallback-256"
    dim = 256

    def embed(self, text: str) -> list:
        """Feature hashing with a signed bucket, then L2 normalize. Word overlap between
        two texts raises their cosine similarity, which is enough to rank figures and to
        prove the index works. A learned embedder replaces this with real meaning."""
        vec = [0.0] * self.dim
        toks = _TOKEN.findall((text or "").lower())
        for tok in toks:
            h = hashlib.blake2b(tok.encode("utf-8"), digest_size=8).digest()
            bucket = int.from_bytes(h[:4], "big") % self.dim
            sign = 1.0 if (h[4] & 1) else -1.0
            vec[bucket] += sign
        norm = sum(v * v for v in vec) ** 0.5
        if norm == 0.0:
            return vec
        return [v / norm for v in vec]

    def embed_many(self, texts: list) -> list:
        return [self.embed(t) for t in texts]


# Module level defaults. A caller can replace these with a configured client once
# credentials or a GPU are present, and every stage picks up the change.
web_to_markdown = WebToMarkdown()
pdf_to_markdown = PdfToMarkdown()
vlm = VLMClient()
embedder = Embedder()
