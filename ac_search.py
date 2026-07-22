#!/usr/bin/env python3
"""
Greedy best-first search over Andrews-Curtis move space.

Design contract (certificate-first discipline):
  - The searcher NEVER claims success on its own. On reaching the trivial
    presentation it serializes the move ledger to JSON and replays it through
    ac_verify.verify() — only a PASS from the independent checker counts.
  - Moves used here mirror ac_verify's move set exactly (invert/conj/mul);
    'cycle' is excluded (redundant with conj, and not cleanly invertible).

Search: best-first on total relator length (the standard heuristic in this
literature: shorter total length ~ closer to trivial), with a hard cap on
individual relator length to bound the state space, a visited set, and a
node budget. This reproduces the "greedy search" of Shehper et al. (2024).

Dataset format (Miller-Schupp files): each line is a 36-int array = two
relators over generators {1,2}, each zero-padded to length 18.
"""
import heapq
import json
import sys
import time

import ac_verify as ac

N_GEN = 2  # the Miller-Schupp dataset is 2-generator


# ---------------------------------------------------------------- dataset ---
def parse_line(line):
    """One dataset line -> [r0, r1] relator lists (zero-padding stripped)."""
    arr = json.loads(line)
    half = len(arr) // 2
    r0 = [a for a in arr[:half] if a != 0]
    r1 = [a for a in arr[half:] if a != 0]
    return [r0, r1]


def load_presentations(path):
    with open(path) as f:
        return [parse_line(ln) for ln in f if ln.strip()]


# ----------------------------------------------------------------- search ---
def neighbors(state, max_len):
    """Yield (move, new_state) for every legal move within the length cap."""
    R = [list(r) for r in state]
    for i in range(N_GEN):
        # invert r_i
        yield ["invert", i], apply_immutable(state, ["invert", i])
        # conjugate r_i by each signed generator
        for g in (1, -1, 2, -2):
            mv = ["conj", i, g]
            ns = apply_immutable(state, mv)
            if len(ns[i]) <= max_len:
                yield mv, ns
        # multiply r_i by r_j^{±1}
        for j in range(N_GEN):
            if i == j:
                continue
            for s in (1, -1):
                mv = ["mul", i, j, s]
                ns = apply_immutable(state, mv)
                if len(ns[i]) <= max_len:
                    yield mv, ns


def apply_immutable(state, mv):
    R = [list(r) for r in state]
    ac.apply_move(R, mv)
    return tuple(tuple(r) for r in R)


def is_trivial(state):
    return ac.is_trivial([list(r) for r in state], N_GEN)


def total_len(state):
    return sum(len(r) for r in state)


def greedy_search(initial, max_len=25, max_nodes=500_000, verbose=False):
    """Best-first search. Returns (moves, nodes_expanded) or (None, nodes)."""
    start = tuple(tuple(ac.freered(r)) for r in initial)
    if is_trivial(start):
        return [], 0
    # heap entries: (priority, tiebreak, state); parent map reconstructs path
    heap = [(total_len(start), 0, start)]
    parent = {start: None}          # state -> (prev_state, move)
    counter = 1
    nodes = 0
    t0 = time.time()
    while heap and nodes < max_nodes:
        _, _, state = heapq.heappop(heap)
        nodes += 1
        if verbose and nodes % 50_000 == 0:
            best = total_len(state)
            print(f"  ... {nodes} nodes, frontier {len(heap)}, "
                  f"current {best}, {time.time()-t0:.0f}s", flush=True)
        for mv, ns in neighbors(state, max_len):
            if ns in parent:
                continue
            parent[ns] = (state, mv)
            if is_trivial(ns):
                moves = []
                cur = ns
                while parent[cur] is not None:
                    prev, m = parent[cur]
                    moves.append(m)
                    cur = prev
                moves.reverse()
                return moves, nodes
            heapq.heappush(heap, (total_len(ns), counter, ns))
            counter += 1
    return None, nodes


# ------------------------------------------------------------ certificate ---
def certify(initial, moves, out_path):
    """Serialize ledger and INDEPENDENTLY verify it. Returns verifier verdict."""
    cert = {"generators": N_GEN, "initial": [list(r) for r in initial],
            "moves": moves}
    ok, msg = ac.verify(cert)
    if ok:
        with open(out_path, "w") as f:
            json.dump(cert, f)
    return ok, msg


# --------------------------------------------------------------------- cli ---
def main(argv):
    """usage: ac_search.py <dataset.txt> <line_index> [max_len] [max_nodes]"""
    path, idx = argv[1], int(argv[2])
    max_len = int(argv[3]) if len(argv) > 3 else 25
    max_nodes = int(argv[4]) if len(argv) > 4 else 500_000
    pres = load_presentations(path)[idx]
    print(f"presentation #{idx}: {pres}  (total length {total_len(pres)})")
    t0 = time.time()
    moves, nodes = greedy_search(pres, max_len, max_nodes, verbose=True)
    dt = time.time() - t0
    if moves is None:
        print(f"NOT SOLVED within {nodes} nodes ({dt:.1f}s)")
        return 1
    out = f"cert_{idx}.json"
    ok, msg = certify(pres, moves, out)
    print(f"solved in {len(moves)} moves, {nodes} nodes, {dt:.1f}s")
    print(f"verifier: {msg}" + (f"  -> {out}" if ok else ""))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
