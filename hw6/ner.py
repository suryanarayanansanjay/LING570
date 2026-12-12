#!/usr/bin/env python3
"""ner.py: named entity recognition for Dutch with a CRF.

Usage: ner.py <train_data_id> <test_data_id> <gazetteerfile> <outfilename>

The data ids are CoNLL-2002 ids such as ned.train and ned.testa, read with
the nltk conll2002 reader (a path to a file in the same format also works).
Each token gets a feature dictionary (see word_features and
token_features), a CRF is trained on the training data, and the output
file gets:
  - the feature dictionaries of the first three test words, one per line
  - one "word<TAB>y_true<TAB>y_pred" line per test word
  - the per-class F1 scores on one line
"""
import os
import string
import sys
from collections import Counter, defaultdict

import nltk
import sklearn_crfsuite
from sklearn.metrics import f1_score

nltk.data.path.append("/corpora/nltk/nltk-data/")

LABELS = ["O", "B-PER", "I-PER", "B-ORG", "I-ORG", "B-LOC", "I-LOC", "B-MISC", "I-MISC"]
DOCSTART = "-DOCSTART-"
# POS tags of function words in the Dutch CoNLL-2002 data. Every other
# tag (N, V, Adj, Adv, Num, Misc) is treated as a content word.
FUNCTION_POS = {"Art", "Prep", "Conj", "Pron", "Punc", "Int"}
PUNCT = set(string.punctuation)


def read_sents(data_id):
    """Return the sentences as lists of (word, pos, ner), without -DOCSTART- lines."""
    if os.path.exists(data_id):
        sents, sent = [], []
        with open(data_id, encoding="latin-1") as f:
            for line in f:
                parts = line.split()
                if parts:
                    sent.append(tuple(parts[:3]))
                elif sent:
                    sents.append(sent)
                    sent = []
        if sent:
            sents.append(sent)
    else:
        sents = nltk.corpus.conll2002.iob_sents(data_id)
    cleaned = []
    for sent in sents:
        sent = [tok for tok in sent if tok[0] != DOCSTART]
        if sent:
            cleaned.append(sent)
    return cleaned


def read_gazetteer(path):
    """Map each word in the gazetteer to its most common NE type."""
    types = defaultdict(Counter)
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t", 1)
            if len(parts) != 2:
                continue
            ne_type, ne_string = parts[0].strip(), parts[1]
            for word in ne_string.split():
                types[word][ne_type] += 1
    return {word: c.most_common(1)[0][0] for word, c in types.items()}


def shape(word):
    """One of 'cap', 'upper', 'lower', 'punc', 'cap_punc'."""
    if all(ch in PUNCT for ch in word):
        return "punc"
    if word[0].isupper() and word[-1] in PUNCT:
        return "cap_punc"
    if word.isupper():
        return "upper"
    if word[0].isupper():
        return "cap"
    return "lower"


def word_features(word, pos, gazetteer):
    """The features of one word, with names ending in "_i"."""
    is_content = pos not in FUNCTION_POS
    return {
        "w_i": word,
        "lower_i": word.lower(),
        "pos_i": pos,
        "digit_i": any(ch.isdigit() for ch in word),
        "shape_i": shape(word),
        "suffix2_i": word[-2:] if len(word) >= 2 else "",
        "suffix3_i": word[-3:] if len(word) >= 3 else "",
        "stem2_i": word[:-2] if len(word) >= 2 else "",
        "stem3_i": word[:-3] if len(word) >= 3 else "",
        "gazetteer_i": gazetteer.get(word, "O") if is_content else "O",
    }


def token_features(sent_feats, sent, i):
    """The full feature dictionary for word i, including the context words."""
    feats = dict(sent_feats[i])
    for offset in (-1, 1, -2, 2):
        j = i + offset
        suffix = "_i%+d" % offset
        if 0 <= j < len(sent):
            for name, value in sent_feats[j].items():
                feats[name[:-2] + suffix] = value
        else:
            boundary = "<s>" if j < 0 else "</s>"
            feats["w" + suffix] = boundary
            feats["pos" + suffix] = boundary
    if i == 0:
        feats["BOS"] = True
    if i == len(sent) - 1:
        feats["EOS"] = True
    return feats


def sent_to_features(sent, gazetteer):
    sent_feats = [word_features(w, p, gazetteer) for w, p, _ in sent]
    return [token_features(sent_feats, sent, i) for i in range(len(sent))]


def main():
    if len(sys.argv) != 5:
        sys.exit("Usage: ner.sh <train_data_id> <test_data_id> <gazetteerfile> <outfilename>")
    train_id, test_id, gaz_path, out_path = sys.argv[1:]
    gazetteer = read_gazetteer(gaz_path)
    train_sents = read_sents(train_id)
    test_sents = read_sents(test_id)

    xtrain = [sent_to_features(s, gazetteer) for s in train_sents]
    ytrain = [[ner for _, _, ner in s] for s in train_sents]
    xtest = [sent_to_features(s, gazetteer) for s in test_sents]
    ytest = [[ner for _, _, ner in s] for s in test_sents]

    crf = sklearn_crfsuite.CRF(algorithm="lbfgs", c1=0.1, c2=0.1, max_iterations=100,
                               all_possible_transitions=True)
    crf.fit(xtrain, ytrain)
    y_pred = crf.predict(xtest)

    words = [w for s in test_sents for w, _, _ in s]
    y_true_flat = [y for sent in ytest for y in sent]
    y_pred_flat = [y for sent in y_pred for y in sent]
    scores = f1_score(y_true_flat, y_pred_flat, average=None, labels=LABELS)

    with open(out_path, "w", encoding="utf-8") as out:
        first_three = [f for sent in xtest for f in sent][:3]
        for feats in first_three:
            out.write(repr(feats) + "\n")
        for word, yt, yp in zip(words, y_true_flat, y_pred_flat):
            out.write("%s\t%s\t%s\n" % (word, yt, yp))
        out.write("\t".join("%s: %s" % (label, score) for label, score in zip(LABELS, scores)) + "\n")


if __name__ == "__main__":
    main()
