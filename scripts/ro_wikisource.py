#!/usr/bin/env python3
"""Collect Romanian dialogue and prose from ro.wikisource.org (public domain).

Dramatists and storytellers who died long enough ago for their work to be free:
Caragiale, Slavici, Creangă, Delavrancea, Negruzzi, Istrati, Rebreanu. Plays and
dialogue-heavy prose are what a keyboard needs — short sentences, everyday words,
speech rather than register.

The MediaWiki API is queried for each work, and every text is *checked* before it
is counted, because the wiki is unevenly typed:

  * a text carrying any legacy cedilla (U+015F/U+0163) is rejected outright —
    mixing cedilla and comma-below would teach the keyboard two spellings of one
    word;
  * a text typed without its diacritics (`bare_text`) is rejected too — its
    counts would flatten the very evidence the accent restore reads;
  * a text that passes is normalised to NFC and written to `data/wikisource/`.

Only the list of accepted titles and the runs file are written here; the wiki
text itself is not redistributed by the lab repo.

    python scripts/ro_wikisource.py            # fetch + check + write runs
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request

API = "https://ro.wikisource.org/w/api.php"
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, "..", "data", "wikisource"))
UA = "romana-ngram-lab/0.1 (research; ro.wikisource.org public domain)"

# Works worth counting: dialogue and storytelling from free authors.
WORKS = [
    "O scrisoare pierdută",
    "O noapte furtunoasă",
    "D'ale carnavalului",
    "Conu Leonida față cu reacțiunea",
    "Năpasta",
    "Chirița în provincie",
    "Take, Ianke și Cadâr",
    "Moara cu noroc",
    "Budulea Taichii",
    "Pădurea spânzuraților",
    "Amintiri din copilărie",
    "Povestea lui Harap-Alb",
    "Dan căpitan de plai",
    "Hagi-Tudose",
    "Vlaicu Vodă",
    "Înșir-te mărgărite",
    "Alexandru Lăpușneanu",
    "Dimitrie Cantemir",
    "Ursita",
    "Război și pace",
]

# Fallback: category search, used when a title is missing.
SEARCH = [
    "incategory:Comedii",
    "incategory:Piese de teatru românești",
]

CEDILLA_RE = re.compile("[şţŞŢ]")  # U+015F U+0163 U+015E U+0162
SENTENCE_START = re.compile(r"[.!?…:]\s*$|^\s*$")


def api(params: dict) -> dict:
    params = dict(params, format="json")
    url = f"{API}?{urllib.parse.urlencode(params)}"
    for attempt in range(6):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 5:
                time.sleep(5 * (attempt + 1))
                continue
            raise
    raise RuntimeError(url)


def extract(title: str) -> str:
    d = api({"action": "query", "prop": "extracts", "explaintext": 1, "titles": title})
    for p in d["query"]["pages"].values():
        return p.get("extract", "")
    return ""


def bare_text(text: str) -> bool:
    """True when the text writes its diacritics nowhere at all."""
    seen = False
    for raw in text.split():
        tok = raw.strip("\"'“”()[]{}<>«»„.,;:!?…—–-").lower()
        if not tok or not tok.isalpha():
            continue
        folded = "".join(c for c in unicodedata.normalize("NFD", tok)
                         if unicodedata.category(c) != "Mn")
        if folded != tok:
            return False
        if folded in {"si", "imi", "iti", "il", "cand", "asa", "maine", "inca",
                      "romania", "viata", "castiga", "reprezinta"}:
            seen = True
    return seen


def to_runs(text: str) -> list[str]:
    """Split into runs on sentence end, so a bigram never crosses a sentence."""
    runs, cur = [], []
    for tok in text.split():
        cur.append(tok)
        if tok.rstrip("\"'”’)»").endswith((".", "!", "?", ":")):
            if len(cur) > 1:
                runs.append(" ".join(cur))
            cur = []
    if len(cur) > 1:
        runs.append(" ".join(cur))
    return runs


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(DATA, "ro_wikisource.runs"))
    a = ap.parse_args()
    os.makedirs(DATA, exist_ok=True)

    accepted, rejected = [], []
    all_runs: list[str] = []
    for title in WORKS:
        try:
            text = extract(title)
        except Exception as e:
            rejected.append((title, f"fetch failed: {e}"))
            continue
        if len(text) < 2000:
            rejected.append((title, f"too short ({len(text)} chars)"))
            continue
        if CEDILLA_RE.search(text):
            n = len(CEDILLA_RE.findall(text))
            rejected.append((title, f"legacy cedilla ({n} chars)"))
            continue
        if bare_text(text):
            rejected.append((title, "written without its diacritics"))
            continue
        text = unicodedata.normalize("NFC", text)
        runs = to_runs(text)
        all_runs.extend(runs)
        accepted.append((title, len(text), len(runs)))
        sys.stderr.write(f"  ok   {title}: {len(text)} chars, {len(runs)} runs\n")
        time.sleep(1.0)

    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(all_runs) + "\n")

    manifest = os.path.join(DATA, "manifest.json")
    with open(manifest, "w", encoding="utf-8") as f:
        json.dump({"accepted": accepted, "rejected": rejected}, f,
                  ensure_ascii=False, indent=2)

    sys.stderr.write(f"\naccepted {len(accepted)}, rejected {len(rejected)}\n")
    for title, why in rejected:
        sys.stderr.write(f"  no   {title}: {why}\n")
    sys.stderr.write(f"{len(all_runs)} runs -> {a.out}\n")


if __name__ == "__main__":
    main()
