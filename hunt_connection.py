#!/usr/bin/env python3
"""
Cross-connection hunt: run Two-Hump GS-Sub from each orphan, with the
counterexample watch-list patched to EXCLUDE the start's own class and include
every other open/candidate class. Any hit = an AC-equivalence discovery
(bridged + verified downstream, as with cert_sym_equiv_orphan1).

From idx0: watch idx1 (= symmetric classical, proven equivalent), AK(n).
From idx1: watch idx0, AK(n).
Also from AK(3): watch idx0, idx1 (an AK(3)~orphan link would be seismic).

Usage: uv run python hunt_connection.py <start> <max_nodes> <cap>
       start ∈ {idx0, idx1, ak3}
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "cached-sources"))
import two_hump_greedy as th

HERE = os.path.dirname(os.path.abspath(__file__))

FORMS = {
    "idx0": th.MS(2, "yxxyXX"),
    "idx1": th.MS(2, "yxxYXX"),
    "sym":  ("XyyxYYY", "YxxyXXX"),
    "ak3":  ("xxxYYYY", "xyxYXY"),
}
AK = {("xyxYXY", "x" * n + "Y" * (n + 1)): f"AK({n})" for n in range(3, 8)}


def watchlist(start):
    w = dict(AK)
    for k, v in FORMS.items():
        if k == start or (start == "idx1" and k == "sym") \
           or (start == "sym" and k == "idx1"):
            continue  # exclude own class (idx1 ~ sym proven equivalent)
        if k != "ak3":  # AK covered by the AK dict
            w[FORMS[k]] = f"target:{k}"
    return w


def main(start, max_nodes, cap):
    r1, r2 = FORMS[start]
    th.counterexamples = watchlist(start)   # patch module-level watch dict
    print(f"start={start} ({r1},{r2}) cap={cap} nodes={max_nodes}")
    print(f"watching: {list(th.counterexamples.values())}", flush=True)
    t0 = time.time()
    solver = th.ACRelatorSolver(r1, r2, max_nodes=max_nodes, max_len=cap,
                                verbose=False, stop_early=True)
    path, nodes, seen = solver.solve()
    dt = round(time.time() - t0, 1)
    rec = {"start": start, "cap_total_strict": cap, "max_nodes": max_nodes,
           "hit": path is not None,
           "supermoves": (len(path) - 1) if path else None,
           "nodes": int(nodes), "seen": len(seen), "seconds": dt}
    print(json.dumps(rec), flush=True)
    if path:
        f = lambda a: a if isinstance(a, str) else th.arr_to_str(a)
        out = os.path.join(HERE, "runs",
                           f"hunt_{start}_cap{cap}_path.json")
        json.dump([[f(a), f(b)] for a, b in path], open(out, "w"))
        print(f"PATH SAVED -> {out}  (bridge+verify before ANY claim)")
    with open(os.path.join(HERE, "runs", "hunt_manifest.jsonl"), "a") as f:
        f.write(json.dumps(rec) + "\n")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
