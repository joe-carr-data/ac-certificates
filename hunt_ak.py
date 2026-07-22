#!/usr/bin/env python3
"""Detached AK-link hunt: <start_w> -> AK(n) watchlist. Usage: hunt_ak.py <name> <MS_w> <cap> <nodes>"""
import os
import sys, json, time, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "cached-sources"))
import two_hump_greedy as th
HERE = os.path.dirname(os.path.abspath(__file__))
name, w, cap, nodes = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
th.counterexamples = {("xyxYXY", "x"*n + "Y"*(n+1)): f"AK({n})" for n in range(3, 8)}
start = th.MS(2, w)
t0 = time.time()
solver = th.ACRelatorSolver(*start, max_nodes=nodes, max_len=cap, verbose=False, stop_early=True)
path, n_exp, seen = solver.solve()
res = {"name": name, "w": w, "cap": cap, "budget": nodes, "hit": path is not None,
       "supermoves": (len(path)-1) if path else None, "nodes": int(n_exp),
       "seen": len(seen), "seconds": round(time.time()-t0, 1)}
print(json.dumps(res), flush=True)
if path:
    f = lambda a: a if isinstance(a, str) else th.arr_to_str(a)
    json.dump([[f(a), f(b)] for a, b in path],
              open(os.path.join(HERE, "runs", f"hunt_{name}_AK_path.json"), "w"))
with open(os.path.join(HERE, "runs", "hunt_ak_results.jsonl"), "a") as fh:
    fh.write(json.dumps(res) + "\n")
