#!/usr/bin/env python3
"""hw7_dist_similarity.py: count-based distributional similarity on the Brown corpus.

Usage: hw7_dist_similarity.py <window> <weighting> <judgment_filename> <output_filename>

The corpus is lowercased, every character that is not a-z or 0-9 is removed,
and tokens that become empty (punctuation) are dropped. The corpus is then
treated as one long sequence of words. A word's vector counts the words that
occur within <window> positions before or after it. With PMI weighting, each
count is replaced by positive PMI:
  PPMI(w, c) = max(0, log2( P(w, c) / (P(w) P(c)) ))
where all the probabilities come from the co-occurrence counts.
"""
import math
import re
import sys
from collections import Counter

import nltk
from scipy.stats import spearmanr

nltk.data.path.append("/corpora/nltk/nltk-data")


def preprocess(words):
    out = []
    for w in words:
        w = re.sub(r"[^a-z0-9]", "", w.lower())
        if w:
            out.append(w)
    return out


def read_judgments(path):
    pairs = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split(",")
            if len(parts) == 3:
                pairs.append((parts[0], parts[1], float(parts[2])))
    return pairs


def count_vectors(corpus, targets, window):
    """Return co-occurrence Counters for the target words, and the row sums for all words.

    The window is symmetric, so count(w, c) = count(c, w), and the column sum
    of a context word equals its row sum. The row sum of a word is the number
    of context positions around all its occurrences.
    """
    n = len(corpus)
    vectors = {t: Counter() for t in targets}
    row_sum = Counter()
    for i, w in enumerate(corpus):
        lo, hi = max(0, i - window), min(n, i + window + 1)
        row_sum[w] += (hi - lo) - 1
        if w in vectors:
            vec = vectors[w]
            for j in range(lo, hi):
                if j != i:
                    vec[corpus[j]] += 1
    return vectors, row_sum


def ppmi(vec, w, row_sum, total):
    weighted = {}
    for c, count in vec.items():
        value = math.log2(count * total / (row_sum[w] * row_sum[c]))
        if value > 0:
            weighted[c] = value
    return weighted


def cosine(u, v):
    dot = sum(x * v[k] for k, x in u.items() if k in v)
    norm = math.sqrt(sum(x * x for x in u.values())) * math.sqrt(sum(x * x for x in v.values()))
    return dot / norm if norm else 0.0


def top_features(vec, k=10):
    return sorted(vec.items(), key=lambda x: -x[1])[:k]


def main():
    if len(sys.argv) != 5:
        sys.exit("Usage: hw7_dist_similarity.sh <window> <weighting> <judgment_filename> <output_filename>")
    window, weighting = int(sys.argv[1]), sys.argv[2].upper()
    if weighting not in ("FREQ", "PMI"):
        sys.exit("weighting must be FREQ or PMI")
    pairs = read_judgments(sys.argv[3])
    targets = {w for w1, w2, _ in pairs for w in (w1, w2)}

    corpus = preprocess(nltk.corpus.brown.words())
    vectors, row_sum = count_vectors(corpus, targets, window)
    total = sum(row_sum.values())

    if weighting == "PMI":
        weights = {w: ppmi(vectors[w], w, row_sum, total) for w in targets}
    else:
        weights = {w: {c: float(n) for c, n in vectors[w].items()} for w in targets}

    system, human = [], []
    with open(sys.argv[4], "w", encoding="utf-8") as out:
        for w1, w2, score in pairs:
            for w in (w1, w2):
                feats = " ".join("%s:%s" % (c, x) for c, x in top_features(weights[w]))
                out.write("%s: %s\n" % (w, feats))
            sim = cosine(weights[w1], weights[w2])
            out.write("%s,%s:%s\n" % (w1, w2, sim))
            system.append(sim)
            human.append(score)
        out.write("correlation:%s\n" % spearmanr(system, human)[0])


if __name__ == "__main__":
    main()
