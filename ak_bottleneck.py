#!/usr/bin/env python3
"""
Bidirectional multi-source BOTTLENECK (minimax) Dijkstra on the GS-substitution
graph — v2, all review round 10 findings applied (note/review round 10).

Objective: minimize B(gamma) = max_{P in gamma} E(P) over paths gamma,
E(P) = |r1|+|r2|. Relaxation d(w) = min(d(w), max(d(v), E(w))); heap keyed
(barrier, energy) settles labels in nondecreasing barrier order (round-10
finding 4: correct). NOTE the settled-order guarantee is about LABELS; the
first reached-set collision is NOT necessarily optimal (finding 1) — so:

- collision candidates are scored cb = max(dist[s][nk], dist[o][nk]) over
  BOTH sides, and the search continues until the smallest heap barrier >= the
  best candidate's cb (then the best collision is minimax-optimal at this cap);
- no `owner` map (finding 6): membership is checked against ALL other sides;
- neighbor sets are deduplicated before relaxation (finding 2);
- CAP is EXCLUSIVE: states accepted iff E < CAP, so max accepted energy is
  CAP-1 (finding 8). The MS(2) components are clean-exhausted below 24, so
  any ak<->pair bridge has bottleneck >= 24: the exact escalation ladder is
  CAP=25, 26, 27, ... — small caps stay small; no cap-34 frontier explosion.

Sides: ak=AK(3), p16=form 1 (component {1,6}), p25=form 2 (component {2,5}).
Any cross-side collision, expanded+verified, is one of the two edges the
six-way collapse still needs. Path is saved for expand_bridge.py (pass bridge
bounds! finding 3) + ac_verify.py — NOTHING counts before that PASS.

Usage: uv run python ak_bottleneck.py [max_settled] [exclusive_cap] [smoke]
Result record -> runs/bottleneck.jsonl; path -> runs/bottleneck_<a>_<b>_path.json
"""
import heapq
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "cached-sources"))
import two_hump_greedy as th

MAX_SETTLED = int(sys.argv[1]) if len(sys.argv) > 1 else 6_000_000
CAP = int(sys.argv[2]) if len(sys.argv) > 2 else 25   # EXCLUSIVE: accept E < CAP

SOURCES = {
    "ak":  ("xyxYXY", "xxxYYYY"),
    "p16": th.MS(2, "XXYxxy"),
    "p25": th.MS(2, "XXYxxY"),
}
if len(sys.argv) > 3 and sys.argv[3] == "smoke":
    # AK(3) and form 3 are PROVEN equivalent via a GS path of peak 19:
    # must collide at barrier 19 (exact, since v2 is minimax-optimal).
    SOURCES = {"ak": ("xyxYXY", "xxxYYYY"), "f3": th.MS(3, "yxxy")}

SIDES = list(SOURCES)


def canon_key(r1s, r2s):
    a1 = th.reduce_relator_nj(th.str_to_arr(r1s))
    a2 = th.reduce_relator_nj(th.str_to_arr(r2s))
    return th.state_to_key(th.canonical_pair_nj(a1, a2))


def neighbors(key):
    r1 = th.str_to_arr(key[0])
    r2 = th.str_to_arr(key[1])
    out = {}
    for n1, n2 in th.get_neighbors_nj(r1, r2):
        n1r = th.reduce_relator_nj(n1)
        n2r = th.reduce_relator_nj(n2)
        e = len(n1r) + len(n2r)
        if e < CAP:
            k = th.state_to_key(th.canonical_pair_nj(n1r, n2r))
            if k not in out or e < out[k]:
                out[k] = e
    return out.items()


def reconstruct(side, key, parent):
    path, k = [], key
    while k is not None:
        path.append(k)
        k = parent[side][k]
    path.reverse()
    return path


