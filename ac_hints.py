#!/usr/bin/env python3
"""
Generate a Prover9 job WITH HINTS from a known certificate (or partial path).

Mechanism: replay a certificate, capture every intermediate presentation, and
emit each as a hint clause P(r1, r2). Prover9's hints machinery prioritizes
derived clauses that match hints (the technique behind the Robbins-conjecture
proof), turning blind saturation into guided path-following.

Validation use: hints from an instance's OWN certificate must make the proof
fast — this validates the machinery. Research use: hints mined from SOLVED
NEIGHBOR instances guide open ones (the orphan play).

Usage: uv run python ac_hints.py <dataset.txt> <idx> <cert.json...> [max_seconds]
Writes: prover9/jobs/p9h_<name>_<idx>.in
"""
import json
import os
import sys

import ac_search as s
import ac_verify as ac
from ac_to_prover9 import word_to_term, TEMPLATE


def replay_states(cert):
    """Yield every intermediate (r1, r2) along a certificate's ledger."""
    R = [ac.freered(list(r)) for r in cert["initial"]]
    states = [tuple(tuple(r) for r in R)]
    for mv in cert["moves"]:
        ac.apply_move(R, mv)
        states.append(tuple(tuple(r) for r in R))
    return states


def encode_with_hints(dataset, idx, cert_paths, max_seconds=600):
    pres = s.load_presentations(dataset)[idx]
    name = os.path.basename(dataset).split("_")[0]
    base = TEMPLATE.format(
        name=name, idx=idx, pres=pres, max_seconds=max_seconds,
        t1=word_to_term(pres[0]), t2=word_to_term(pres[1]))

    hints, seen = [], set()
    for cp in cert_paths:
        with open(cp) as f:
            cert = json.load(f)
        for st in replay_states(cert):
            if st in seen:
                continue
            seen.add(st)
            hints.append(f"P({word_to_term(list(st[0]))}, "
                         f"{word_to_term(list(st[1]))}).")

    out_dir = os.path.join(os.path.dirname(__file__) or ".", "prover9", "jobs")
    path = os.path.join(out_dir, f"p9h_{name}_{idx}.in")
    with open(path, "w") as fh:
        fh.write(base)
        fh.write("\nformulas(hints).\n")
        fh.write("\n".join(hints))
        fh.write("\nend_of_list.\n")
    print(f"wrote {path}  ({len(hints)} hint states "
          f"from {len(cert_paths)} certificate(s))")
    return path


if __name__ == "__main__":
    args = sys.argv[1:]
    max_s = int(args[-1]) if args[-1].isdigit() else 600
    certs = [a for a in args[2:] if a.endswith(".json")]
    encode_with_hints(args[0], int(args[1]), certs, max_s)
