#!/usr/bin/env python3
"""
Self-test for ac_verify.py — validates the verifier + ledger format BEFORE any
real search is pointed at it (the "verifier-first" discipline).

Method (scramble-and-replay):
  1. Start from the trivial presentation.
  2. Apply a deterministic random sequence of *legal* AC-moves to scramble it.
  3. Invert that sequence (reverse order, invert each move) to build a
     trivialization ledger for the scrambled presentation.
  4. The verifier MUST accept the honest ledger (PASS) ...
  5. ... and MUST reject a one-step-corrupted copy (FAIL).

If both hold, the verifier correctly certifies genuine trivializations and
rejects broken ones, so any future search output can be trusted through it.
"""
import random

import ac_verify as ac


def inverse_move(mv):
    op = mv[0]
    if op == "invert":
        return list(mv)                      # self-inverse
    if op == "conj":
        _, i, g = mv
        return ["conj", i, -g]               # conj by g^{-1}
    if op == "mul":
        _, i, j, s = mv
        return ["mul", i, j, -s]             # right-mul by r_j^{-s}
    if op == "cycle":
        _, i, k = mv
        return ["cycle", i, -k]              # rotate back
    raise ValueError(mv)


def random_legal_move(R, n, rng):
    """Pick a legal move from the cleanly-invertible generators (invert/conj/mul).

    'cycle' is deliberately excluded from the scramble: cyclic rotation can
    collapse a non-cyclically-reduced word's length via free reduction, so it is
    not self-inverting. It stays supported in the verifier (it is a legal AC
    operation, redundant with conjugation), just not used to build the round-trip.
    """
    op = rng.choice(["invert", "conj", "mul"])
    i = rng.randrange(n)
    if op == "invert":
        return ["invert", i]
    if op == "conj":
        g = rng.choice([g for g in range(-n, n + 1) if g != 0])
        return ["conj", i, g]
    # mul
    j = rng.choice([j for j in range(n) if j != i])
    return ["mul", i, j, rng.choice([1, -1])]


def run(n=3, steps=60, seed=20260721):
    rng = random.Random(seed)
    trivial = [[k] for k in range(1, n + 1)]

    # 1-2: scramble the trivial presentation with legal moves, recording them.
    R = [list(r) for r in trivial]
    forward = []
    for _ in range(steps):
        mv = random_legal_move(R, n, rng)
        ac.apply_move(R, mv)
        forward.append(mv)
    scrambled = [list(r) for r in R]

    # 3: trivialization ledger = reverse(forward) with each move inverted.
    ledger = [inverse_move(mv) for mv in reversed(forward)]

    cert = {"generators": n, "initial": scrambled, "moves": ledger}

    # 4: honest ledger must PASS.
    ok, msg = ac.verify(cert)
    print(f"[honest ] {msg}")
    assert ok, "verifier REJECTED a genuine trivialization"

    # 5: corrupt one move -> must FAIL.
    bad = {"generators": n, "initial": scrambled, "moves": list(ledger)}
    mid = len(bad["moves"]) // 2
    m = list(bad["moves"][mid])
    if m[0] == "mul":
        m[3] = -m[3]                          # flip multiplier sign
    elif m[0] == "conj":
        m[2] = -m[2]
    else:
        m = ["invert", (m[1] + 1) % n]        # perturb target
    bad["moves"][mid] = m
    ok2, msg2 = ac.verify(bad)
    print(f"[corrupt] {msg2}")
    assert not ok2, "verifier ACCEPTED a corrupted ledger"

    print(f"\nSELF-TEST OK  (n={n}, scramble={steps} moves, scrambled relators "
          f"lengths={[len(r) for r in scrambled]})")


def run_equivalence(steps=40, seed=20260722):
    """Equivalence-mode self-test (round-7 finding 8): forward scramble
    INCLUDING cycle moves (no inversion needed — we replay forward only),
    honest cert must PASS; endpoint mismatch, orbit mismatch, and malformed
    target/reached must all FAIL."""
    rng = random.Random(seed)
    n = 2
    start = [[-1, 2, 2, 1, -2, -2, -2], [-2, 1, 1, 2, -1, -1, -1]]
    R = [list(r) for r in start]
    forward = []
    for _ in range(steps):
        op = rng.choice(["invert", "conj", "mul", "cycle"])
        i = rng.randrange(n)
        if op == "invert":
            mv = ["invert", i]
        elif op == "conj":
            mv = ["conj", i, rng.choice([-2, -1, 1, 2])]
        elif op == "mul":
            mv = ["mul", i, 1 - i, rng.choice([1, -1])]
        else:
            mv = ["cycle", i, rng.randrange(1, max(len(R[i]), 2))]
        if ac.apply_move(R, mv) is None or not all(R):
            continue  # skip a move that emptied a relator; keep state legal
        forward.append(mv)
    term = [list(r) for r in R]
    # target: a nontrivial orbit transform of the terminal (swap+invert+rotate)
    t1 = [-a for a in reversed(term[1])]
    tgt = [t1[2 % len(t1):] + t1[:2 % len(t1)], term[0][1:] + term[0][:1]]

    def cert(**over):
        c = {"generators": n, "initial": start, "moves": forward,
             "reached": term, "target": tgt, "claim": "AC_equivalence"}
        c.update(over)
        return c

    ok, msg = ac.verify_equivalence(cert())
    print(f"[equiv honest ] {msg}")
    assert ok, "equivalence verifier REJECTED a genuine certificate"
    ok, msg = ac.verify_equivalence(cert(reached=[[1], [2]]))
    print(f"[equiv endpt  ] {msg}")
    assert not ok, "ACCEPTED wrong reached endpoint"
    ok, msg = ac.verify_equivalence(cert(target=[[1], [2]],
                                         reached=term))
    print(f"[equiv orbit  ] {msg}")
    assert not ok, "ACCEPTED target outside reached orbit"
    bad_t = [list(term[0]), list(term[1])]
    bad_t[0][0] = True
    ok, msg = ac.verify_equivalence(cert(target=bad_t))
    print(f"[equiv malformed target ] {msg}")
    assert not ok, "ACCEPTED boolean letter in target"
    bad_r = [list(term[0]), list(term[1])]
    bad_r[1][0] = 0
    ok, msg = ac.verify_equivalence(cert(reached=bad_r))
    print(f"[equiv malformed reached] {msg}")
    assert not ok, "ACCEPTED zero letter in reached"
    print("EQUIVALENCE-MODE SELF-TEST OK")


def run_accounting_regression():
    """Classical-count regression (round-7 finding 2): state-aware
    shortest-direction accounting on the two published certificates."""
    import json
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    expected = {"cert_sym_equiv_orphan1.json": (36, 58),
                "cert_idx0_equiv_mirror.json": (85, 155)}
    for name, (packaged, classical) in expected.items():
        path = os.path.join(here, "certs", name)
        if not os.path.exists(path):
            print(f"[accounting] SKIP {name} (not present)")
            continue
        ok, msg = ac.verify_equivalence(json.load(open(path)))
        assert ok, f"{name} failed to verify"
        want = f"{packaged} moves [{classical} classical]"
        assert want in msg, f"{name}: expected '{want}' in '{msg}'"
        print(f"[accounting] {name}: {want} ✓")
    print("ACCOUNTING REGRESSION OK")


if __name__ == "__main__":
    run()
    run_equivalence()
    run_accounting_regression()
