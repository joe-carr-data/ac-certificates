#!/usr/bin/env python3
"""
Expand a Two-Hump supermove path into OUR elementary-move currency, verify the
composed ledger with ac_verify, and compare certificate lengths.

Method: their greedy returns a list of presentation states (possibly stored in
a canonicalized form). For each consecutive pair (S_k, S_{k+1}) we run a
goal-directed BFS over ac_verify's elementary move set (invert / conj-by-
generator / mul / cycle) from S_k until S_{k+1} is reached. The concatenation
of all bridges is a complete elementary ledger for the whole path, replayed
through ac_verify as the final arbiter. Bridge lengths are reported per hop, so
the "supermove -> elementary" expansion factor is measured, not assumed.

Currency note (for the note): counts are in OUR move set, where 'cycle' (one
cyclic rotation, any offset) counts as ONE move. Classical AC3-by-generator
accounting would count each rotation as a conjugation; we report both.

Usage: uv run python expand_twohump.py twohump_path_u066.json <dataset> <idx>
"""
import collections
import json
import sys

import ac_search as s
import ac_verify as ac

C2I = {"x": 1, "X": -1, "y": 2, "Y": -2}


def str_state(st):
    return tuple(tuple(C2I[c] for c in r) for r in st)


def orbit(state):
    """Symmetry orbit of a canonical state: relator swap x inversions x
    rotations — all cheaply AC-implementable, so reaching ANY member of the
    orbit is equivalent for bridging purposes."""
    r1, r2 = state
    out = set()
    for a in (list(r1), [-x for x in reversed(r1)]):
        for b in (list(r2), [-x for x in reversed(r2)]):
            for ka in range(max(len(a), 1)):
                ra = tuple(a[ka:] + a[:ka])
                for kb in range(max(len(b), 1)):
                    rb = tuple(b[kb:] + b[:kb])
                    out.add((ra, rb))
                    out.add((rb, ra))
    return out


def bridge(a, b, max_len=24, max_nodes=400_000):
    """Goal-directed BFS from state a to ANY member of b's symmetry orbit.
    Returns (moves, reached_member) or (None, None)."""
    targets = orbit(b)
    if a in targets:
        return [], a
    frontier = collections.deque([a])
    parent = {a: None}
    nodes = 0
    while frontier and nodes < max_nodes:
        state = frontier.popleft()
        nodes += 1
        neigh = list(s.neighbors(state, max_len))
        # add cycle moves (not in s.neighbors): all rotations of each relator
        for i in range(s.N_GEN):
            L = len(state[i])
            for k in range(1, L):
                mv = ["cycle", i, k]
                ns = s.apply_immutable(state, mv)
                neigh.append((mv, ns))
        for mv, ns in neigh:
            if ns in parent:
                continue
            parent[ns] = (state, mv)
            if ns in targets:
                moves = []
                cur = ns
                while parent[cur] is not None:
                    prev, m = parent[cur]
                    moves.append(m)
                    cur = prev
                moves.reverse()
                return moves, ns
            frontier.append(ns)
    return None, None


def main(path_file, dataset, idx):
    states = [str_state(st) for st in json.load(open(path_file))]
    pres = s.load_presentations(dataset)[idx]
    start = tuple(tuple(ac.freered(list(r))) for r in pres)

    # walk THEIR path but track OUR actual state: each hop bridges our current
    # state to any symmetry-orbit member of their next canonical state, then
    # continues from the member actually reached.
    ledger = []
    cur = start
    b0, cur2 = bridge(start, states[0])
    if b0 is None:
        print("FAILED to bridge our start into their state 0's orbit")
        return 1
    if b0:
        print(f"start-alignment bridge: {len(b0)} moves")
    ledger += b0
    cur = cur2

    expansions = []
    for k in range(1, len(states)):
        br, cur2 = bridge(cur, states[k])
        if br is None:
            print(f"FAILED at hop {k-1}: {cur} -> orbit of {states[k]}")
            return 1
        expansions.append(len(br))
        ledger += br
        cur = cur2

    cert = {"generators": s.N_GEN, "initial": [list(r) for r in pres],
            "moves": ledger}
    ok, msg = ac.verify(cert)
    n_cycle = sum(1 for m in ledger if m[0] == "cycle")
    # classical accounting: a cycle by k = k generator conjugations
    classical = sum(m[2] if m[0] == "cycle" else 1 for m in ledger)
    print(f"\nhops: {len(expansions)}, per-hop elementary moves: "
          f"min {min(expansions)}, max {max(expansions)}, "
          f"mean {sum(expansions)/len(expansions):.1f}")
    print(f"TOTAL elementary moves (our currency): {len(ledger)} "
          f"({n_cycle} cycles)")
    print(f"TOTAL classical accounting (cycle-k = k conj): {classical}")
    print(f"verifier on composed ledger: {msg}")
    if ok:
        out = path_file.replace("twohump_path", "cert_twohump")
        json.dump(cert, open(out, "w"))
        print(f"-> {out}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2], int(sys.argv[3])))
