#!/usr/bin/env python3
"""viterbi.py: find the most probable state sequence with an HMM.

Usage: viterbi.py <inputhmm_filename> <test_filename> <output_filename>

The HMM is a state-emission HMM (symbols are emitted by the to-states) in
the Hw4 format. Each test line is a sequence of observations o1 ... on; the
output line is "o1 ... on => s0 s1 ... sn lgprob", where s0 is the initial
state and lgprob = lg P(o1 ... on, s0 ... sn) (base 10).

A symbol that never appears in the HMM is replaced by <unk>. The HMM is
used as it is: a missing transition or emission line means probability 0.
"""
import math
import sys
from collections import defaultdict

UNK = "<unk>"


class HMM:
    """HMM with log10 probabilities stored sparsely.

    init[s]          = lg P(s as the initial state)
    trans_in[s2]     = list of (s1, lg P(s2 | s1)), the transitions into s2
    emiss_by_sym[w]  = {s: lg P(w | s)}, the states that can emit w
    """

    def __init__(self, path):
        self.init = {}
        self.trans_in = defaultdict(list)
        self.emiss_by_sym = defaultdict(dict)
        self.read(path)

    def read(self, path):
        section = None
        with open(path, encoding="utf-8") as f:
            for line in f:
                text = line.split("##", 1)[0]
                parts = text.split()
                if not parts:
                    continue
                if parts[0].startswith("\\"):
                    section = parts[0][1:]
                    continue
                if section not in ("init", "transition", "emission"):
                    continue
                n = 1 if section == "init" else 2
                try:
                    prob = float(parts[n])
                except (IndexError, ValueError):
                    continue
                if not 0.0 <= prob <= 1.0:
                    sys.stderr.write("warning: prob is not in [0,1] range: %s\n" % line.rstrip("\n"))
                    continue
                if prob == 0.0:
                    continue  # an impossible event; same as having no line
                lg = math.log10(prob)
                if section == "init":
                    self.init[parts[0]] = lg
                elif section == "transition":
                    self.trans_in[parts[1]].append((parts[0], lg))
                else:
                    self.emiss_by_sym[parts[1]][parts[0]] = lg

    def decode(self, observ):
        """Return (best state sequence, lgprob), or (None, -inf) if no path exists."""
        delta = dict(self.init)
        backptrs = []
        for o in observ:
            emitters = self.emiss_by_sym.get(o if o in self.emiss_by_sym else UNK, {})
            new_delta, back = {}, {}
            for s2, lg_emit in emitters.items():
                best, best_prev = -math.inf, None
                for s1, lg_trans in self.trans_in.get(s2, ()):
                    if s1 in delta:
                        score = delta[s1] + lg_trans
                        if score > best:
                            best, best_prev = score, s1
                if best_prev is not None:
                    new_delta[s2] = best + lg_emit
                    back[s2] = best_prev
            if not new_delta:
                return None, -math.inf
            delta = new_delta
            backptrs.append(back)

        last = max(delta, key=delta.get)
        path = [last]
        for back in reversed(backptrs):
            path.append(back[path[-1]])
        path.reverse()
        return path, delta[last]


def main():
    if len(sys.argv) != 4:
        sys.exit("Usage: viterbi.sh <inputhmm_filename> <test_filename> <output_filename>")
    hmm = HMM(sys.argv[1])
    with open(sys.argv[2], encoding="utf-8") as fin, \
         open(sys.argv[3], "w", encoding="utf-8") as out:
        for line in fin:
            observ = line.split()
            path, lgprob = hmm.decode(observ)
            states = " ".join(path) if path else "*none*"
            out.write("%s => %s %s\n" % (" ".join(observ), states, repr(lgprob)))


if __name__ == "__main__":
    main()
