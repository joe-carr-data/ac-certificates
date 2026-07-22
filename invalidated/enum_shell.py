#!/usr/bin/env python3
"""
Independent bounded-shell enumeration (note §8 item 4 — and, if it reproduces
the isolation results, item 1's closure caveat dissolves too).

OUR move set (elementary AC: conj-by-generator, mul; invert/swap/rotation are
absorbed into the canonical quotient — they are themselves AC-moves, so
class-BFS is sound for component/isolation questions), strict total-length
cap. No Two-Hump code anywhere in this path.

Canonical key: min over {relator swap} x {invert r1} x {invert r2} x
{all rotations of each relator} of the state tuple.

Checks: does the component contain the trivial class, AK(3..7), the other
orphan's class?

Usage: uv run python enum_shell.py <idx0|idx1> [cap=25]
Output: runs/enum_<target>_cap<cap>.json
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def freered(w):
    out = []
    for a in w:
        if out and out[-1] == -a:
            out.pop()
        else:
            out.append(a)
    return out


def minrot(w):
    """Lexicographically minimal rotation of a tuple."""
    if not w:
        return ()
    best = None
    n = len(w)
    ww = w + w
    for i in range(n):
        c = ww[i:i + n]
        if best is None or c < best:
            best = c
    return tuple(best)


def canon(r1, r2):
    best = None
    for a in (tuple(r1), tuple(-x for x in reversed(r1))):
        ma = minrot(a)
        for b in (tuple(r2), tuple(-x for x in reversed(r2))):
            mb = minrot(b)
            for pair in ((ma, mb), (mb, ma)):
                if best is None or pair < best:
                    best = pair
    return best


def neighbors(state, cap):
    """Elementary moves on a representative: conj r_i by g, r_i := r_i.r_j^s.
    (invert/swap/rotation live in the quotient.)"""
    r = [list(state[0]), list(state[1])]
    out = []
    for i in (0, 1):
        for g in (1, -1, 2, -2):
            w = freered([g] + r[i] + [-g])
            if len(w) + len(r[1 - i]) < cap:
                out.append(canon(w, r[1 - i]) if i == 0
                           else canon(r[1 - i], w))
    for i in (0, 1):
        j = 1 - i
        for s in (1, -1):
            rj = r[j] if s == 1 else [-x for x in reversed(r[j])]
            w = freered(r[i] + rj)
            if len(w) + len(r[j]) < cap:
                out.append(canon(w, r[j]) if i == 0 else canon(r[j], w))
    return out


TARGETS = {
    "idx0": ([-1, 2, 2, 1, -2, -2, -2], [-1, 2, 1, 1, 2, -1, -1]),
    "idx1": ([-1, 2, 2, 1, -2, -2, -2], [-1, 2, 1, 1, -2, -1, -1]),
}
TRIVIAL = canon([1], [2])
AK = {f"AK({n})": canon([1] * n + [-2] * (n + 1), [1, 2, 1, -2, -1, -2])
      for n in range(3, 8)}


def main(target, cap=25):
    r1, r2 = TARGETS[target]
    start = canon(freered(r1), freered(r2))
    other = canon(*TARGETS["idx1" if target == "idx0" else "idx0"])
    seen = {start}
    frontier = [start]
    hits = {}
    t0 = time.time()
    while frontier:
        nxt = []
        for st in frontier:
            for ns in neighbors(st, cap):
                if ns in seen:
                    continue
                seen.add(ns)
                nxt.append(ns)
        frontier = nxt
        if len(seen) % 10000 < len(nxt):
            print(f"  {len(seen)} classes, frontier {len(nxt)}, "
                  f"{time.time()-t0:.0f}s", flush=True)
    res = {
        "target": target, "cap_total_strict": cap,
        "component_classes": len(seen),
        "contains_trivial": TRIVIAL in seen,
        "contains_other_orphan": other in seen,
        "contains_AK": {k: (v in seen) for k, v in AK.items()},
        "exhausted": True, "seconds": round(time.time() - t0, 1),
        "implementation": "independent elementary-closure class-BFS "
                          "(no Two-Hump code)",
    }
    print(json.dumps(res, indent=1))
    with open(os.path.join(HERE, "runs", f"enum_{target}_cap{cap}.json"),
              "w") as f:
        json.dump(res, f, indent=1)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 25)
