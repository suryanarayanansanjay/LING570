#!/usr/bin/env python3
"""build_lm.py: build unsmoothed unigram, bigram and trigram models.

Usage: build_lm.py <ngram_count_filename> <lm_filename>

The input is an n-gram count file from ngram_count.sh. Probabilities are
maximum likelihood estimates:
  P1(w)          = c(w) / (total number of unigram tokens)
  P2(w2 | w1)    = c(w1 w2) / c(w1)
  P3(w3 | w1 w2) = c(w1 w2 w3) / c(w1 w2)
The output is in the modified ARPA format; logprob is base 10. Only
n-grams with a non-zero count are listed.
"""
import math
import sys


def read_counts(path):
    """Return three lists of (ngram, count), in the order they appear."""
    grams = [[], [], []]
    with open(path, encoding="utf-8") as f:
        for line in f:
            parts = line.split()
            if len(parts) < 2:
                continue
            n = len(parts) - 1
            if n <= 3:
                grams[n - 1].append((" ".join(parts[1:]), int(parts[0])))
    for g in grams:
        g.sort(key=lambda x: (-x[1], x[0]))
    return grams


def main():
    if len(sys.argv) != 3:
        sys.exit("Usage: build_lm.sh <ngram_count_filename> <lm_filename>")
    grams = read_counts(sys.argv[1])
    uni_count = dict(grams[0])
    bi_count = dict(grams[1])
    total = sum(uni_count.values())

    def history_count(n, ngram):
        if n == 1:
            return total
        history = ngram.rsplit(" ", 1)[0]
        return uni_count[history] if n == 2 else bi_count[history]

    with open(sys.argv[2], "w", encoding="utf-8") as out:
        out.write("\\data\\\n")
        for n in (1, 2, 3):
            out.write("ngram %d: type=%d token=%d\n"
                      % (n, len(grams[n - 1]), sum(c for _, c in grams[n - 1])))
        for n in (1, 2, 3):
            out.write("\n\\%d-grams:\n" % n)
            for ngram, c in grams[n - 1]:
                prob = c / history_count(n, ngram)
                out.write("%d %s %s %s\n" % (c, repr(prob), repr(math.log10(prob)), ngram))
        out.write("\n\\end\\\n")


if __name__ == "__main__":
    main()
