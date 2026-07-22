#!/usr/bin/env python3
"""
Andrews-Curtis trivialization verifier  (certificate-first, dependency-free).

A "win" in the AC track is a *replayable move-log*: an ordered list of elementary
AC-moves that transforms a given balanced presentation into the trivial one.
This script IS the source of truth. It re-derives every step from scratch with
exact integer arithmetic and refuses to trust whoever produced the ledger.

Certificate format (JSON):
{
  "generators": n,                     # generators are 1..n; inverse of k is -k
  "initial":  [[...], [...], ...],     # n relators, each a word = list of signed ints
  "moves":    [ [op, ...args], ... ]   # ordered elementary AC-moves
}

Elementary AC-moves (the standard AC1-AC3 set):
  ["invert", i]          r_i -> r_i^{-1}
  ["conj",   i, g]       r_i -> g . r_i . g^{-1}      (g a signed generator)
  ["mul",    i, j, s]    r_i -> r_i . r_j^{s}         (i != j, s in {+1,-1})
  ["cycle",  i, k]       cyclically rotate r_i left by k  (a consequence of conj)

Terminal (trivial) presentation: after free reduction every relator is a single
generator and together they cover 1..n exactly once (up to sign / ordering).

Exit code 0 == PASS (ledger genuinely trivializes the presentation), 1 == FAIL.
"""
import json
import sys


def freered(w):
    """Free reduction: cancel adjacent x x^{-1}."""
    out = []
    for a in w:
        if out and out[-1] == -a:
            out.pop()
        else:
            out.append(a)
    return out


def inv(w):
    return [-a for a in reversed(w)]


def apply_move(R, mv):
    """Apply one elementary move in place. Returns None on any illegality."""
    n = len(R)
    op = mv[0]
    if op == "invert":
        (_, i) = mv
        if not (0 <= i < n):
            return None
        R[i] = freered(inv(R[i]))
    elif op == "conj":
        (_, i, g) = mv
        if not (0 <= i < n) or g == 0 or abs(g) > n:
            return None
        R[i] = freered([g] + R[i] + [-g])
    elif op == "mul":
        (_, i, j, s) = mv
        if not (0 <= i < n) or not (0 <= j < n) or i == j or s not in (1, -1):
            return None
        rj = R[j] if s == 1 else inv(R[j])
        R[i] = freered(R[i] + rj)
    elif op == "cycle":
        (_, i, k) = mv
        if not (0 <= i < n) or len(R[i]) == 0:
            return None
        k %= len(R[i])
        R[i] = freered(R[i][k:] + R[i][:k])
    else:
        return None
    return R


def is_trivial(R, n):
    seen = set()
    for r in R:
        if len(r) != 1:
            return False
        seen.add(abs(r[0]))
    return seen == set(range(1, n + 1))


def _is_int(x):
    """Strict int check: rejects bools (True/False are ints in Python)."""
    return type(x) is int


def verify(cert):
    # --- strict input validation (hardened after adversarial review:
    # malformed alphabets, zero letters, and Python booleans must FAIL,
    # not silently vanish in free reduction) ---
    n = cert.get("generators")
    if not _is_int(n) or n < 1:
        return False, f"generators must be a positive int, got {n!r}"
    initial = cert.get("initial")
    moves = cert.get("moves")
    if not isinstance(initial, list) or not isinstance(moves, list):
        return False, "initial and moves must be lists"
    for r in initial:
        if not isinstance(r, list):
            return False, f"relator is not a list: {r!r}"
        for a in r:
            if not _is_int(a) or a == 0 or abs(a) > n:
                return False, f"illegal letter {a!r} (alphabet is ±1..±{n})"
    R = [freered(list(r)) for r in initial]
    if len(R) != n:
        return False, "balanced presentation must have n relators for n generators"
    for step, mv in enumerate(moves):
        if (not isinstance(mv, list) or not mv
                or mv[0] not in ("invert", "conj", "mul", "cycle")
                or not all(_is_int(x) for x in mv[1:])):
            return False, f"malformed move at step {step}: {mv!r}"
        try:
            ok = apply_move(R, mv)
        except (IndexError, ValueError, TypeError):
            return False, f"malformed move at step {step}: {mv!r}"
        if ok is None:
            return False, f"illegal move at step {step}: {mv}"
    if not is_trivial(R, n):
        return False, f"terminal presentation is not trivial: {R}"
    return True, f"PASS: {len(moves)} moves trivialize the presentation"


