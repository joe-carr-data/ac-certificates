#!/usr/bin/env python3
"""
Focused AK(3)-hub hunt (worktree ac-bridge-campaign).

We already certified 3 = MS(3,yx^2y) ~AC~ AK(3). AK(3) is the HUB: if each of
the remaining five hard length-14 MS presentations reaches AK(3), the whole
six-node frontier collapses into AK(3)'s class UNCONDITIONALLY (three of these
five are also Shehper's stated-but-uncertified AK(3) claims; two are the
holdouts, which reach AK(3) only via our proven sigma-edges 1~6, 5~2 — so even
one MS(2) hit closes the quartet).

Hunt each form -> AK(3..7), caps 24/28/32, budget 3M nodes. Hits saved as
supermove paths; expand_bridge.py + ac_verify before ANY claim.

Usage: uv run python ak_hunt.py [budget] [caps_csv]
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "cached-sources"))
import two_hump_greedy as th

BUDGET = int(sys.argv[1]) if len(sys.argv) > 1 else 3_000_000
CAPS = [int(c) for c in (sys.argv[2].split(",") if len(sys.argv) > 2
                         else ["24", "28", "32"])]

SIX = {1: th.MS(2, "XXYxxy"), 2: th.MS(2, "XXYxxY"),
       4: th.MS(3, "YxxY"), 5: th.MS(2, "yxxyXX"), 6: th.MS(2, "yxxYXX")}
AK = {("xyxYXY", "x" * n + "Y" * (n + 1)): f"AK({n})" for n in range(3, 8)}
ck = th.canonical_pair_str
AK_KEYS = {ck(*k): v for k, v in AK.items()}


def hunt(name, cap, budget):
    a1, a2 = SIX[name]
    th.counterexamples = dict(AK)
    t0 = time.time()
    solver = th.ACRelatorSolver(a1, a2, max_nodes=budget, max_len=cap,
                                verbose=False, stop_early=True)
    path, nodes, seen = solver.solve()
    hitc = None
    if path is not None:
        end = path[-1]
        es = end if isinstance(end[0], str) else (th.arr_to_str(end[0]),
                                                  th.arr_to_str(end[1]))
        hitc = AK_KEYS.get(ck(*es), "?")
    rec = {"form": name, "cap": cap, "budget": budget, "hit": path is not None,
           "hit_class": hitc, "supermoves": (len(path) - 1) if path else None,
           "nodes": int(nodes), "seen": len(seen),
           "exhausted": (path is None and int(nodes) == len(seen)
                         and int(nodes) < budget),
           "seconds": round(time.time() - t0, 1)}
    print(json.dumps(rec), flush=True)
    if path is not None:
        f = lambda s: s if isinstance(s, str) else th.arr_to_str(s)
        out = os.path.join(HERE, "runs", f"ak_from_{name}_path.json")
        json.dump([[f(p), f(q)] for p, q in path], open(out, "w"))
        print(f"  PATH SAVED -> {out}  (expand_bridge + ac_verify next)",
              flush=True)
    with open(os.path.join(HERE, "runs", "ak_hunt.jsonl"), "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    return path is not None


hits = []
for name in (4, 1, 2, 6, 5):   # sigma-mirror of winner first, then MS(2) quartet
    for cap in CAPS:
        print(f"\n=== form {name} -> AK, cap {cap} ===", flush=True)
        if hunt(name, cap, BUDGET):
            hits.append((name, cap))
            break
print(f"\nAK HUNT DONE  hits={hits}", flush=True)
