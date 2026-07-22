#!/usr/bin/env python3
"""
RAW bounded-shell enumeration — correctness-first replacement for enum_shell.py
(whose class-BFS was caught incomplete by the sym~idx1 completeness test).

States: freely-reduced relator pairs, NO quotient. Moves: exactly ac_verify's
elementary set — invert(2), conj-by-generator(8), mul(4), cycle(all offsets).
Strict total-length cap. Safety cap on states (abort = inconclusive, reported).

Validation gate baked in: for idx1, the run FAILS unless the symmetric
candidate's raw state (some rotation of it) is found in the component.

Usage: uv run python enum_raw.py <idx0|idx1> [cap=25] [max_states=30000000]
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ac_verify as ac
import ac_search as s

HERE = os.path.dirname(os.path.abspath(__file__))
TARGETS = {
    "idx0": ([-1, 2, 2, 1, -2, -2, -2], [-1, 2, 1, 1, 2, -1, -1]),
    "idx1": ([-1, 2, 2, 1, -2, -2, -2], [-1, 2, 1, 1, -2, -1, -1]),
}
def freer(w): return tuple(ac.freered(list(w)))

def neighbors(state, cap):
    out = []
    r = [list(state[0]), list(state[1])]
    for i in (0, 1):
        # invert
        w = tuple(-x for x in reversed(r[i]))
        out.append((w, state[1]) if i == 0 else (state[0], w))
        # conj by each signed generator
        for g in (1, -1, 2, -2):
            w = freer([g] + r[i] + [-g])
            if len(w) + len(r[1-i]) < cap:
                out.append((w, state[1]) if i == 0 else (state[0], w))
        # cycle (all offsets)
        L = len(r[i])
        for k in range(1, L):
            w = freer(r[i][k:] + r[i][:k])
            out.append((w, state[1]) if i == 0 else (state[0], w))
        # mul r_i := r_i . r_j^s
        j = 1 - i
        for sg in (1, -1):
            rj = r[j] if sg == 1 else [-x for x in reversed(r[j])]
            w = freer(r[i] + rj)
            if len(w) + len(r[j]) < cap:
                out.append((w, state[1]) if i == 0 else (state[0], w))
    return out

def main(target, cap=25, max_states=30_000_000):
    r1, r2 = TARGETS[target]
    start = (freer(r1), freer(r2))
    other = TARGETS["idx1" if target == "idx0" else "idx0"]
    other_state = (freer(other[0]), freer(other[1]))
    sym_state = (freer([-1,2,2,1,-2,-2,-2]), freer([-2,1,1,2,-1,-1,-1]))
    trivial_hits, ak_hit, other_hit, sym_hit = 0, False, False, False
    seen = {start}; frontier = [start]; t0 = time.time()
    budget_hit = False
    while frontier:
        nxt = []
        for st in frontier:
            for ns in neighbors(st, cap):
                if ns in seen: continue
                seen.add(ns); nxt.append(ns)
                if ac.is_trivial([list(ns[0]), list(ns[1])], 2): trivial_hits += 1
                if ns == other_state: other_hit = True
                if ns == sym_state: sym_hit = True
        frontier = nxt
        print(f"  {len(seen)} states, frontier {len(nxt)}, {time.time()-t0:.0f}s", flush=True)
        if len(seen) > max_states:
            budget_hit = True; break
    res = {"target": target, "cap": cap, "raw_states": len(seen),
           "exhausted": not budget_hit, "contains_trivial": trivial_hits > 0,
           "contains_other_orphan_exact": other_hit,
           "contains_symmetric_exact": sym_hit,
           "seconds": round(time.time()-t0, 1),
           "moves": "ac_verify elementary set incl. explicit cycles"}
    print(json.dumps(res, indent=1))
    json.dump(res, open(os.path.join(HERE, "runs", f"enumraw_{target}_cap{cap}.json"), "w"), indent=1)
    if target == "idx1" and res["exhausted"] and not sym_hit:
        print("VALIDATION GATE FAILED: sym not found in exhausted idx1 component")
        sys.exit(1)

if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 25,
         int(sys.argv[3]) if len(sys.argv) > 3 else 30_000_000)
