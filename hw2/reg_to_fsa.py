#!/usr/bin/env python3
"""reg_to_fsa.py: convert a right-regular grammar into an FSA.

Usage: reg_to_fsa.py <input_filename> <output_filename>

Each grammar rule is on its own line, as "A t B" (A => t B) or "A t"
(A => t), where t may be *e*. The left-hand side of the first rule is the
start symbol. The output FSA uses the same format as fsa_acceptor.py.

Construction: every non-terminal becomes a state, the start symbol is the
start state, and one new state is added as the only final state.
  A t B  ->  edge from A to B with symbol t
  A t    ->  edge from A to the final state with symbol t
"""
import sys

EPS = "*e*"


def read_rules(path):
    rules = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            tokens = [t for t in line.split() if t not in ("=>", "->")]
            if not tokens:
                continue
            if len(tokens) not in (2, 3):
                sys.exit("Error: cannot read the rule: " + line.strip())
            lhs, term = tokens[0], tokens[1]
            if term != EPS:
                term = term.strip('"“”')
            rhs = tokens[2] if len(tokens) == 3 else None
            rules.append((lhs, term, rhs))
    return rules


def final_state_name(rules):
    """Pick a name for the new final state that is not a non-terminal."""
    names = {lhs for lhs, _, _ in rules} | {rhs for _, _, rhs in rules if rhs}
    final = "F"
    while final in names:
        final += "_"
    return final


def format_edge(s1, s2, term):
    sym = EPS if term == EPS else '"%s"' % term
    return "(%s (%s %s))" % (s1, s2, sym)


def main():
    if len(sys.argv) != 3:
        sys.exit("Usage: reg_to_fsa.sh <input_filename> <output_filename>")
    rules = read_rules(sys.argv[1])
    final = final_state_name(rules)
    with open(sys.argv[2], "w", encoding="utf-8") as out:
        out.write(final + "\n")
        # Rules are written in the original order, so the first edge starts
        # from the start symbol and it becomes the start state.
        for lhs, term, rhs in rules:
            out.write(format_edge(lhs, rhs if rhs else final, term) + "\n")


if __name__ == "__main__":
    main()
