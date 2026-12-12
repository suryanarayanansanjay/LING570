#!/usr/bin/env python3
"""ngram_count.py: count unigrams, bigrams and trigrams in a corpus.

Usage: ngram_count.py <training_datafilename> <ngram_count_filename>

Each line of the training data is one sentence, already tokenized; tokens
are separated by whitespace. <s> and </s> are added around every sentence.
Output lines are "count<TAB>ngram": unigrams first, then bigrams, then
trigrams. Within each group, lines are sorted by count (highest first),
and ties are broken alphabetically.
"""
import sys
from collections import Counter


def count_ngrams(path):
    counts = [Counter(), Counter(), Counter()]
    with open(path, encoding="utf-8") as f:
        for line in f:
            words = ["<s>"] + line.split() + ["</s>"]
            for n in (1, 2, 3):
                for i in range(len(words) - n + 1):
                    counts[n - 1][" ".join(words[i:i + n])] += 1
    return counts


def main():
    if len(sys.argv) != 3:
        sys.exit("Usage: ngram_count.sh <training_datafilename> <ngram_count_filename>")
    counts = count_ngrams(sys.argv[1])
    with open(sys.argv[2], "w", encoding="utf-8") as out:
        for counter in counts:
            for ngram, c in sorted(counter.items(), key=lambda x: (-x[1], x[0])):
                out.write("%d\t%s\n" % (c, ngram))


if __name__ == "__main__":
    main()
