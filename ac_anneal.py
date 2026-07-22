#!/usr/bin/env python3
"""
Long-sequence Andrews-Curtis attack: simulated annealing with restarts.

Why this exists: greedy/MITM are BREADTH-limited — they stopped at node/memory
budgets (20M+ state frontiers) without finding solutions. Known solutions to
stuck instances are thousands of moves LONG (Lisitsa's MS_9 took 8634 moves),
i.e. the wins may live deep, not wide. This walker:

  - keeps only the current state + full move history (O(path) memory),
  - allows large transient blow-up (default cap 60 vs greedy's 28),
  - accepts worsening moves with Boltzmann-style probability (NOTE: proposal
    is shuffled-first-accept, not standard Metropolis),
  - geometric cooling with reheat-on-stagnation (reheat only — no full restart),
  - on reaching trivial, the ENTIRE move history is the certificate and is
    replayed through ac_verify — the walker itself is never trusted.

Usage:
  uv run python ac_anneal.py <dataset.txt> <idx> [--steps 20000000]
      [--cap 60] [--t0 3.0] [--cool 0.99999] [--seed 1]
"""
import argparse
import math
import random
import sys
import time

import ac_search as s
import ac_verify as ac


def all_moves(state, cap, only_i=None):
    """Move set. only_i restricts to moves transforming relator only_i alone —
    Lisitsa's 'one-sided' rewriting (Conjecture 3, Exco 2024): preserving the
    other relator collapses the search to ~one dimension and reached depths
    (4145 steps, MS_8) that full two-sided search never has."""
    out = []
    for i in range(s.N_GEN):
        if only_i is not None and i != only_i:
            continue
        out.append(["invert", i])
        for g in (1, -1, 2, -2):
            out.append(["conj", i, g])
        for j in range(s.N_GEN):
            if i != j:
                out.append(["mul", i, j, 1])
                out.append(["mul", i, j, -1])
    return out


def anneal(initial, steps, cap, t0, cool, seed, verbose=True, only_i=None):
    rng = random.Random(seed)
    state = tuple(tuple(ac.freered(r)) for r in initial)
    history = []
    snapshots = []          # (reached_len, ledger_prefix) for len < start
    T = t0
    cur = s.total_len(state)
    best = cur
    best_at = 0
    t_start = time.time()

    for step in range(steps):
        if s.is_trivial(state):
            return history, step, snapshots
        mvs = all_moves(state, cap, only_i)
        rng.shuffle(mvs)
        # propose random moves until one is accepted
        for mv in mvs:
            ns = s.apply_immutable(state, mv)
            if max(len(r) for r in ns) > cap or ns == state:
                continue
            d = s.total_len(ns) - cur
            if d <= 0 or rng.random() < math.exp(-d / T):
                state, cur = ns, s.total_len(ns)
                history.append(mv)
                break
        T *= cool
        if cur < best:
            best, best_at = cur, step
            # snapshot every strict improvement below the starting length:
            # a ledger reaching a SHORTER equivalent presentation is itself
            # a checkable (and for stuck instances, publishable) object.
            if best < s.total_len(initial):
                snapshots.append((best, list(history)))
        # reheat if stuck in a basin for a long time
        if step - best_at > 400_000:
            T = t0
            best_at = step
        if verbose and step and step % 1_000_000 == 0:
            print(f"  step {step/1e6:.0f}M: len {cur} (best {best}), "
                  f"T {T:.3f}, {time.time()-t_start:.0f}s", flush=True)
    return None, steps, snapshots


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("dataset")
    ap.add_argument("idx", type=int)
    ap.add_argument("--steps", type=int, default=20_000_000)
    ap.add_argument("--cap", type=int, default=60)
    ap.add_argument("--t0", type=float, default=3.0)
    ap.add_argument("--cool", type=float, default=0.99999)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--one-sided", type=int, default=None,
                    help="restrict moves to this relator index (Lisitsa-style)")
    args = ap.parse_args(argv[1:])

    pres = s.load_presentations(args.dataset)[args.idx]
    print(f"presentation #{args.idx}: {pres} (len {s.total_len(pres)}), "
          f"seed {args.seed}")
    moves, steps, snaps = anneal(pres, args.steps, args.cap, args.t0,
                                 args.cool, args.seed,
                                 only_i=args.one_sided)
    if snaps:
        # save the deepest reduction; independently REPLAY it before claiming
        reached, ledger = min(snaps, key=lambda x: x[0])
        R = [list(r) for r in pres]
        for mv in ledger:
            assert ac.apply_move(R, mv) is not None, "illegal move in ledger"
        got = sum(len(r) for r in R)
        assert got == reached, f"replay len {got} != claimed {reached}"
        import json
        out = f"cert_reduce_{args.idx}_seed{args.seed}.json"
        with open(out, "w") as f:
            json.dump({"generators": s.N_GEN,
                       "initial": [list(r) for r in pres],
                       "moves": ledger, "claim": "length_reduction",
                       "reached_total_length": reached,
                       "reached_presentation": R}, f)
        print(f"REDUCTION: reached total length {reached} "
              f"(from {s.total_len(pres)}) after {len(ledger)} moves; "
              f"replay-verified -> {out}")
    if moves is None:
        print(f"NOT SOLVED within {steps} steps")
        return 1
    ok, msg = s.certify(pres, moves, f"cert_anneal_{args.idx}.json")
    print(f"TRIVIALIZED after {steps} steps; raw ledger {len(moves)} moves")
    print(f"verifier: {msg}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
