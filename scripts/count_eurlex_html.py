#!/usr/bin/env python3
"""Count Romanian words in the EUR-Lex HTML data dump without extracting it.

The zip is ~2.7 GB compressed / ~10.5 GB of HTML plus footnote images.
Images are skipped. Output replaces data/eurlex/words.json, which
generate_ro_dict.py merges at equal weight with Leipzig.
"""
from __future__ import annotations

import html
import json
import os
import re
import sys
import zipfile
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
GLIDE = os.path.normpath(os.path.join(ROOT, "..", "DictateKeyboard", "tools", "glide-dict"))
sys.path.insert(0, GLIDE)
from wordfilter import is_word  # noqa: E402

ZIP = os.environ.get(
    "EURLEX_ZIP",
    os.path.join(os.path.expanduser("~"), "Downloads", "LEG_RO_HTML_20261220_01_00.zip"),
)
OUT = os.path.join(ROOT, "data", "eurlex", "words.json")
TAG_RE = re.compile(r"<[^>]+>")
SCRIPT_RE = re.compile(r"<(script|style)[\s\S]*?</\1>", re.I)
TOKEN_RE = re.compile(r"[^\W\d_]+(?:['’-][^\W\d_]+)*", re.UNICODE)
CEDILLA = str.maketrans("şţŞŢ", "șțȘȚ")


def text_of(raw: bytes) -> str:
    s = raw.decode("utf-8", "replace")
    s = SCRIPT_RE.sub(" ", s)
    s = TAG_RE.sub(" ", s)
    return html.unescape(s)


def main() -> None:
    if not os.path.isfile(ZIP):
        sys.exit(f"missing {ZIP}")
    counts: Counter = Counter()
    docs = 0
    chars = 0
    with zipfile.ZipFile(ZIP) as zf:
        names = [n for n in zf.namelist() if n.lower().endswith(".html")]
        sys.stderr.write(f"{len(names)} html files in {ZIP}\n")
        for i, name in enumerate(names, 1):
            text = text_of(zf.read(name)).translate(CEDILLA)
            chars += len(text)
            docs += 1
            for tok in TOKEN_RE.findall(text):
                w = tok.lower()
                if is_word(w):
                    counts[w] += 1
            if i % 2000 == 0:
                sys.stderr.write(f"  {i}/{len(names)} docs, {len(counts)} types\n")
    kept = {w: c for w, c in counts.items() if c >= 2}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(kept, f, ensure_ascii=False, separators=(",", ":"))
    sys.stderr.write(
        f"wrote {OUT}: {docs} docs, {chars} chars, {len(kept)} types (count>=2)\n"
    )
    for w in ("dacă", "daca", "și", "si", "în", "in", "să", "sa", "văd", "vad"):
        sys.stderr.write(f"  {w}={counts.get(w, 0)}\n")


if __name__ == "__main__":
    main()
