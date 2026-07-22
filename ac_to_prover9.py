#!/usr/bin/env python3
"""
Encode an AC-trivialization problem as a Prover9 input file.

Mirrors Alexei Lisitsa's ACTUAL encoding, reverse-engineered from his
published Prover9 proofs (Zenodo 8267429, AITP-2023: MS-2x.proof etc.),
which differs from the paper's schematic presentation:

  - bare binary predicate P(r1, r2) over group terms (no f() wrapper);
  - postfix ' as group inverse (LADR built-in);
  - rules:  P(x,y) -> P(x', y)            invert r1
            P(x,y) -> P(x, y')            invert r2
            P(x,y) -> P(x, y * x)         r2 := r2 . r1
            P(x,y) -> P(x * y, y)         r1 := r1 . r2
            P(x,y) -> P((z' * x) * z, y)  conjugate r1 by ARBITRARY word z
  - goal is one implication: P(target_r1, target_r2) -> P(b,a) | P(a,b).

THEOREM PROVED => the presentation is AC-trivializable (proof steps map
back to AC-moves; extraction via prooftrans, handled separately).

Usage: uv run python ac_to_prover9.py <dataset.txt> <idx> [max_seconds]
Writes: prover9/jobs/p9_<name>_<idx>.in
"""
import os
import sys

import ac_search as s

GEN = {1: "a", 2: "b"}


def word_to_term(w):
    """Relator word (signed ints) -> right-associated LADR term, postfix '."""
    if not w:
        return "e"
    atoms = [GEN[x] if x > 0 else f"{GEN[-x]}'" for x in w]
    term = atoms[-1]
    for atom in reversed(atoms[:-1]):
        term = f"{atom} * ({term})"
    return term


TEMPLATE = """% AC-trivializability of {name}[{idx}]  (Lisitsa encoding, Zenodo 8267429)
% presentation: {pres}
assign(max_seconds, {max_seconds}).
assign(max_megs, 12000).

formulas(assumptions).
% group theory
e * x = x.
x * e = x.
x' * x = e.
x * x' = e.
(x * y) * z = x * (y * z).

% AC-move rules
P(x,y) -> P(x',y).
P(x,y) -> P(x,y').
P(x,y) -> P(x,y * x).
P(x,y) -> P(x * y,y).
P(x,y) -> P((z' * x) * z,y).
end_of_list.

formulas(goals).
P({t1}, {t2}) -> P(b,a) | P(a,b).
end_of_list.
"""


def encode(dataset, idx, max_seconds=600):
    pres = s.load_presentations(dataset)[idx]
    name = os.path.basename(dataset).split("_")[0]
    out_dir = os.path.join(os.path.dirname(__file__) or ".", "prover9", "jobs")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"p9_{name}_{idx}.in")
    with open(path, "w") as fh:
        fh.write(TEMPLATE.format(
            name=name, idx=idx, pres=pres, max_seconds=max_seconds,
            t1=word_to_term(pres[0]), t2=word_to_term(pres[1])))
    print(f"wrote {path}")
    return path


if __name__ == "__main__":
    encode(sys.argv[1], int(sys.argv[2]),
           int(sys.argv[3]) if len(sys.argv) > 3 else 600)
