#!/usr/bin/env python3
"""
Round-3 step 2: reproduce the Two-Hump GS-Sub failures on the three open
candidates at exactly 10M nodes, with immutable manifests.

Targets: orphan idx0 = MS(2, yx²yx⁻²), orphan idx1 = MS(2, yx²y⁻¹x⁻²),
and the classical symmetric candidate ⟨x⁻¹y²xy⁻³, y⁻¹x²yx⁻³⟩ (non-MS).

Documented trap (review round 3): their `max_len` is a STRICT cap on TOTAL
relator length (len(r1)+len(r2) < max_len), despite the README describing a
per-relator cap. We run caps 20 and 25 per target.

Runs are SEQUENTIAL to bound memory. Requires real numba (JIT) for speed.
Manifest: gs_sub_manifest.json — solver commit, caps semantics, per-run
(solved?, supermoves, nodes expanded, seen-set size, wall time, stop reason).
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "cached-sources"))
import two_hump_greedy as th

HERE = os.path.dirname(os.path.abspath(__file__))
ACSOLVERX_COMMIT = "6a12515fe1d95178a483b76d5553266e61122417"

TARGETS = {
    "orphan_idx0": th.MS(2, "yxxyXX"),
    "orphan_idx1": th.MS(2, "yxxYXX"),
    "symmetric_classical": ("XyyxYYY", "YxxyXXX"),
}


def run_one(name, r1, r2, max_len, max_nodes):
    t0 = time.time()
    solver = th.ACRelatorSolver(r1, r2, max_nodes=max_nodes, max_len=max_len,
                                verbose=False, stop_early=True)
    path, nodes, seen = solver.solve()
    dt = round(time.time() - t0, 1)
    rec = {"target": name, "r1": r1, "r2": r2,
           "max_len_TOTAL_strict": max_len, "max_nodes": max_nodes,
           "solved": path is not None,
           "supermoves": (len(path) - 1) if path else None,
           "nodes_expanded": int(nodes), "seen_states": len(seen),
           "wall_seconds": dt,
           "stop_reason": "solved" if path else "node_budget"}
    print(json.dumps(rec), flush=True)
    if path:
        out = os.path.join(HERE, "runs", f"gssub_path_{name}_cap{max_len}.json")
        json.dump([[str(r) for r in st] for st in
                   [(th.arr_to_str(a) if not isinstance(a, str) else a,
                     th.arr_to_str(b) if not isinstance(b, str) else b)
                    for a, b in path]], open(out, "w"))
        rec["path_file"] = out
    return rec


def main():
    max_nodes = int(sys.argv[1]) if len(sys.argv) > 1 else 10_000_000
    results = []
    for name, (r1, r2) in TARGETS.items():
        for cap in (20, 25):
            print(f"=== {name} cap={cap} nodes={max_nodes} ===", flush=True)
            results.append(run_one(name, r1, r2, cap, max_nodes))
    manifest = {"date": "2026-07-21", "acsolverx_commit": ACSOLVERX_COMMIT,
                "cap_semantics": "strict cap on TOTAL relator length "
                                 "(len(r1)+len(r2) < max_len)",
                "numba": "real JIT", "runs": results}
    with open(os.path.join(HERE, "runs", "gs_sub_manifest.json"), "w") as f:
        json.dump(manifest, f, indent=1)
    print("manifest written")


if __name__ == "__main__":
    main()
