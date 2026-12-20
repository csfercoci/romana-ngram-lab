#!/usr/bin/env python3
"""Prepare the Cornilescu Bible for Romanian n-gram counting. Download only.

Source: https://github.com/Amosamevor/Bible-json (Cornilescu 1924). The
translation is from 1924 but the author died in 1975, so it is under copyright
in the EU until 2045 and is *not* redistributed by this repository. The JSON
stays under `data/biblia/` (gitignored) and only the derived runs file is used.

The text is written in the pre-1953 orthography, so it needs three passes
before any of it reaches a table:

  * `ş`/`ţ` (cedilla) -> `ș`/`ț` (comma-below);
  * `î` -> `â` inside words, which is what the 1953 reform did, except in the
    long infinitives that keep it (`a hotărî`, `a coborî`, `a urî`);
  * every word is checked against the modern Hunspell `ro_RO` dictionary and a
    sentence holding an unknown word is dropped. This is what removes the rest
    of the old spelling (`întunerec`, `zise`, `pămînt` as a bare form).

What survives is the dialogue and the short sentences the keyboard wants,
spelled the way it is spelled today.

    python scripts/ro_biblia.py
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import unicodedata
import urllib.request

BASE = "https://raw.githubusercontent.com/Amosamevor/Bible-json/main/versions/ro"
JSON = "ROMANIAN: CORNILESCU.json"
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, "..", "data", "biblia"))
GLIDE = os.path.normpath(os.path.join(HERE, "..", "..", "DictateKeyboard", "tools", "glide-dict"))
UA = "romana-ngram-lab/0.1 (research; local only, not redistributed)"

CEDILLA = str.maketrans("şţŞŢ", "șțȘȚ")
# Long infinitives keep î before the final letter: a hotărî, a coborî, a urî.
INFINITIVE_RE = re.compile(r"\Bî(?=[mnrztdls]?\b)", re.IGNORECASE)
TOKEN_RE = re.compile(r"[^\W\d_]+(?:['’-][^\W\d_]+)*", re.UNICODE)


def fetch() -> str:
    path = os.path.join(DATA, JSON)
    if os.path.isfile(path) and os.path.getsize(path) > 1000:
        return path
    os.makedirs(DATA, exist_ok=True)
    req = urllib.request.Request(f"{BASE}/{urllib.parse.quote(JSON)}", headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
        f.write(r.read())
    sys.stderr.write(f"  downloaded {JSON} ({os.path.getsize(path)} bytes)\n")
    return path


def modernise(word: str) -> str:
    """One word from the pre-1953 spelling to the modern one."""
    w = word.translate(CEDILLA)
    # î -> â inside a word, but not in the long infinitives (hotărî, coborî, urî).
    w = re.sub(r"(?<=\w)î(?=\w)", "â", w)
    return w


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(DATA, "ro_biblia.runs"))
    a = ap.parse_args()

    sys.path.insert(0, GLIDE)
    from generate import hunspell_checker

    rejected = hunspell_checker("ro", "ro/ro_RO")
    if rejected is None:
        sys.exit("error: no Hunspell dictionary, cannot filter the old spelling")

    path = fetch()
    data = json.load(open(path, encoding="utf-8"))
    verses = [text for chs in data.values() for vs in chs.values() for vs2 in vs.values()
              for text in [vs2] if isinstance(vs2, str)]
    sys.stderr.write(f"{len(verses)} verses\n")

    runs, kept_verses, dropped = [], 0, 0
    for verse in verses:
        verse = unicodedata.normalize("NFC", modernise(verse))
        run = verse.split()
        if len(run) < 3:
            continue
        # a sentence with a word today's dictionary does not know is dropped whole
        words = [t.strip("\"'“”()[]{}<>«»„.,;:!?…—–-") for t in run]
        words = [w for w in words if w]
        check = [w for w in words if w.isalpha()]
        bad = rejected(check) if check else set()
        if bad:
            dropped += 1
            continue
        runs.append(" ".join(run))
        kept_verses += 1

    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(runs) + "\n")
    sys.stderr.write(f"kept {kept_verses} verses, dropped {dropped} -> {a.out}\n")


if __name__ == "__main__":
    main()
