#!/usr/bin/env python3
"""
Expand a bridge-hunt supermove path into an elementary-move EQUIVALENCE
certificate to a named target presentation (here: AK(3)), and verify it.

Unlike expand_twohump (which builds trivialization certs ending at trivial),
this builds an AC_equivalence cert: terminal must lie in the target's orbit.

Usage: uv run python expand_bridge.py <path.json> <start> <target> [max_len] [max_nodes]
  names in {3,4,1,2,5,6,ak3}; max_len = per-relator bound for the per-hop BFS
  (round-10 finding 3: must be >= the longest relator on the path, default 24),
  max_nodes = per-hop BFS budget (default 400k).
"""
import json
import sys

import ac_verify as ac
import expand_twohump as ex

C2I = {"x": 1, "X": -1, "y": 2, "Y": -2}


def MS(n, w):
    r1 = ac.freered([-1] + [2] * n + [1] + [-2] * (n + 1))
    r2 = ac.freered([-1] + [C2I[c] for c in w])
    return (r1, r2)


NAMED = {
    1: MS(2, "XXYxxy"), 2: MS(2, "XXYxxY"),
    3: MS(3, "yxxy"),   4: MS(3, "YxxY"),
    5: MS(2, "yxxyXX"), 6: MS(2, "yxxYXX"),
    "ak3": (ac.freered([C2I[c] for c in "xyxYXY"]),
            ac.freered([C2I[c] for c in "xxxYYYY"])),
}


def main(path_file, start_name, target_name, max_len=24, max_nodes=400_000):
    start_name = int(start_name) if start_name.isdigit() else start_name
    target_name = int(target_name) if target_name.isdigit() else target_name
    states = [ex.str_state(st) for st in json.load(open(path_file))]
    start = tuple(tuple(r) for r in NAMED[start_name])
    target = NAMED[target_name]
    longest = max(max(len(r1), len(r2)) for r1, r2 in states)
    if longest > max_len:
        print(f"WARNING: path has relator length {longest} > max_len "
              f"{max_len}; bridging may FAIL spuriously — raise max_len")

    ledger, cur = [], start
    b0, cur = ex.bridge(start, states[0], max_len, max_nodes)
    if b0 is None:
        print("FAILED: start -> path state 0"); return 1
    ledger += b0
    exps = []
    for k in range(1, len(states)):
        br, cur = ex.bridge(cur, states[k], max_len, max_nodes)
        if br is None:
            print(f"FAILED at hop {k-1}"); return 1
        exps.append(len(br)); ledger += br
    # final: bridge current into the exact target orbit
    bf, cur = ex.bridge(cur, (tuple(target[0]), tuple(target[1])),
                        max_len, max_nodes)
    if bf is None:
        print("FAILED: last state -> target orbit"); return 1
    ledger += bf

    term = [list(r) for r in cur]
    cert = {"generators": 2, "claim": "AC_equivalence",
            "initial": [list(r) for r in start],
            "target": [list(target[0]), list(target[1])],
            "reached": term, "moves": ledger}
    ok, msg = ac.verify_equivalence(cert)
    print(f"hops: {len(exps)}, elementary moves total: {len(ledger)}")
    print(f"verifier: {msg}")
    if ok:
        out = path_file.replace("runs/", "certs/").replace(
            "_path.json", "_cert.json").replace("bridge_", "cert_bridge_")
        json.dump(cert, open(out, "w"))
        print(f"-> {out}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2], sys.argv[3],
                  int(sys.argv[4]) if len(sys.argv) > 4 else 24,
                  int(sys.argv[5]) if len(sys.argv) > 5 else 400_000))
