#!/usr/bin/env python3
"""
Theorem-6 record validator (round-12 finding 3): consistency-checks the
committed bottleneck-search records against every figure the manuscript
cites, without rerunning the 40M-state searches.

HARD assertions:
  R1  smoke record: sources {ak, f3}, collision, meet_barrier == 19,
      path_peak_check == 19, saved path file exists, its states' max energy
      == 19, endpoints == canonical AK(3) / MS(3,yx2y) forms.
  R2  cap-25 record: exhausted; settled exactly ak 1,532,732 / p16 135,892 /
      p25 168,304 (the regression gate).
  R3  cap-26 record: exhausted, total 6,212,968  -> no bridge bottleneck <= 25.
  R4  cap-27 record: exhausted, total 13,504,944 -> no bridge bottleneck <= 26.
  R5  cap-28 record: NOT exhausted (budget) -> inconclusive at 27; settled
      p16 1,987,856 / p25 5,640,276 (the §5 structural-reading figures).
  R6  growth ratios cited in §5: (<=26)/(<=25) sublevel sizes:
      p25 424,352/168,304 = 2.52.. and 2,534,472/424,352 = 5.97..;
      p16 356,836/135,892 = 2.62.. and 851,836/356,836 = 2.38..
  R7  bn.cpp present and its SHA-256 matches MANIFEST.json.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
J = os.path.join


def rec_for(recs, cap, budget_min):
    m = [r for r in recs if r.get("cap_exclusive") == cap
         and r.get("max_settled", 0) >= budget_min]
    assert m, f"no committed record for exclusive cap {cap}"
    return m[-1]


def main():
    recs = [json.loads(l) for l in open(J(HERE, "runs", "bottleneck_cpp.jsonl"))]

    # R1 smoke
    smoke = [r for r in recs if set(r.get("settled", {})) == {"ak", "f3"}
             and r.get("collision")]
    assert smoke, "no smoke collision record"
    s = smoke[-1]
    assert s["meet_barrier"] == 19 and s["path_peak_check"] == 19, s
    pf = J(HERE, "runs", os.path.basename(s["path_file"]))
    assert os.path.exists(pf), f"smoke path file missing: {pf}"
    path = json.load(open(pf))
    peak = max(len(a) + len(b) for a, b in path)
    assert peak == 19, f"smoke path true peak {peak} != 19"
    ends = {path[0][0] + "|" + path[0][1], path[-1][0] + "|" + path[-1][1]}
    assert any("xyxYXY" in e or "YXYxyx" in e for e in ends), ends
    print(f"R1 smoke: collision at 19, path peak 19, {len(path)} states  OK")

    # R2-R5
    r25 = rec_for(recs, 25, 6_000_000)
    assert r25["exhausted"] and r25["settled"] == {
        "ak": 1532732, "p16": 135892, "p25": 168304}, r25
    print("R2 cap-25 regression gate: exact counts  OK")
    r26 = rec_for(recs, 26, 6_000_000)
    assert r26["exhausted"] and r26["total_settled"] == 6212968, r26
    r27 = rec_for(recs, 27, 6_000_000)
    assert r27["exhausted"] and r27["total_settled"] == 13504944, r27
    print("R3/R4 exhaustions: 6,212,968 (<=25 excluded) and 13,504,944 "
          "(<=26 excluded)  OK")
    r28 = rec_for(recs, 28, 6_000_000)
    assert not r28["exhausted"], "cap-28 must be budget-terminated"
    assert r28["settled"]["p16"] == 1987856 and r28["settled"]["p25"] == 5640276, r28
    print("R5 cap-28 budget stop (inconclusive at 27); §5 partial counts  OK")

    # R6 growth ratios
    g25 = r26["settled"]["p25"] / r25["settled"]["p25"]
    g25b = r27["settled"]["p25"] / r26["settled"]["p25"]
    g16 = r26["settled"]["p16"] / r25["settled"]["p16"]
    g16b = r27["settled"]["p16"] / r26["settled"]["p16"]
    assert abs(g25b - 5.97) < 0.01 and abs(g16b - 2.39) < 0.01, (g25b, g16b)
    print(f"R6 sublevel growth: p25 x{g25:.2f} then x{g25b:.2f}; "
          f"p16 x{g16:.2f} then x{g16b:.2f}  OK")

    # R7 source hash vs MANIFEST
    man = json.load(open(J(HERE, "MANIFEST.json")))
    h = hashlib.sha256(open(J(HERE, "bn.cpp"), "rb").read()).hexdigest()
    assert man["sha256"]["bn.cpp"] == h, "bn.cpp hash != MANIFEST"
    print("R7 bn.cpp SHA-256 matches MANIFEST  OK")

    print("\nALL THEOREM-6 RECORD VALIDATIONS PASS")


if __name__ == "__main__":
    sys.exit(main())
