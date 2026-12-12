#!/usr/bin/env python3
"""conv_format.py: convert Viterbi output into "w1/t1 ... wn/tn".

Usage: conv_format.py <file1> <file2>

Each input line is "w1 ... wn => s0 s1 ... sn lgprob", where each state is
"tag1_tag2". The tag of word wi is the second tag of state si; s0 and the
lgprob are dropped.
"""
import sys


def convert(line):
    tokens = line.split()
    # Find the "=>" that is followed by exactly n+1 states and the lgprob.
    for i, tok in enumerate(tokens):
        if tok == "=>" and len(tokens) - i - 1 == i + 2:
            words, states = tokens[:i], tokens[i + 2:-1]
            tags = [s.rsplit("_", 1)[-1] for s in states]
            return " ".join("%s/%s" % (w, t) for w, t in zip(words, tags))
    return ""


def main():
    if len(sys.argv) != 3:
        sys.exit("Usage: conv_format.sh <file1> <file2>")
    with open(sys.argv[1], encoding="utf-8") as fin, \
         open(sys.argv[2], "w", encoding="utf-8") as out:
        for line in fin:
            out.write(convert(line) + "\n")


if __name__ == "__main__":
    main()
