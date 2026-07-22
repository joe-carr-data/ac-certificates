#!/usr/bin/env python3
"""
Encode an AC-trivialization problem in TPTP FOF syntax (for E, Vampire, etc).

Same theory as ac_to_prover9.py (Lisitsa's encoding, review-certified sound
and complete for rank-2 AC-equivalence), in portable TPTP:
  m/2 = group multiplication, i/1 = inverse, e = identity,
  p/2 = AC-reachability predicate over (relator1, relator2).

Usage: uv run python ac_to_tptp.py <dataset.txt> <idx>
Writes: prover9/jobs/tptp_<name>_<idx>.p
"""
import os
import sys

import ac_search as s

GEN = {1: "a", 2: "b"}


def word_to_term(w):
    if not w:
        return "e"
    atoms = [GEN[x] if x > 0 else f"i({GEN[-x]})" for x in w]
    term = atoms[-1]
    for atom in reversed(atoms[:-1]):
        term = f"m({atom},{term})"
    return term


TEMPLATE = """% AC-trivializability of {name}[{idx}] — TPTP FOF
% presentation: {pres}
fof(gt_assoc, axiom, ![X,Y,Z]: m(m(X,Y),Z) = m(X,m(Y,Z))).
fof(gt_idl,   axiom, ![X]: m(e,X) = X).
fof(gt_idr,   axiom, ![X]: m(X,e) = X).
fof(gt_invl,  axiom, ![X]: m(i(X),X) = e).
fof(gt_invr,  axiom, ![X]: m(X,i(X)) = e).

fof(ac_inv1,  axiom, ![X,Y]: (p(X,Y) => p(i(X),Y))).
fof(ac_inv2,  axiom, ![X,Y]: (p(X,Y) => p(X,i(Y)))).
fof(ac_mul2,  axiom, ![X,Y]: (p(X,Y) => p(X,m(Y,X)))).
fof(ac_mul1,  axiom, ![X,Y]: (p(X,Y) => p(m(X,Y),Y))).
fof(ac_conj1, axiom, ![X,Y,Z]: (p(X,Y) => p(m(m(i(Z),X),Z),Y))).

fof(triv, conjecture, (p({t1},{t2}) => (p(b,a) | p(a,b)))).
"""


def encode(dataset, idx):
    pres = s.load_presentations(dataset)[idx]
    name = os.path.basename(dataset).split("_")[0]
    out_dir = os.path.join(os.path.dirname(__file__) or ".", "prover9", "jobs")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"tptp_{name}_{idx}.p")
    with open(path, "w") as fh:
        fh.write(TEMPLATE.format(name=name, idx=idx, pres=pres,
                                 t1=word_to_term(pres[0]),
                                 t2=word_to_term(pres[1])))
    print(f"wrote {path}")
    return path


if __name__ == "__main__":
    encode(sys.argv[1], int(sys.argv[2]))
