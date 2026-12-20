#!/usr/bin/env python3
"""Prepare the Fidela Bible (2015) for Romanian n-gram counting. Download only.

Source: https://eBible.org/details.php?id=ronbtf — Biblia Traducerea Fidela,
Copyright © 2015 Brian James Nibbe, Sr., used by permission. It is **not** free
and is **not** redistributed by this repository: the zip stays under
`data/biblia/` (gitignored) and only the derived runs file is used.

This is the translation to prefer over Cornilescu 1924: it is written in the
modern orthography already (`pământ`, `sânge`, `cânta`, `întâi`), so the only
rewrite needed is `ş`/`ţ` (cedilla) -> `ș`/`ț` (comma-below). No risky `î`->`â`
conversion, and no old word forms to filter out.

    python scripts/ro_biblia.py --source fidela
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import sys
import unicodedata
import urllib.request
import zipfile

BASE = "https://eBible.org/Scriptures"
ZIP = "ronbtf_readaloud.zip"
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, "..", "data", "biblia"))
UA = "romana-ngram-lab/0.1 (research; local only, not redistributed)"

CEDILLA = str.maketrans("şţŞŢ", "șțȘȚ")
VERSE_RE = re.compile(r"^\s*\d+\s+\d+\s+(.*)$")


def fetch() -> str:
    zpath = os.path.join(DATA, "fidela.zip")
    dpath = os.path.join(DATA, "fidela")
    if not (os.path.isfile(zpath) and os.path.isdir(dpath)):
        os.makedirs(DATA, exist_ok=True)
        req = urllib.request.Request(f"{BASE}/{ZIP}", headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120) as r, open(zpath, "wb") as f:
            f.write(r.read())
        sys.stderr.write(f"  downloaded {ZIP} ({os.path.getsize(zpath)} bytes)\n")
    if not glob.glob(os.path.join(dpath, "*_read.txt")):
        with zipfile.ZipFile(zpath) as zf:
            zf.extractall(dpath)
    return dpath


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", choices=["fidela"], default="fidela")
    ap.add_argument("--out", default=os.path.join(DATA, "ro_biblia_fidela.runs"))
    a = ap.parse_args()

    dpath = fetch()
    files = [p for p in sorted(glob.glob(os.path.join(dpath, "*_read.txt")))
             if not os.path.basename(p).startswith("ronbtf_000")]
    sys.stderr.write(f"{len(files)} chapter files\n")

    runs, words, chars = [], 0, 0
    for path in files:
        for line in open(path, encoding="utf-8", errors="replace"):
            m = VERSE_RE.match(line)
            text = m.group(1) if m else line.strip()
            text = unicodedata.normalize("NFC", text.translate(CEDILLA)).strip()
            run = text.split()
            if len(run) < 3:
                continue
            runs.append(" ".join(run))
            words += len(run)
            chars += len(text)

    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(runs) + "\n")
    sys.stderr.write(f"{len(runs)} verses, {words} words, {chars} chars -> {a.out}\n")


if __name__ == "__main__":
    main()
