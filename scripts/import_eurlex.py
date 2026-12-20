#!/usr/bin/env python3
"""Download Romanian EUR-Lex texts with diacritics (no EU Login).

Reuse: https://eur-lex.europa.eu/content/help/data-reuse/reuse-contents-eurlex-details.html?locale=ro
Bulk data-dump needs EU Login. This importer uses the public Cellar SPARQL
endpoint plus EUR-Lex HTML, which the same page documents as allowed reuse
paths. Raw texts stay under data/ (gitignored). Do not republish the dump.
"""
from __future__ import annotations

import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "data", "eurlex")
SPARQL = "https://publications.europa.eu/webapi/rdf/sparql"
HTML = "https://eur-lex.europa.eu/legal-content/RO/TXT/HTML/?uri=CELEX:{celex}"
CDM = "http://publications.europa.eu/ontology/cdm#"
RT = "http://publications.europa.eu/resource/authority/resource-type/"
TYPES = ("REG", "DIR", "DEC", "REG_IMPL", "DIR_IMPL", "DEC_IMPL")
UA = "romana-ngram-lab/0.1 (research; EUR-Lex reuse)"

TAG_RE = re.compile(r"<[^>]+>")
SCRIPT_RE = re.compile(r"<(script|style)[\s\S]*?</\1>", re.I)
SPACE_RE = re.compile(r"\s+")


def sparql(query: str) -> dict:
    q = urllib.parse.urlencode({"query": query})
    req = urllib.request.Request(
        f"{SPARQL}?{q}",
        headers={"Accept": "application/sparql-results+json", "User-Agent": UA},
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode("utf-8"))


def celex_ids(rtype: str, limit: int) -> list[str]:
    query = f"""
PREFIX cdm: <{CDM}>
SELECT DISTINCT ?celex WHERE {{
  ?w cdm:work_has_resource-type <{RT}{rtype}> .
  ?w cdm:resource_legal_in-force "true"^^<http://www.w3.org/2001/XMLSchema#boolean> .
  ?w cdm:resource_legal_id_celex ?celex .
}} LIMIT {limit}
"""
    rows = sparql(query)["results"]["bindings"]
    return [b["celex"]["value"] for b in rows]


def fetch_html(celex: str) -> str:
    url = HTML.format(celex=celex)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def html_to_text(raw: str) -> str:
    raw = SCRIPT_RE.sub(" ", raw)
    raw = TAG_RE.sub(" ", raw)
    raw = html.unescape(raw)
    return SPACE_RE.sub(" ", raw).strip()


def main() -> None:
    per_type = int(sys.argv[1]) if len(sys.argv) > 1 else 80
    os.makedirs(os.path.join(OUT, "txt"), exist_ok=True)
    manifest = []
    seen = set()
    for rtype in TYPES:
        sys.stderr.write(f"SPARQL {rtype} (limit {per_type})\n")
        try:
            ids = celex_ids(rtype, per_type)
        except Exception as e:
            sys.stderr.write(f"  SPARQL failed: {e}\n")
            continue
        sys.stderr.write(f"  {len(ids)} CELEX ids\n")
        for celex in ids:
            if celex in seen:
                continue
            seen.add(celex)
            path = os.path.join(OUT, "txt", f"{celex}.txt")
            if os.path.isfile(path) and os.path.getsize(path) > 200:
                manifest.append({"celex": celex, "type": rtype, "bytes": os.path.getsize(path)})
                continue
            try:
                text = html_to_text(fetch_html(celex))
            except Exception as e:
                sys.stderr.write(f"  skip {celex}: {e}\n")
                time.sleep(0.4)
                continue
            if len(text) < 400 or "și" not in text.lower() and "în" not in text.lower():
                sys.stderr.write(f"  empty/not-RO {celex} ({len(text)} chars)\n")
                continue
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
                f.write("\n")
            manifest.append({"celex": celex, "type": rtype, "bytes": os.path.getsize(path)})
            sys.stderr.write(f"  {celex} {os.path.getsize(path)} bytes\n")
            time.sleep(0.25)

    with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    sys.path.insert(0, os.path.join(ROOT, "..", "DictateKeyboard", "tools", "glide-dict"))
    from wordfilter import is_word, strip_arabic_marks

    counts: Counter = Counter()
    chars = 0
    for row in manifest:
        p = os.path.join(OUT, "txt", f"{row['celex']}.txt")
        text = open(p, encoding="utf-8").read()
        chars += len(text)
        for tok in text.split():
            w = strip_arabic_marks(tok.strip("\"'’‘“”()[]{}<>«»„.,;:!?…—–-").lower())
            if is_word(w):
                counts[w] += 1
    words_path = os.path.join(OUT, "words.json")
    with open(words_path, "w", encoding="utf-8") as f:
        json.dump(dict(counts.most_common()), f, ensure_ascii=False)
    sys.stderr.write(
        f"wrote {len(manifest)} docs, {chars} chars, {len(counts)} word types -> {words_path}\n"
    )
    for w in ("dacă", "daca", "și", "si", "în", "in", "să", "sa", "văd", "vad"):
        sys.stderr.write(f"  {w}={counts.get(w, 0)}\n")


if __name__ == "__main__":
    main()
