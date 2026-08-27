# Decisions

Made on 2026-08-27. The tool and model facts I was unsure about were checked by search
that day, not answered from memory.

## 1. The models, writer and judge

The manuscript writer is **Claude Sonnet 5** (`claude-sonnet-5`). It writes content and
the system checks it, so it does not need to be the strongest model, but the manuscript
is the brain and a better first draft means fewer rewrite loops.

The judge is **Claude Haiku 4.5** (`claude-haiku-4-5-20251001`). Each of the 44 judge
principles is one narrow yes-or-no over one field, so a small cheap model is the right
tool. This is the whole thesis in one line. The system asks the small model a question
it can barely get wrong, instead of trusting a large model to design.

Both run on Bedrock, which keeps this on your AWS stack and keeps the judge calls cheap.

## 2. The vision model for figures

**Qwen2.5-VL-32B-Instruct** describes every extracted figure for the index. It is open,
it runs on your own GPU so the cost per figure is near zero at scale, and it leads on
figure, chart, and document understanding in 2026. Qwen3-VL is newer and stronger if we
later trade cost for quality. Claude vision is the fallback for the few figures the open
model reads poorly.

## 3. To-markdown and OCR

**"Unlimited OCR" is real.** It is Baidu's `Unlimited-OCR`, a 3B document model that
parses a long document in one pass and keeps tables, formulas, and charts, on Hugging
Face as `baidu/Unlimited-OCR`. We use it for long and scanned sources.

One tool does not fit both web pages and a book-scale PDF corpus, so the pipeline splits:

- **Web pages: Jina Reader** (`r.jina.ai`), as you said. Free without a key at about 20
  requests a minute, 200 with a key, 1000 on premium. Right for pages, wrong for a
  hundred thousand PDFs.
- **Papers and books at scale: MinerU**, run locally, strong on displayed equations and
  complex tables, the 2026 default for arXiv-scale ingestion. **Marker** as the fast
  general fallback. **Baidu Unlimited-OCR** for long or scanned documents.

Nougat is superseded and is not a starting point.

## 4. Licensing, and what "max out sources" means

Ingest maximally, reuse selectively. These are two different rights.

- **Ingest:** download and index everything we can reach, for internal search and
  reference. Record the source and license of every item in the ledger.
- **Reuse in a published deck:** embed a figure only when its license permits reuse. The
  safe classes are public domain, CC0, CC BY, CC BY-SA, and CC BY-NC. For anything else
  the figure stays internal reference only, and the system generates an original diagram
  that teaches the same thing rather than embedding a copyrighted figure.

A citation line is not a reuse license. This keeps a startup clear of copyright exposure
while still learning from the whole corpus.

Sources: [PDF-to-markdown tools 2026](https://themenonlab.blog/blog/best-open-source-pdf-to-markdown-tools-2026),
[Jina Reader](https://jina.ai/reader/),
[open VLMs 2026](https://www.bentoml.com/blog/multimodal-ai-a-guide-to-open-source-vision-language-models),
[Baidu Unlimited-OCR](https://huggingface.co/baidu/Unlimited-OCR).
