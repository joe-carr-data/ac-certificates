#!/usr/bin/env python3
"""
V2 Prover9 encoding — post-review enriched variant.

Changes vs ac_to_prover9.py (all review-sanctioned, soundness preserved since
every added rule is DERIVABLE in the AC closure — they cut proof depth, which
is what killed unguided saturation):
  + second-relator conjugation      P(x,y) -> P(x,(z' * y) * z)
  + explicit swap                   P(x,y) -> P(y,x)
  + inverse-multiplications         P(x,y) -> P(x * y',y) and P(x,y * x')
  + widened goal: trivial OR AK(3) — reaching AK(3) from an orphan is itself
    a publishable structural result (removes it as an independent candidate).

Usage: uv run python ac_to_prover9_v2.py <dataset.txt> <idx> [max_seconds]
Writes: prover9/jobs/p9v2_<name>_<idx>.in
"""
import os
import sys

from ac_to_prover9 import word_to_term
import ac_search as s

# AK(3) = <a,b | a^3 b^-4, a b a b^-1 a^-1 b^-1>
AK3_R1 = word_to_term([1, 1, 1, -2, -2, -2, -2])
AK3_R2 = word_to_term([1, 2, 1, -2, -1, -2])

TEMPLATE = """% V2 enriched AC encoding — {name}[{idx}]
% presentation: {pres}
assign(max_seconds, {max_seconds}).
assign(max_megs, 12000).

formulas(assumptions).
e * x = x.
x * e = x.
x' * x = e.
x * x' = e.
(x * y) * z = x * (y * z).

P(x,y) -> P(x',y).
P(x,y) -> P(x,y').
P(x,y) -> P(x,y * x).
P(x,y) -> P(x * y,y).
P(x,y) -> P(x,y * x').
P(x,y) -> P(x * y',y).
P(x,y) -> P((z' * x) * z,y).
P(x,y) -> P(x,(z' * y) * z).
P(x,y) -> P(y,x).
end_of_list.

formulas(goals).
P({t1}, {t2}) -> P(b,a) | P(a,b) | P({ak1}, {ak2}).
end_of_list.
"""


def encode(dataset, idx, max_seconds=600):
    pres = s.load_presentations(dataset)[idx]
    name = os.path.basename(dataset).split("_")[0]
    out_dir = os.path.join(os.path.dirname(__file__) or ".", "prover9", "jobs")
    path = os.path.join(out_dir, f"p9v2_{name}_{idx}.in")
    with open(path, "w") as fh:
        fh.write(TEMPLATE.format(name=name, idx=idx, pres=pres,
                                 max_seconds=max_seconds,
                                 t1=word_to_term(pres[0]),
                                 t2=word_to_term(pres[1]),
                                 ak1=AK3_R1, ak2=AK3_R2))
    print(f"wrote {path}")
    return path


if __name__ == "__main__":
    encode(sys.argv[1], int(sys.argv[2]),
           int(sys.argv[3]) if len(sys.argv) > 3 else 600)
