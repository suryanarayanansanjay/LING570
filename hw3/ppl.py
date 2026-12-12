#!/usr/bin/env python3
"""ppl.py: compute the perplexity of test data under an interpolated trigram LM.

Usage: ppl.py <lm_filename> <lambda1> <lambda2> <lambda3> <testdata_filename> <output_filename>

For each word w_i (and </s>, but not <s>) the probability is
  P(w_i | w_i-2 w_i-1) = l3 * P3(w_i | w_i-2 w_i-1) + l2 * P2(w_i | w_i-1) + l1 * P1(w_i)
where an n-gram that is not in the LM has probability 0. For the first word
of a sentence the only history is <s>, so the trigram term is 0.
A word that is not in the unigram model is OOV: it is counted and skipped.
"""
import math
import sys


def read_lm(path):
    """Return the unigram, bigram and trigram probabilities from an LM file."""
    probs = [{}, {}, {}]
    n = 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            parts = line.split()
            if not parts:
                continue
            if parts[0].startswith("\\"):
                n = int(parts[0][1]) if parts[0][1:2].isdigit() else 0
                continue
            if n:
                probs[n - 1][" ".join(parts[3:])] = float(parts[1])
    return probs


def fmt(x):
    """Format a number the way the example output does (cut to 10 decimal places)."""
    return str(math.trunc(x * 1e10) / 1e10) if x != -math.inf else "-inf"


def main():
    if len(sys.argv) != 7:
        sys.exit("Usage: ppl.sh <LM_filename> <lambda1> <lambda2> <lambda3> "
                 "<testdata_filename> <output_filename>")
    p1, p2, p3 = read_lm(sys.argv[1])
    l1, l2, l3 = (float(x) for x in sys.argv[2:5])

    total_lgprob = 0.0
    sent_num = word_num = oov_num = 0
    with open(sys.argv[5], encoding="utf-8") as fin, \
         open(sys.argv[6], "w", encoding="utf-8") as out:
        for line in fin:
            tokens = line.split()
            sent_num += 1
            words = ["<s>"] + tokens + ["</s>"]
            out.write("Sent #%d: %s\n" % (sent_num, " ".join(words)))

            sent_lgprob = 0.0
            sent_oov = 0
            for i in range(1, len(words)):
                w = words[i]
                if i == 1:
                    history = words[0]
                else:
                    history = words[i - 2] + " " + words[i - 1]

                if w not in p1:
                    sent_oov += 1
                    out.write("%d: lg P(%s | %s) = -inf (unknown word)\n" % (i, w, history))
                    continue

                bigram = words[i - 1] + " " + w
                prob = l1 * p1[w] + l2 * p2.get(bigram, 0.0)
                if i == 1:
                    seen = bigram in p2
                else:
                    trigram = history + " " + w
                    prob += l3 * p3.get(trigram, 0.0)
                    seen = trigram in p3
                lgprob = math.log10(prob)
                sent_lgprob += lgprob
                out.write("%d: lg P(%s | %s) = %s%s\n"
                          % (i, w, history, fmt(lgprob), "" if seen else " (unseen ngrams)"))

            n_words = len(tokens)
            sent_ppl = 10 ** (-sent_lgprob / (n_words + 1 - sent_oov))
            out.write("1 sentence, %d words, %d OOVs\n" % (n_words, sent_oov))
            out.write("lgprob=%s ppl=%s\n\n\n\n" % (fmt(sent_lgprob), fmt(sent_ppl)))

            word_num += n_words
            oov_num += sent_oov
            total_lgprob += sent_lgprob

        ave_lgprob = total_lgprob / (word_num + sent_num - oov_num)
        out.write("%" * 40 + "\n")
        out.write("sent_num=%d word_num=%d oov_num=%d\n" % (sent_num, word_num, oov_num))
        out.write("lgprob=%s ave_lgprob=%s ppl=%s\n"
                  % (fmt(total_lgprob), repr(ave_lgprob), fmt(10 ** (-ave_lgprob))))


if __name__ == "__main__":
    main()