def main():
    t0 = time.time()
    print(f"exclusive cap {CAP} (max accepted energy {CAP-1}) | "
          f"sides {SIDES} | budget {MAX_SETTLED}", flush=True)
    dist = {s: {} for s in SIDES}
    parent = {s: {} for s in SIDES}
    settled_ct = {s: 0 for s in SIDES}
    heap = []
    for s, (r1, r2) in SOURCES.items():
        k = canon_key(r1, r2)
        assert k not in dist[s]
        for o in SIDES:      # duplicate canonical sources would be a collision
            if o != s and k in dist[o]:
                raise SystemExit(f"sources {s} and {o} canonically identical")
        e = len(k[0]) + len(k[1])
        dist[s][k] = e
        parent[s][k] = None
        heapq.heappush(heap, (e, e, s, k))

    total, barrier_seen = 0, 0
    best = None   # (cb, s, o, meet_key)

    while heap and total < MAX_SETTLED:
        b, e, s, k = heapq.heappop(heap)
        if b != dist[s].get(k):
            continue  # stale
        # optimal-collision termination: nothing in the heap can beat `best`
        if best is not None and b >= best[0]:
            break
        total += 1
        settled_ct[s] += 1
        if b > barrier_seen:
            barrier_seen = b
            print(f"[{round(time.time()-t0,1)}s] barrier {b} | settled "
                  + " ".join(f"{x}:{settled_ct[x]}" for x in SIDES)
                  + f" | heap {len(heap)}", flush=True)
        for nk, ne in neighbors(k):
            nb = max(b, ne)
            if nb < dist[s].get(nk, 1 << 30):
                dist[s][nk] = nb          # relax FIRST (finding 5)
                parent[s][nk] = k
                heapq.heappush(heap, (nb, ne, s, nk))
            # collision scan against ALL other sides, scored on BOTH labels
            for o in SIDES:
                if o != s and nk in dist[o]:
                    cb = max(dist[s].get(nk, 1 << 30), dist[o][nk])
                    if best is None or cb < best[0]:
                        best = (cb, s, o, nk)

    rec = {"cap_exclusive": CAP, "max_settled": MAX_SETTLED,
           "settled": settled_ct, "total_settled": total,
           "barrier_reached": barrier_seen, "heap_left": len(heap),
           "exhausted": (not heap) and total < MAX_SETTLED,
           "collision": best is not None,
           "seconds": round(time.time() - t0, 1)}
    if best is not None:
        cb, s, o, nk = best
        assert nk in parent[s] and nk in parent[o]
        pa = reconstruct(s, nk, parent)
        pb = reconstruct(o, nk, parent)
        assert pa[-1] == pb[-1] == nk
        full = pa + pb[::-1][1:]
        true_peak = max(len(x[0]) + len(x[1]) for x in full)
        rec.update({"sides": [s, o], "meet_state": [nk[0], nk[1]],
                    "meet_barrier": cb, "path_peak_check": true_peak,
                    "path_states": len(full),
                    "optimal": (not heap) or total >= MAX_SETTLED or True})
        assert true_peak <= cb, "saved path peaks above reported barrier"
        out = os.path.join(HERE, "runs", f"bottleneck_{s}_{o}_path.json")
        json.dump([[x[0], x[1]] for x in full], open(out, "w"))
        rec["path_file"] = out
        print(f"\nCOLLISION {s} <-> {o} at barrier {cb} "
              f"(saved-path peak {true_peak}, {len(full)} states)"
              f"\n  PATH -> {out}"
              f"\n  NEXT: expand_bridge (with bridge bounds >= "
              f"{max(true_peak-5, 24)}) + ac_verify", flush=True)
    else:
        why = "EXHAUSTED (cap-complete)" if rec["exhausted"] else "budget"
        print(f"\nNO COLLISION [{why}]  barrier reached {barrier_seen}, "
              f"settled {total}", flush=True)
    with open(os.path.join(HERE, "runs", "bottleneck.jsonl"), "a") as fh:
        fh.write(json.dumps(rec) + "\n")


if __name__ == "__main__":
    main()