def verify_equivalence(cert):
    """Equivalence-mode verification (review round 4, finding 5): replay the
    ledger and require the terminal state to EQUAL cert['reached'], and
    cert['reached'] to lie in the declared target's orbit under the
    AC-derivable symmetries (relator swap, relator inversion, rotation).
    Strict: both the exact endpoint and the orbit membership are checked."""
    ok_input = verify_input_shape(cert)
    if ok_input is not None:
        return False, ok_input
    n = cert["generators"]
    # strict validation of the equivalence-specific word fields (round-7
    # finding 8: malformed target/reached must FAIL, not pass silently)
    for field in ("target", "reached"):
        val = cert.get(field)
        if not isinstance(val, list) or len(val) != len(cert["initial"]):
            return False, f"{field} must be a list of {len(cert['initial'])} relators"
        for r in val:
            if not isinstance(r, list):
                return False, f"{field} relator is not a list: {r!r}"
            for a in r:
                if not _is_int(a) or a == 0 or abs(a) > n:
                    return False, (f"illegal letter {a!r} in {field} "
                                   f"(alphabet is ±1..±{n})")
    R = [freered(list(r)) for r in cert["initial"]]
    # classical accounting must use the relator length at MOVE TIME, not the
    # initial length (round-7 finding 2); convention: cycle-by-k on a length-L
    # relator counts as min(k mod L, L - k mod L) single-generator
    # conjugations (rotate the shorter way), every other move counts 1.
    n_classical = 0
    for step, mv in enumerate(cert["moves"]):
        if mv[0] == "cycle":
            L = max(len(R[mv[1]]), 1)
            k = mv[2] % L
            n_classical += min(k, L - k)
        else:
            n_classical += 1
        try:
            if apply_move(R, mv) is None:
                return False, f"illegal move at step {step}: {mv}"
        except (IndexError, ValueError, TypeError):
            return False, f"malformed move at step {step}: {mv!r}"
    term = [list(r) for r in R]
    if term != cert.get("reached"):
        return False, f"terminal {term} != declared reached {cert.get('reached')}"
    tgt = cert.get("target")
    if tgt is None:
        return False, "equivalence cert must declare target"
    # orbit of target under swap x inversion x rotations (all AC-derivable)
    def orbit(r1, r2):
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
    if (tuple(term[0]), tuple(term[1])) not in orbit(tgt[0], tgt[1]):
        return False, "reached state not in target's swap/inv/rotation orbit"
    return True, (f"PASS (equivalence): {len(cert['moves'])} moves "
                  f"[{n_classical} classical] connect initial to target orbit")


def verify_input_shape(cert):
    """Shared strict validation; returns error message or None."""
    n = cert.get("generators")
    if not _is_int(n) or n < 1:
        return f"generators must be a positive int, got {n!r}"
    initial = cert.get("initial")
    moves = cert.get("moves")
    if not isinstance(initial, list) or not isinstance(moves, list):
        return "initial and moves must be lists"
    for r in initial:
        if not isinstance(r, list):
            return f"relator is not a list: {r!r}"
        for a in r:
            if not _is_int(a) or a == 0 or abs(a) > n:
                return f"illegal letter {a!r} (alphabet is ±1..±{n})"
    for mv in moves:
        if (not isinstance(mv, list) or not mv
                or mv[0] not in ("invert", "conj", "mul", "cycle")
                or not all(_is_int(x) for x in mv[1:])):
            return f"malformed move: {mv!r}"
    return None


def main(argv):
    if len(argv) != 2:
        print("usage: ac_verify.py <certificate.json>", file=sys.stderr)
        return 2
    with open(argv[1]) as f:
        cert = json.load(f)
    if cert.get("claim") == "AC_equivalence":
        ok, msg = verify_equivalence(cert)
    else:
        ok, msg = verify(cert)
    print(msg)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
