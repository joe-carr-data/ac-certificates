#!/usr/bin/env python3
"""
BRIDGE HUNT toward the UNCONDITIONAL six-way collapse (ADHD Cluster-1 plan).

The six hard length-14 Miller-Schupp presentations, indexed:
  1 = MS(2, x^-2 y^-1 x^2 y)     (= classical P1 up to rotation)   Shehper:"AK(3)"
  2 = MS(2, x^-2 y^-1 x^2 y^-1)                                     Shehper:"AK(3)"
  3 = MS(3, y x^2 y)                                                Shehper:"AK(3)"
  4 = MS(3, y^-1 x^2 y^-1)                                          Shehper:"AK(3)"
  5 = MS(2, y x^2 y x^-2)        (holdout, = P3)
  6 = MS(2, y x^2 y^-1 x^-2)     (holdout, = P2)

PROVEN sigma-pair edges (certificates already in certs/): 1~6, 2~5.
Missing bridges to connect all six into ONE cluster (spanning tree = 3 edges):
  (A) 3~4  -- the untried sigma-pair (should fall to the same method)
  (B) 1~2  -- between-pair link, differ by one trailing letter (cheapest prior)
  (C) cross-family {3,4}<->quartet  -- the RISKY one (MS(3) vs MS(2))

Any hit is a SUPERMOVE path only; it must be expanded (expand_twohump) and
replayed through ac_verify before it counts as a certificate.

Usage: uv run python bridge_hunt.py [budget_nodes] [cap_bonus_csv]
Appends runs/bridge_hunt.jsonl; hit paths -> runs/bridge_<a>_<b>_path.json
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "cached-sources"))
import two_hump_greedy as th

BUDGET = int(sys.argv[1]) if len(sys.argv) > 1 else 3_000_000
BONUSES = [int(b) for b in (sys.argv[2].split(",") if len(sys.argv) > 2
                            else ["10", "14", "18"])]

SIX = {
    1: th.MS(2, "XXYxxy"),
    2: th.MS(2, "XXYxxY"),
    3: th.MS(3, "yxxy"),
    4: th.MS(3, "YxxY"),
    5: th.MS(2, "yxxyXX"),
    6: th.MS(2, "yxxYXX"),
}
AK = {("xyxYXY", "x" * n + "Y" * (n + 1)): f"AK({n})" for n in range(3, 8)}

# ordered by prior cheapness: sigma-pair, one-letter between-pair, both-holdout
# between-pair, then the risky cross-family links (also watch AK on those).
BRIDGES = [
    (3, 4, "sigma-pair-untried"),
    (1, 2, "between-pair-one-letter"),
    (6, 5, "between-pair-holdouts"),
    (2, 3, "cross-family-risky"),
    (1, 3, "cross-family-risky"),
]


def hunt(a, b, tag, cap, budget):
    a1, a2 = SIX[a]
    b1, b2 = SIX[b]
    th.counterexamples = dict(AK)
    th.counterexamples[(b1, b2)] = f"target:{b}"
    t0 = time.time()
    solver = th.ACRelatorSolver(a1, a2, max_nodes=budget, max_len=cap,
                                verbose=False, stop_early=True)
    path, nodes, seen = solver.solve()
    hit_name = None
    if path is not None:
        key = th.canonical_pair_str(*(path[-1] if isinstance(path[-1][0], str)
                                      else (th.arr_to_str(path[-1][0]),
                                            th.arr_to_str(path[-1][1]))))
        hit_name = th.counterexamples.get(key, "?")
    rec = {"bridge": f"{a}->{b}", "tag": tag, "cap_total": cap,
           "budget": budget, "hit": path is not None, "hit_class": hit_name,
           "supermoves": (len(path) - 1) if path else None,
           "nodes": int(nodes), "seen": len(seen),
           "exhausted": (path is None and int(nodes) == len(seen)
                         and int(nodes) < budget),
           "seconds": round(time.time() - t0, 1)}
    print(json.dumps(rec), flush=True)
    if path is not None:
        f = lambda s: s if isinstance(s, str) else th.arr_to_str(s)
        out = os.path.join(HERE, "runs", f"bridge_{a}_{b}_path.json")
        json.dump([[f(p), f(q)] for p, q in path], open(out, "w"))
        print(f"  PATH SAVED -> {out}  (expand + ac_verify before ANY claim)",
              flush=True)
    with open(os.path.join(HERE, "runs", "bridge_hunt.jsonl"), "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    return path is not None


hits = []
for a, b, tag in BRIDGES:
    for bonus in BONUSES:
        cap = 14 + bonus
        print(f"\n=== bridge {a}->{b} ({tag}) cap {cap} ===", flush=True)
        if hunt(a, b, tag, cap, BUDGET):
            hits.append((a, b, cap))
            break  # got this bridge; stop escalating its cap
print(f"\nBRIDGE HUNT DONE  hits={hits}", flush=True)
