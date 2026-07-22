#!/usr/bin/env python3
"""
AC-19 membership audit (manuscript §7 TODO; round-5 checklist item).

Checks, under Two-Hump's OWN canonicalizer (canonical_pair_str from their
released greedy module), which of our named presentations appear in their
released solved sets AC19.txt and AC19_extended.txt (ACSolverX repo,
commit 6a12515, cached compressed in cached-sources/ with recorded hashes).

Manuscript-load-bearing assertions (HARD):
  - u066 IS in AC19            (positive anchor: parser + canonicalizer work)
  - AK(3) is NOT in AC19        (negative anchor: it is open)
  - P1, P2 (holdout idx1), P3 (holdout idx0) are NOT in AC19
Also reported (informational): u102, P4, and the same checks against
AC19_extended; line-count discrepancy vs the paper's figure (125,192).

Writes runs/ac19_audit_report.json with dataset hashes and all verdicts.
"""
import gzip
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "cached-sources"))
import two_hump_greedy as th

CHAR = {1: "x", -1: "X", 2: "y", -2: "Y"}
to_str = lambda w: "".join(CHAR[a] for a in w)


def canon(r1_ints, r2_ints):
    return tuple(th.canonical_pair_str(to_str(r1_ints), to_str(r2_ints)))


def load(path):
    """Parse a Two-Hump dataset: each line = 48 ints, two zero-padded
    24-slot relators. Returns set of canonical string pairs."""
    out = set()
    n_lines = 0
    with gzip.open(path, "rt") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            n_lines += 1
            v = json.loads(line)
            assert len(v) == 48, f"bad row width {len(v)}"
            r1 = [a for a in v[:24] if a != 0]
            r2 = [a for a in v[24:] if a != 0]
            out.add(canon(r1, r2))
    return out, n_lines


TARGETS = {
    # name: (r1, r2)  — integer relator forms as used throughout the repo
    "u066":  ([-1, 2, 2, 2, 1, -2, -2, -2, -2], [-1, 2, 1, 2, 2, 2, -1, 2]),
    "u102":  ([-1, 2, 2, 2, 1, -2, -2, -2, -2], [-1, -2, 1, -2, -2, -2, -1, -2]),
    "P1_classical": ([-1, 2, 2, 1, -2, -2, -2], [-2, 1, 1, 2, -1, -1, -1]),
    "P2_holdout_idx1": ([-1, 2, 2, 1, -2, -2, -2], [-1, 2, 1, 1, -2, -1, -1]),
    "P3_holdout_idx0": ([-1, 2, 2, 1, -2, -2, -2], [-1, 2, 1, 1, 2, -1, -1]),
    "P4":    ([-1, 2, 2, 1, -2, -2, -2], [-1, -1, -1, -2, 1, 1, -2]),
    # both MS(3) benchmark cases (round-12 finding 1: audit must cover all six)
    "MS3_yx2y":       ([-1, 2, 2, 2, 1, -2, -2, -2, -2], [-1, 2, 1, 1, 2]),
    "MS3_yinvx2yinv": ([-1, 2, 2, 2, 1, -2, -2, -2, -2], [-1, -2, 1, 1, -2]),
    "AK3":   ([1, 1, 1, -2, -2, -2, -2], [1, 2, 1, -2, -1, -2]),
}

# manuscript-load-bearing assertions (round-12 hardened): ALL SIX benchmark
# presentations + AK(3) absent, u066 present, in BOTH releases (u066 anchor
# asserted in the base release).
ABSENT = ["AK3", "P1_classical", "P2_holdout_idx1", "P3_holdout_idx0", "P4",
          "MS3_yx2y", "MS3_yinvx2yinv"]
ASSERT_BOTH = {name: False for name in ABSENT}
ASSERT_AC19_ONLY = {"u066": True}


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    report = {"what": "AC-19 membership audit under their canonical_pair_str",
              "acsolverx_commit": "6a12515",
              "paper_solved_count_claim": 125192,
              "datasets": {}, "verdicts": {}}
    tcanon = {k: canon(*v) for k, v in TARGETS.items()}
    for base in ("AC19.txt", "AC19_extended.txt"):
        path = os.path.join(HERE, "cached-sources", base + ".gz")
        solved, n_lines = load(path)
        report["datasets"][base] = {
            "gz_sha256": sha(path), "lines": n_lines,
            "distinct_canonical_pairs": len(solved)}
        report["verdicts"][base] = {k: (tc in solved)
                                    for k, tc in tcanon.items()}
        print(f"{base}: {n_lines} lines, {len(solved)} distinct canonical "
              f"pairs")
        for k in TARGETS:
            print(f"  {k:18s} {'PRESENT' if tcanon[k] in solved else 'absent'}")
    for base in ("AC19.txt", "AC19_extended.txt"):
        for name, want in ASSERT_BOTH.items():
            got = report["verdicts"][base][name]
            assert got == want, (f"AUDIT FAILED: {name} in {base} = {got}, "
                                 f"manuscript asserts {want}")
    for name, want in ASSERT_AC19_ONLY.items():
        got = report["verdicts"]["AC19.txt"][name]
        assert got == want, (f"AUDIT FAILED: {name} in AC19.txt = {got}, "
                             f"manuscript asserts {want}")
    report["note"] = ("line count vs paper's 125,192 differs; dataset "
                      "post-dates the paper (versioning documented, hashes "
                      "recorded). Hard assertions: u066 present in AC19.txt; "
                      "all six benchmark presentations and AK(3) absent from "
                      "BOTH releases.")
    out = os.path.join(HERE, "runs", "ac19_audit_report.json")
    try:
        json.dump(report, open(out, "w"), indent=1)
        where = f" -> {out}"
    except OSError:  # read-only environments (round-12 finding 10)
        where = "  (report write skipped: read-only filesystem)"
    print(f"\nALL AC-19 AUDIT ASSERTIONS PASS{where}")


if __name__ == "__main__":
    main()
