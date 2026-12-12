#!/usr/bin/env python3
"""fsa_acceptor.py: check which strings are accepted by a DFA.

Usage: fsa_acceptor.py <fsa_filename> <input_filename> <output_filename>

The FSA file has the final state on the first line, and one edge per
line after that, written as (s1 (s2 "sym")). The empty string is *e*.
The first state on the second line is the start state.
"""
import re
import sys

EPS = "*e*"
EDGE_RE = re.compile(r'^\(\s*(\S+)\s*\(\s*(\S+)\s*(.*?)\s*\)\s*\)$')
SYM_RE = re.compile(r'"[^"]*"|\*e\*|\S+')


def clean_symbol(sym):
    """Remove the quotation marks around a symbol (but keep *e* as is)."""
    if sym == EPS:
        return EPS
    return sym.strip('"“”')


def read_fsa(path):
    """Return (start, final, edges), where edges is a list of (from, to, sym)."""
    with open(path, encoding="utf-8") as f:
        lines = [l.strip() for l in f if l.strip()]
    final = lines[0]
    edges = []
    for line in lines[1:]:
        m = EDGE_RE.match(line)
        if not m:
            sys.exit("Error: cannot read the edge: " + line)
        syms = SYM_RE.findall(m.group(3))
        edges.append((m.group(1), m.group(2), clean_symbol(syms[0])))
    start = edges[0][0] if edges else final
    return start, final, edges


def build_dfa(edges):
    """Build the transition table, or return None if the FSA is not a DFA."""
    delta = {}
    for s1, s2, sym in edges:
        if sym == EPS:
            return None
        if (s1, sym) in delta and delta[(s1, sym)] != s2:
            return None
        delta[(s1, sym)] = s2
    return delta


def split_input(line, alphabet):
    """Split an input line into symbols.

    Quoted symbols ("a" "b") and space-separated symbols (a b) are both
    allowed. A single unspaced string like "abb" is split into characters
    if it is not itself a symbol of the FSA.
    """
    if '"' in line:
        return re.findall(r'"([^"]*)"', line)
    tokens = line.split()
    if tokens == [EPS]:
        return []
    if len(tokens) == 1 and tokens[0] not in alphabet:
        return list(tokens[0])
    return tokens


def accepts(delta, start, final, symbols):
    state = start
    for sym in symbols:
        if (state, sym) not in delta:
            return False
        state = delta[(state, sym)]
    return state == final


def main():
    if len(sys.argv) != 4:
        sys.exit("Usage: fsa_acceptor.sh <fsa_filename> <input_filename> <output_filename>")
    start, final, edges = read_fsa(sys.argv[1])
    delta = build_dfa(edges)
    if delta is None:
        print("Error: the input FSA is not a DFA")
        sys.exit(1)
    alphabet = {sym for _, sym in delta}
    with open(sys.argv[2], encoding="utf-8") as fin, \
         open(sys.argv[3], "w", encoding="utf-8") as fout:
        for line in fin:
            line = line.rstrip("\r\n")
            result = accepts(delta, start, final, split_input(line, alphabet))
            fout.write("%s => %s\n" % (line, "yes" if result else "no"))


if __name__ == "__main__":
    main()
