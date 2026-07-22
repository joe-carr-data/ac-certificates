#!/usr/bin/env python3
"""
Meet-in-the-middle Andrews-Curtis search.

Idea (adhd strategy #17): every AC move is invertible, so the set of states
reachable FROM the trivial presentation in <= k moves equals the set of states
that can REACH trivial in <= k moves. Build a large hashed "backward ball"
around trivial; then search forward from the target and stop at first contact.
The stitched ledger = forward moves + inverted backward path, and — as always —
only ac_verify's independent replay of the full ledger counts.

Usage:
  uv run python ac_mitm.py <dataset.txt> <idx> [--back-states 3000000]
      [--back-cap 18] [--fwd-cap 30] [--fwd-nodes 3000000]
"""
import argparse
import heapq
import json
import sys
import time

import ac_search as s
import ac_verify as ac


def inverse_move(mv):
    op = mv[0]
    if op == "invert":
        return list(mv)
    if op == "conj":
        return ["conj", mv[1], -mv[2]]
    if op == "mul":
        return ["mul", mv[1], mv[2], -mv[3]]
    raise ValueError(mv)


def build_backward_ball(n_states, cap, verbose=True):
    """Best-first expansion from trivial. Returns {state: (parent, move)}.

    Semantics: applying `move` to `parent` yields `state`. So walking parent
    pointers from any state back to trivial, applying inverse_move at each hop,
    is a path state -> trivial.
    """
    trivial = tuple(tuple([k]) for k in range(1, s.N_GEN + 1))
    ball = {trivial: None}
    heap = [(s.total_len(trivial), 0, trivial)]
    counter = 1
    t0 = time.time()
    while heap and len(ball) < n_states:
        _, _, state = heapq.heappop(heap)
        for mv, ns in s.neighbors(state, cap):
            if ns in ball:
                continue
            ball[ns] = (state, mv)
            heapq.heappush(heap, (s.total_len(ns), counter, ns))
            counter += 1
            if len(ball) >= n_states:
                break
        if verbose and len(ball) % 500_000 < 10:
            print(f"  backward ball: {len(ball)} states "
                  f"({time.time()-t0:.0f}s)", flush=True)
    return ball


def path_to_trivial(state, ball):
    """Walk parent pointers; return moves taking `state` to trivial."""
    moves = []
    cur = state
    while ball[cur] is not None:
        parent, mv = ball[cur]
        moves.append(inverse_move(mv))
        cur = parent
    return moves


def mitm_search(initial, ball, fwd_cap, fwd_nodes, verbose=True):
    """Forward best-first from target; stop at first contact with the ball."""
    start = tuple(tuple(ac.freered(r)) for r in initial)
    if start in ball:
        return path_to_trivial(start, ball), 0
    heap = [(s.total_len(start), 0, start)]
    parent = {start: None}
    counter = 1
    nodes = 0
    t0 = time.time()
    while heap and nodes < fwd_nodes:
        _, _, state = heapq.heappop(heap)
        nodes += 1
        if verbose and nodes % 100_000 == 0:
            print(f"  forward: {nodes} nodes, frontier {len(heap)}, "
                  f"len {s.total_len(state)} ({time.time()-t0:.0f}s)",
                  flush=True)
        for mv, ns in s.neighbors(state, fwd_cap):
            if ns in parent:
                continue
            parent[ns] = (state, mv)
            if ns in ball:                       # CONTACT
                fwd = []
                cur = ns
                while parent[cur] is not None:
                    prev, m = parent[cur]
                    fwd.append(m)
                    cur = prev
                fwd.reverse()
                return fwd + path_to_trivial(ns, ball), nodes
            heapq.heappush(heap, (s.total_len(ns), counter, ns))
            counter += 1
    return None, nodes


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("dataset")
    ap.add_argument("idx", type=int)
    ap.add_argument("--back-states", type=int, default=3_000_000)
    ap.add_argument("--back-cap", type=int, default=18)
    ap.add_argument("--fwd-cap", type=int, default=30)
    ap.add_argument("--fwd-nodes", type=int, default=3_000_000)
    args = ap.parse_args(argv[1:])

    pres = s.load_presentations(args.dataset)[args.idx]
    print(f"presentation #{args.idx}: {pres} (len {s.total_len(pres)})")
    print(f"building backward ball: {args.back_states} states, "
          f"cap {args.back_cap}")
    ball = build_backward_ball(args.back_states, args.back_cap)
    print(f"ball complete: {len(ball)} states. forward search...")
    moves, nodes = mitm_search(pres, ball, args.fwd_cap, args.fwd_nodes)
    if moves is None:
        print(f"NO CONTACT within {nodes} forward nodes")
        return 1
    ok, msg = s.certify(pres, moves, f"cert_mitm_{args.idx}.json")
    print(f"contact after {nodes} forward nodes; stitched ledger: "
          f"{len(moves)} moves")
    print(f"verifier: {msg}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
