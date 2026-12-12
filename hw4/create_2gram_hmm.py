#!/usr/bin/env python3
"""create_2gram_hmm.py: build a bigram POS-tagging HMM from tagged text.

Usage: create_2gram_hmm.py <training_datafilename> <output_hmmfilename>

Each training line is "w1/t1 ... wn/tn". Every sentence starts in the
state BOS and ends with </s>/EOS. Probabilities are MLE with no smoothing:
  init:       P(BOS) = 1
  transition: P(t2 | t1) = c(t1 t2) / c(t1 as a from-state)
  emission:   P(w | t)   = c(t emits w) / c(t)
"""
import math
import re
import sys
from collections import defaultdict

BOS, EOS, EOS_WORD = "BOS", "EOS", "</s>"


def split_token(token):
    """Split "word/tag" on the last slash and escape any "/" in the word."""
    word, tag = token.rsplit("/", 1)
    word = re.sub(r"(?<!\\)/", r"\\/", word)
    return word, tag


def count(path):
    trans = defaultdict(lambda: defaultdict(int))
    emiss = defaultdict(lambda: defaultdict(int))
    with open(path, encoding="utf-8") as f:
        for line in f:
            pairs = [split_token(t) for t in line.split()]
            if not pairs:
                continue
            pairs.append((EOS_WORD, EOS))
            prev = BOS
            for word, tag in pairs:
                trans[prev][tag] += 1
                emiss[tag][word] += 1
                prev = tag
    return trans, emiss


def normalize(table):
    """Turn nested counts into sorted (from, to, prob) lines."""
    lines = []
    for a in sorted(table):
        total = sum(table[a].values())
        for b in sorted(table[a]):
            lines.append((a, b, table[a][b] / total))
    return lines


def fmt_line(fields, prob):
    return "\t".join(fields + ["%.10g" % prob, "%.10g" % math.log10(prob)]) + "\n"


def main():
    if len(sys.argv) != 3:
        sys.exit("Usage: create_2gram_hmm.sh <training_datafilename> <output_hmmfilename>")
    trans, emiss = count(sys.argv[1])
    trans_lines = normalize(trans)
    emiss_lines = normalize(emiss)
    states = set(trans) | set(emiss)
    symbols = {w for t in emiss for w in emiss[t]}

    with open(sys.argv[2], "w", encoding="utf-8") as out:
        out.write("state_num=%d\n" % len(states))
        out.write("sym_num=%d\n" % len(symbols))
        out.write("init_line_num=1\n")
        out.write("trans_line_num=%d\n" % len(trans_lines))
        out.write("emiss_line_num=%d\n" % len(emiss_lines))
        out.write("\n\\init\n")
        out.write(fmt_line([BOS], 1.0))
        out.write("\n\n\\transition\n")
        for a, b, p in trans_lines:
            out.write(fmt_line([a, b], p))
        out.write("\n\\emission\n")
        for t, w, p in emiss_lines:
            out.write(fmt_line([t, w], p))


if __name__ == "__main__":
    main()
