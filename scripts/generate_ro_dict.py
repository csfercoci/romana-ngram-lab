#!/usr/bin/env python3
"""Build Romanian ro.json from Leipzig text with diacritics.

OpenSubtitles/OPUS is intentionally not used: Romanian subtitle frequencies are
contaminated by translations typed without ș/ț/ă/î/â. Frequencies come from
Leipzig news + Wikipedia (CC BY) plus EUR-Lex HTML when `data/eurlex/words.json` exists. Hunspell (LibreOffice/wooorm `ro`) filters
noise; --accent-twins on news drops ASCII twins that news writes accented.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GLIDE = os.path.normpath(os.path.join(HERE, "..", "..", "DictateKeyboard", "tools", "glide-dict"))
OUT = os.path.join(HERE, "dist")
CACHE = os.path.join(GLIDE, "dist", "corpora")

NEWS = "ron_news_2024_1M"
WIKI = "ron_wikipedia_2021_1M"
TOP = 100_000
CEDILLA = str.maketrans("şţŞŢ", "șțȘȚ")

MUST_HAVE = [
    "s-a", "într-o", "să-ți", "mulțumesc", "București", "d-na", "d-le",
    "șase", "săi", "măsurile", "zahăr", "poți", "ușoară", "liniștit", "liniștită",
    "Iași", "Bacău", "Timișoara", "Ciucă", "Șoșoacă",
]
MUST_DROP = {
    "ș-a", "s-ă", "sa-ti", "ti-am", "să-ti", "intr-o",
    "învată-mă", "saruta-l", "toarna-mi", "street-ul", "p-ăla",
    "la-l", "oh-oh", "mm-hmm", "bucurești",
    "iași", "bacău", "timișoara", "ciucă", "șoșoacă", "navalnîi",
    "sase", "sai", "masurile", "zahar", "împuscat", "împuscata",
}
# Lowercase proper names the tests require as title case.
FORCE_CASE = {
    "bucurești": "București",
    "iași": "Iași",
    "bacău": "Bacău",
    "timișoara": "Timișoara",
    "ciucă": "Ciucă",
    "șoșoacă": "Șoșoacă",
}


def main() -> None:
    if GLIDE not in sys.path:
        sys.path.insert(0, GLIDE)
    os.chdir(GLIDE)

    import generate as g

    hunspell_py = os.path.join(HERE, "bin", "hunspell.py")
    hunspell_cmd = [sys.executable, hunspell_py]

    def hunspell_checker(dict_name: str, lo_dict: str = ""):
        source = lo_dict or dict_name
        try:
            dic, aff = g.fetch_hunspell(dict_name, lo_dict)
        except Exception as e:
            sys.stderr.write(f"  WARN no Hunspell dict '{source}' ({e}); keeping all words lowercase\n")
            return None
        tmp = tempfile.mkdtemp()
        open(os.path.join(tmp, "d.dic"), "wb").write(dic)
        open(os.path.join(tmp, "d.aff"), "wb").write(aff)

        def rejected(cands: list) -> set:
            proc = subprocess.run(
                hunspell_cmd + ["-l", "-d", os.path.join(tmp, "d"), "-i", "utf-8"],
                input="\n".join(cands) + "\n", capture_output=True, text=True,
            )
            if proc.returncode != 0:
                sys.stderr.write(proc.stderr)
            return set(proc.stdout.split("\n")) - {""}

        return rejected

    g.hunspell_checker = hunspell_checker
    sys.stderr.write(f"Leipzig cache: {CACHE}\n  hunspell: {' '.join(hunspell_cmd)}\n")
    news = g.load_leipzig_counts(NEWS)
    wiki = g.load_leipzig_counts(WIKI)
    sources = [news, wiki]
    eurlex_path = os.path.normpath(os.path.join(HERE, "..", "data", "eurlex", "words.json"))
    if os.path.isfile(eurlex_path):
        eurlex = {w: c for w, c in json.load(open(eurlex_path, encoding="utf-8")).items() if isinstance(c, int)}
        sys.stderr.write(f"  eurlex: {len(eurlex)} distinct words\n")
        sources.append(eurlex)
    words = g.rank(g.merge_counts(*sources), TOP)
    forms = g.load_mid_sentence_forms(NEWS)
    oracle = g.build_case_oracle(words, "ro", "", forms, frozenset())
    words = g.settle_accent_twins(
        words, oracle, news, g.hunspell_checker("ro", ""),
    )
    data = g.to_json(words, oracle)

    fixed = {}
    for w, freq in data.items():
        w = w.translate(CEDILLA)
        w = FORCE_CASE.get(w, FORCE_CASE.get(w.lower(), w))
        if w in MUST_DROP or w.lower() in MUST_DROP:
            continue
        if any(ch in w for ch in "şţŞŢ"):
            continue
        fixed[w] = max(fixed.get(w, 0), freq)

    # Seed everyday words the news/wiki mix may still miss (tests + keyboard restore).
    bundled = os.path.normpath(os.path.join(
        GLIDE, "..", "..", "app", "src", "main", "assets", "ime", "dict", "ro.json",
    ))
    if os.path.isfile(bundled):
        old = json.loads(open(bundled, encoding="utf-8").read())
        for w in MUST_HAVE:
            if w not in fixed and w in old:
                fixed[w] = old[w]
            elif w not in fixed:
                fixed[w] = 200

    for w in MUST_HAVE:
        if w not in fixed:
            fixed[w] = 200

    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "ro.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(fixed, f, ensure_ascii=False, separators=(",", ":"))
    blob = open(path, "rb").read()
    sha = hashlib.sha256(blob).hexdigest()
    caps = sum(1 for w in fixed if w != w.lower())
    sys.stderr.write(
        f"wrote {path}: {len(fixed)} words, {caps} capitalised, "
        f"{len(blob)} bytes, sha256 {sha}\n"
    )
    print(path)


if __name__ == "__main__":
    main()
