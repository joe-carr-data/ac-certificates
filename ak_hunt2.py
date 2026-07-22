#!/usr/bin/env python3
"""
AK(3)-hub hunt, BREADTH-FIRST BY CAP (fast-verdict schedule).

Hits are fast (greedy stop-early); misses burn to budget. So test ALL quartet
forms at the smallest cap first, then escalate only the missers. Surfaces any
cheap hit across the whole quartet before spending big on any single form.

Forms: 1,2 = Shehper's remaining MS(2) AK(3)-claims; 5,6 = holdouts.
(form 1 already exhausted clean at cap 24 -> skipped.) Budget 1.5M (a miss at
1.5M is as inconclusive as at 3M for these; lower budget = faster cycling).

Usage: uv run python ak_hunt2.py
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "cached-sources"))
import two_hump_greedy as th

BUDGET = 1_500_000
CAPS = [24, 28, 32]
FORMS = {1: th.MS(2, "XXYxxy"), 2: th.MS(2, "XXYxxY"),
         5: th.MS(2, "yxxyXX"), 6: th.MS(2, "yxxYXX")}
SKIP = {(1, 24)}  # already exhausted clean
AK = {("xyxYXY", "x" * n + "Y" * (n + 1)): f"AK({n})" for n in range(3, 8)}
ck = th.canonical_pair_str
AK_KEYS = {ck(*k): v for k, v in AK.items()}

done = set()  # forms already solved -> AK
for cap in CAPS:
    for name in (2, 1, 6, 5):
        if name in done or (name, cap) in SKIP:
            continue
        a1, a2 = FORMS[name]
        th.counterexamples = dict(AK)
        t0 = time.time()
        solver = th.ACRelatorSolver(a1, a2, max_nodes=BUDGET, max_len=cap,
                                    verbose=False, stop_early=True)
        path, nodes, seen = solver.solve()
        hitc = None
        if path is not None:
            end = path[-1]
            es = end if isinstance(end[0], str) else (th.arr_to_str(end[0]),
                                                      th.arr_to_str(end[1]))
            hitc = AK_KEYS.get(ck(*es), "?")
        rec = {"form": name, "cap": cap, "budget": BUDGET,
               "hit": path is not None, "hit_class": hitc,
               "supermoves": (len(path) - 1) if path else None,
               "nodes": int(nodes), "seen": len(seen),
               "exhausted": (path is None and int(nodes) == len(seen)
                             and int(nodes) < BUDGET),
               "seconds": round(time.time() - t0, 1)}
        print(json.dumps(rec), flush=True)
        if path is not None:
            f = lambda s: s if isinstance(s, str) else th.arr_to_str(s)
            out = os.path.join(HERE, "runs", f"ak_from_{name}_path.json")
            json.dump([[f(p), f(q)] for p, q in path], open(out, "w"))
            print(f"  PATH SAVED -> {out}  (expand_bridge + ac_verify next)",
                  flush=True)
            done.add(name)
        with open(os.path.join(HERE, "runs", "ak_hunt2.jsonl"), "a") as fh:
            fh.write(json.dumps(rec) + "\n")
print(f"\nAK HUNT2 DONE  solved_to_AK={sorted(done)}", flush=True)
