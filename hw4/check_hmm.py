#!/usr/bin/env python3
"""check_hmm.py: read a state-emission HMM file and check it.

Usage: check_hmm.py <input_hmmfilename> <warning_filename>

Checks that the header numbers match the distributions, and that the
initial probabilities, and the transition and emission probabilities of
each state, sum to 1. Problems are written to the warning file.
"""
import sys

TOLERANCE = 1e-5


class HMM:
    """A state-emission HMM.

    States and symbols are mapped to integer ids (state2id / sym2id, with
    the reverse lists id2state / id2sym), in the order they first appear in
    the file. The probabilities are stored sparsely, since most transitions
    and emissions are 0:
      init[s]      = P(s as the first state)
      trans[s1][s2] = P(s2 | s1)
      emiss[s][w]  = P(w | s)
    where s, s1, s2 are state ids and w is a symbol id. The same tables are
    also needed in reverse for decoding, so emiss_by_sym[w][s] = P(w | s)
    lets a tagger find the states that can emit a given word quickly.
    """

    def __init__(self):
        self.header = {}
        self.state2id, self.id2state = {}, []
        self.sym2id, self.id2sym = {}, []
        self.init = {}
        self.trans = {}
        self.emiss = {}
        self.emiss_by_sym = {}
        self.line_num = {"init": 0, "transition": 0, "emission": 0}
        self.bad_lines = []

    def state_id(self, s):
        if s not in self.state2id:
            self.state2id[s] = len(self.id2state)
            self.id2state.append(s)
        return self.state2id[s]

    def sym_id(self, w):
        if w not in self.sym2id:
            self.sym2id[w] = len(self.id2sym)
            self.id2sym.append(w)
        return self.sym2id[w]

    def read(self, path):
        section = None
        with open(path, encoding="utf-8") as f:
            for line in f:
                parts = line.split()
                if not parts:
                    continue
                if parts[0].startswith("\\"):
                    section = parts[0][1:]
                    continue
                if section is None:
                    if "=" in parts[0]:
                        key, value = parts[0].split("=", 1)
                        self.header[key] = int(value)
                    continue
                self.add_line(section, parts, line.strip())

    def add_line(self, section, parts, line):
        try:
            if section == "init":
                s, prob = self.state_id(parts[0]), float(parts[1])
                self.init[s] = prob
            elif section == "transition":
                s1, s2, prob = self.state_id(parts[0]), self.state_id(parts[1]), float(parts[2])
                self.trans.setdefault(s1, {})[s2] = prob
            elif section == "emission":
                s, w, prob = self.state_id(parts[0]), self.sym_id(parts[1]), float(parts[2])
                self.emiss.setdefault(s, {})[w] = prob
                self.emiss_by_sym.setdefault(w, {})[s] = prob
            else:
                return
        except (IndexError, ValueError):
            self.bad_lines.append(line)
            return
        if not 0.0 <= prob <= 1.0:
            self.bad_lines.append(line)
        self.line_num[section] += 1


def fmt(x):
    return "%g" % x


def check(hmm):
    """Return the lines of the warning file."""
    out = []

    def compare(name, claimed_key, real):
        claimed = hmm.header.get(claimed_key)
        if claimed == real:
            out.append("%s=%d" % (name, real))
        else:
            out.append("warning: different numbers of %s: claimed=%s, real=%d"
                       % (name, claimed, real))

    compare("state_num", "state_num", len(hmm.id2state))
    compare("sym_num", "sym_num", len(hmm.id2sym))
    compare("init_line_num", "init_line_num", hmm.line_num["init"])
    compare("trans_line_num", "trans_line_num", hmm.line_num["transition"])
    compare("emission_line_num", "emiss_line_num", hmm.line_num["emission"])

    for line in hmm.bad_lines:
        out.append("warning: bad line (wrong format or prob not in [0, 1]): %s" % line)

    init_sum = sum(hmm.init.values())
    if abs(init_sum - 1) > TOLERANCE:
        out.append("warning: the init_prob_sum is %s" % fmt(init_sum))
    for s, name in enumerate(hmm.id2state):
        total = sum(hmm.trans.get(s, {}).values())
        if abs(total - 1) > TOLERANCE:
            out.append("warning: the trans_prob_sum for state %s is %s" % (name, fmt(total)))
    for s, name in enumerate(hmm.id2state):
        total = sum(hmm.emiss.get(s, {}).values())
        if abs(total - 1) > TOLERANCE:
            out.append("warning: the emiss_prob_sum for state %s is %s" % (name, fmt(total)))
    return out


def main():
    if len(sys.argv) != 3:
        sys.exit("Usage: check_hmm.sh <input_hmmfilename> <warning_filename>")
    hmm = HMM()
    hmm.read(sys.argv[1])
    with open(sys.argv[2], "w", encoding="utf-8") as out:
        for line in check(hmm):
            out.write(line + "\n")


if __name__ == "__main__":
    main()
