#!/usr/bin/env python3
"""make_voc.py: build a vocabulary from a text file.

Usage: make_voc.py <inputfilename> <outputfilename>

Each input line is split on whitespace; the output has one line per
distinct token, in the form "token<TAB>frequency".
"""
import sys
from collections import Counter


def count_tokens(path):
    """Return a Counter of the whitespace-separated tokens in the file."""
    freq = Counter()
    with open(path, encoding="utf-8") as infile:
        for line in infile:
            freq.update(line.split())
    return freq


def write_vocab(freq, path):
    """Write one "token<TAB>frequency" line per token."""
    with open(path, "w", encoding="utf-8") as outfile:
        for token, n in freq.items():
            outfile.write("%s\t%d\n" % (token, n))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: %s <inputfilename> <outputfilename>" % sys.argv[0])
    write_vocab(count_tokens(sys.argv[1]), sys.argv[2])
