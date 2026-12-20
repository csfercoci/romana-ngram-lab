#!/usr/bin/env python3
"""Hunspell -l compatible shim backed by spylls (no native hunspell binary on this host)."""
import sys
from spylls.hunspell import Dictionary


def main() -> int:
    list_only = False
    dict_path = None
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        a = args[i]
        if a == "-l":
            list_only = True
        elif a == "-d" and i + 1 < len(args):
            i += 1
            dict_path = args[i]
        elif a == "-i" and i + 1 < len(args):
            i += 1
        elif a == "-a":
            sys.stderr.write("hunspell shim: only -l is implemented\n")
            return 2
        i += 1
    if not list_only or not dict_path:
        sys.stderr.write("usage: hunspell -l -d <dict> [-i utf-8]\n")
        return 2
    d = Dictionary.from_files(dict_path)
    bad = []
    for word in sys.stdin.read().splitlines():
        if word and not d.lookup(word):
            bad.append(word)
    if bad:
        sys.stdout.write("\n".join(bad) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
