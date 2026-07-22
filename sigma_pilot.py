#!/usr/bin/env python3
"""
Sigma-factory PILOT (handoff §8.4): hunt sigma-realization certificates for the
shortest of the 214 cross-label sigma-pairs among Two-Hump's 550 unsolved
presentations (see RESULTS.md sigma-merge corollary). Every hit, once bridged
to elementary moves and verified, is a publishable class-merger.

Method = the R1 certificate production line (handoff §6.1):
their GS-Sub greedy from member A with watchlist = {sigma-partner B} ∪ AK(3..7),
strict total-length cap = len + 11 (the ratio that found cert_sym_equiv_orphan1).
Raw supermove paths are SAVED ONLY — bridging + ac_verify replay happens
downstream before ANY claim.

v2 findings baked in: (1) reverse-direction hunts are the sigma-mirror image of
forward hunts (empirically identical node counts on all 10 v1 pairs) — only one
direction is run; (2) cap L+11 exhausts without contact on the shortest pairs
(~39k-state closed components), so the cap is now a parameter for staged
escalation sweeps.

Usage: uv run python sigma_pilot.py [n_pairs] [budget_nodes] [cap_bonus]
Appends runs/sigma_pilot.jsonl; hit paths -> runs/sigma_pair_<i>_path.json
"""
import contextlib
import io
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "cached-sources"))
import two_hump_greedy as th

# import executes reverse261's parse + hypothesis tests; silence its output
with contextlib.redirect_stdout(io.StringIO()):
    import reverse261 as rv

N_PAIRS = int(sys.argv[1]) if len(sys.argv) > 1 else 10
BUDGET = int(sys.argv[2]) if len(sys.argv) > 2 else 3_000_000
CAP_BONUS = int(sys.argv[3]) if len(sys.argv) > 3 else 11

SIGMA = {1: 1, 2: -2}
CHAR = {1: "x", -1: "X", 2: "y", -2: "Y"}


def to_str(w):
    return "".join(CHAR[a] for a in w)


def h1(r1, r2):
    return rv.canon(r1, r2, False, False)


# --- build the sigma-pairing on the 550 labeled members -----------------------
by_key = {}
for lab, (r1, r2) in rv.labeled:
    by_key.setdefault(h1(r1, r2), []).append((lab, (r1, r2)))

pairs = {}  # frozenset({keyA,keyB}) -> (labA, A, labB, B)
for lab, (r1, r2) in rv.labeled:
    k = h1(r1, r2)
    sk = h1(rv.gmap(r1, SIGMA), rv.gmap(r2, SIGMA))
    if sk == k:
        continue  # sigma-fixed (intra by construction)
    partner = by_key.get(sk)
    if not partner:
        continue
    plab, pp = partner[0]
    pairs[frozenset((k, sk))] = (lab, (r1, r2), plab, pp)

cross = [(la, a, lb, b) for la, a, lb, b in pairs.values() if la != lb]
intra = len(pairs) - len(cross)
print(f"sigma-pairs: {len(pairs)} (expect 275) | cross-label: {len(cross)} "
      f"(expect 214) | intra: {intra} (expect 61)", flush=True)
assert len(cross) == 214, "pairing does not reproduce the round-6 count — STOP"

cross.sort(key=lambda t: len(t[1][0]) + len(t[1][1]))
AK = {("xyxYXY", "x" * n + "Y" * (n + 1)): f"AK({n})" for n in range(3, 8)}


def hunt(i, tag, A, B, cap, budget):
    a1, a2 = to_str(A[0]), to_str(A[1])
    b1, b2 = to_str(B[0]), to_str(B[1])
    th.counterexamples = dict(AK)
    th.counterexamples[(b1, b2)] = "sigma-partner"
    t0 = time.time()
    solver = th.ACRelatorSolver(a1, a2, max_nodes=budget, max_len=cap,
                                verbose=False, stop_early=True)
    path, nodes, seen = solver.solve()
    rec = {"pair": i, "dir": tag, "start": [a1, a2], "target": [b1, b2],
           "cap": cap, "budget": budget, "hit": path is not None,
           "supermoves": (len(path) - 1) if path else None,
           "nodes": int(nodes), "seen": len(seen),
           # exhaustion = frontier emptied: no hit, every seen state expanded,
           # strictly under budget (round-7 finding 9: all three required)
           "exhausted": (path is None and int(nodes) == len(seen)
                         and int(nodes) < budget),
           "seconds": round(time.time() - t0, 1)}
    print(json.dumps(rec), flush=True)
    if path:
        f = lambda s: s if isinstance(s, str) else th.arr_to_str(s)
        out = os.path.join(HERE, "runs", f"sigma_pair_{i}_{tag}_path.json")
        json.dump([[f(a), f(b)] for a, b in path], open(out, "w"))
        print(f"PATH SAVED -> {out}  (bridge + ac_verify before ANY claim)",
              flush=True)
    with open(os.path.join(HERE, "runs", "sigma_pilot.jsonl"), "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    return path is not None


hits = 0
for i, (la, A, lb, B) in enumerate(cross[:N_PAIRS]):
    L = len(A[0]) + len(A[1])
    cap = L + CAP_BONUS
    print(f"\n=== pair {i}: labels {la} <-> {lb}, len {L}, cap {cap} ===",
          flush=True)
    if hunt(i, f"fwd+{CAP_BONUS}", A, B, cap, BUDGET):
        hits += 1
print(f"\nPILOT DONE  bonus={CAP_BONUS} pairs={min(N_PAIRS,len(cross))} "
      f"hits={hits}", flush=True)
