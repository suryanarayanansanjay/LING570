#!/usr/bin/env python3
"""hw7_cbow_similarity.py: word2vec CBOW similarity on the Brown corpus.

Usage: hw7_cbow_similarity.py <window> <judgment_filename> <output_filename>

The Brown sentences are lowercased, every character that is not a-z or 0-9
is removed, and empty tokens are dropped. A CBOW word2vec model (gensim,
sg=0) is trained with the given window, and the similarity of each word pair
is the cosine similarity of the two word vectors.
"""
import re
import sys

import nltk
from gensim.models import Word2Vec
from scipy.stats import spearmanr

nltk.data.path.append("/corpora/nltk/nltk-data")


def preprocess(sent):
    out = []
    for w in sent:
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


def main():
    if len(sys.argv) != 4:
        sys.exit("Usage: hw7_cbow_similarity.sh <window> <judgment_filename> <output_filename>")
    window = int(sys.argv[1])
    pairs = read_judgments(sys.argv[2])

    sents = [s for s in (preprocess(s) for s in nltk.corpus.brown.sents()) if s]
    # min_count=1 keeps rare test words (e.g. "lad"); one worker and a fixed
    # seed make the result reproducible.
    model = Word2Vec(sents, vector_size=100, window=window, min_count=1, sg=0,
                     workers=1, seed=1)

    system, human = [], []
    with open(sys.argv[3], "w", encoding="utf-8") as out:
        for w1, w2, score in pairs:
            if w1 in model.wv and w2 in model.wv:
                sim = float(model.wv.similarity(w1, w2))
            else:
                sim = 0.0
            out.write("%s,%s:%s\n" % (w1, w2, sim))
            system.append(sim)
            human.append(score)
        out.write("correlation:%s\n" % spearmanr(system, human)[0])


if __name__ == "__main__":
    main()
