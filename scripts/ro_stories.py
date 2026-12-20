#!/usr/bin/env python3
"""Prepare the ro-stories corpus for Romanian n-gram counting. Download only.

Source: https://huggingface.co/datasets/readerbench/ro-stories (Apache-2.0,
ReaderBench / Babeș-Bolyai). 19 Romanian authors, 1263 texts, 12 516 paragraphs,
about 2.55M words: Creangă, Caragiale, Eminescu, Slavici, Rebreanu, Istrati,
Sebastian, Iorga and others. Stories, short stories, fairy tales and sketches.

The corpus is **not** redistributed by this repository: the CSV and XLSX stay
under `data/` (gitignored). This script downloads them into `data/ro-stories/`
and turns the paragraphs into a runs file the n-gram counter can read.

The text is typed with the old cedilla diacritics (ş/ţ), so it is normalised to
comma-below (ș/ț) before counting. Each CSV paragraph becomes one run.
`--repeat` writes the paragraphs several times, which is how `generate_ngrams`
gets the stories a chosen weight beside the Leipzig corpora — the counter has no
weights of its own.

    python scripts/ro_stories.py                 # download + 1x runs
    python scripts/ro_stories.py --repeat 8      # also an 8x runs file
"""
from __future__ import annotations

import argparse
import csv
import io
import os
import sys
import urllib.request

BASE = "https://huggingface.co/datasets/readerbench/ro-stories/resolve/main"
CSV = "ro_paragraphs_12516.csv"
XLSX = "ro_fulltext_1263.xlsx"
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, "..", "data", "ro-stories"))
CEDILLA = str.maketrans("şţŞŢ", "șțȘȚ")
UA = "romana-ngram-lab/0.1 (research; HuggingFace readerbench/ro-stories)"


def fetch(name: str) -> str:
    path = os.path.join(DATA, name)
    if os.path.isfile(path) and os.path.getsize(path) > 1000:
        return path
    os.makedirs(DATA, exist_ok=True)
    req = urllib.request.Request(f"{BASE}/{name}", headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
        f.write(r.read())
    sys.stderr.write(f"  downloaded {name} ({os.path.getsize(path)} bytes)\n")
    return path


def write_runs(csv_path: str, out: str, repeat: int) -> None:
    rows = list(csv.DictReader(io.open(csv_path, encoding="utf-8-sig")))
    words = 0
    with open(out, "w", encoding="utf-8") as f:
        for _ in range(repeat):
            for r in rows:
                run = r["paragraph"].translate(CEDILLA).split()
                if run:
                    f.write(" ".join(run) + "\n")
                    words += len(run)
    sys.stderr.write(f"{len(rows)} paragraphs x{repeat}: {words} words -> {out}\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeat", type=int, default=1,
                    help="write the paragraphs this many times (weight beside Leipzig)")
    ap.add_argument("--no-xlsx", action="store_true", help="skip the full-text workbook")
    a = ap.parse_args()

    csv_path = fetch(CSV)
    if not a.no_xlsx:
        fetch(XLSX)
    write_runs(csv_path, os.path.join(DATA, "ro_stories.runs"), 1)
    if a.repeat != 1:
        write_runs(csv_path, os.path.join(DATA, f"ro_stories.x{a.repeat}.runs"), a.repeat)


if __name__ == "__main__":
    main()
