#!/usr/bin/env python3
"""
Portfolio sweep: probe EVERY unsolved Miller-Schupp presentation with a
bounded greedy search (cap-28, 200k nodes), shortest-first, in parallel.

Rationale: the 657 "unsolved" instances resisted the paper's cap-~18 greedy;
our searcher allows deeper transient blow-up, so some should fall cheaply.
Any hit is independently certified by ac_verify before it counts, and its
ledger is written to certs/.

Usage: uv run python ac_sweep.py [--nodes 200000] [--cap 28] [--workers 8]
Output: sweep_results.jsonl (one record per instance), certs/cert_uNNN.json
"""
import argparse
import json
import multiprocessing as mp
import os
import time

import ac_search as s
import ac_verify as ac

DATASET = os.path.join(os.path.dirname(__file__),
                       "targets/unsolved_miller_schupp_presentations.txt")
CERT_DIR = os.path.join(os.path.dirname(__file__), "certs")


def probe(task):
    idx, pres, cap, nodes_budget = task
    t0 = time.time()
    moves, nodes = s.greedy_search(pres, max_len=cap, max_nodes=nodes_budget)
    dt = round(time.time() - t0, 1)
    rec = {"idx": idx, "total_len": s.total_len(pres), "nodes": nodes,
           "seconds": dt, "solved": False}
    if moves is not None:
        cert = {"generators": s.N_GEN,
                "initial": [list(r) for r in pres], "moves": moves}
        ok, msg = ac.verify(cert)          # independent check, always
        rec["verified"] = ok
        rec["n_moves"] = len(moves)
        if ok:
            rec["solved"] = True
            path = os.path.join(CERT_DIR, f"cert_u{idx:03d}.json")
            with open(path, "w") as f:
                json.dump(cert, f)
            rec["cert"] = path
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nodes", type=int, default=200_000)
    ap.add_argument("--cap", type=int, default=28)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit", type=int, default=0,
                    help="attack only the N shortest instances (0 = all)")
    ap.add_argument("--out", default="sweep_results.jsonl")
    ap.add_argument("--skip-solved-in", default=None,
                    help="jsonl from a previous pass; solved idxs are skipped")
    args = ap.parse_args()

    os.makedirs(CERT_DIR, exist_ok=True)
    pres = s.load_presentations(DATASET)
    done = set()
    if args.skip_solved_in and os.path.exists(args.skip_solved_in):
        with open(args.skip_solved_in) as f:
            for ln in f:
                rec = json.loads(ln)
                if rec.get("solved"):
                    done.add(rec["idx"])
    order = [i for i in sorted(range(len(pres)),
                               key=lambda i: s.total_len(pres[i]))
             if i not in done]
    if args.limit:
        order = order[:args.limit]
    tasks = [(i, pres[i], args.cap, args.nodes) for i in order]

    out_path = os.path.join(os.path.dirname(__file__), args.out)
    solved = 0
    t0 = time.time()
    with mp.Pool(args.workers) as pool, open(out_path, "w") as out:
        for k, rec in enumerate(pool.imap(probe, tasks, chunksize=1), 1):
            out.write(json.dumps(rec) + "\n")
            out.flush()
            if rec["solved"]:
                solved += 1
                print(f"*** SOLVED idx {rec['idx']} (len {rec['total_len']}) "
                      f"in {rec['n_moves']} moves -> {rec['cert']}", flush=True)
            if k % 50 == 0:
                print(f"[{k}/{len(tasks)}] solved so far: {solved} "
                      f"({time.time()-t0:.0f}s)", flush=True)
    print(f"DONE: {solved}/{len(tasks)} newly solved+verified "
          f"in {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
