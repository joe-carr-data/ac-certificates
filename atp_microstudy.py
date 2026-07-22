#!/usr/bin/env python3
"""
ATP micro-study v2 (round-3 step 1): rerun ALL encoding variants with the
auto_denials fix, retaining every .in/.out pair as immutable artifacts.

Matrix: {v1 minimal rules, v2 enriched rules} x {narrow goal, widened goal}
        on the sanity instance; plus segment jobs 0->10 and 0->40 (both rule
        sets, with fix); all with:  clear(auto_denials). assign(max_proofs,1).

Outputs: prover9/microstudy/<name>.in/.out + MANIFEST.json (budgets, times,
verdicts). The report's ATP table gets rebuilt from this manifest only.
"""
import json
import os
import subprocess
import time

import ac_search as s
import ac_hints
from ac_to_prover9 import word_to_term, TEMPLATE as T1
from ac_to_prover9_v2 import TEMPLATE as T2, AK3_R1, AK3_R2

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "prover9", "microstudy")
P9 = os.path.join(HERE, "prover9", "ladr", "bin", "prover9")
FIX = "clear(auto_denials).\nassign(max_proofs, 1).\n"


def widen(goal_line):
    return goal_line.replace(
        "-> P(b,a) | P(a,b).",
        f"-> P(b,a) | P(a,b) | P({AK3_R1}, {AK3_R2}) | P({AK3_R2}, {AK3_R1}).")


def job_text(template, pres, max_seconds, widened):
    base = template.format(name="ms", idx=0, pres=pres, max_seconds=max_seconds,
                           t1=word_to_term(pres[0]), t2=word_to_term(pres[1]),
                           ak1=AK3_R1, ak2=AK3_R2)
    base = base.replace("assign(max_megs, 12000).",
                        "assign(max_megs, 12000).\n" + FIX)
    if widened:
        base = widen(base)
    return base


def segment_job(template, s_from, s_to, max_seconds):
    head = job_text(template, [list(s_from[0]), list(s_from[1])],
                    max_seconds, widened=False).split("formulas(goals)")[0]
    goal = (f"formulas(goals).\nP({word_to_term(list(s_from[0]))}, "
            f"{word_to_term(list(s_from[1]))}) -> "
            f"P({word_to_term(list(s_to[0]))}, "
            f"{word_to_term(list(s_to[1]))}).\nend_of_list.\n")
    return head + goal


def run(name, text, budget):
    path_in = os.path.join(OUT, f"{name}.in")
    path_out = os.path.join(OUT, f"{name}.out")
    with open(path_in, "w") as f:
        f.write(text)
    t0 = time.time()
    with open(path_out, "w") as f:
        subprocess.run([P9, "-f", path_in], stdout=f,
                       stderr=subprocess.DEVNULL, timeout=budget + 60)
    dt = round(time.time() - t0, 2)
    out = open(path_out).read()
    verdict = ("PROVED" if "THEOREM PROVED" in out
               else "FAILED" if "SEARCH FAILED" in out else "OTHER")
    print(f"{name:28s} {verdict:7s} {dt:8.2f}s", flush=True)
    return {"name": name, "verdict": verdict, "seconds": dt, "budget": budget}


def main():
    os.makedirs(OUT, exist_ok=True)
    sanity = s.load_presentations(
        os.path.join(HERE, "targets/greedy_solved_presentations.txt"))[0]
    cert = json.load(open(os.path.join(HERE, "certs/cert_u066.json")))
    states = ac_hints.replay_states(cert)

    results = []
    for tname, tmpl in [("v1", T1), ("v2enriched", T2)]:
        for wname, wided in [("narrow", False), ("widened", True)]:
            results.append(run(f"sanity_{tname}_{wname}",
                               job_text(tmpl, sanity, 60, wided), 60))
    for tname, tmpl in [("v1", T1), ("v2enriched", T2)]:
        results.append(run(f"seg010_{tname}",
                           segment_job(tmpl, states[0], states[10], 60), 60))
        results.append(run(f"seg040_{tname}",
                           segment_job(tmpl, states[0], states[40], 300), 300))

    manifest = {"date": "2026-07-21", "fix": FIX.strip().split("\n"),
                "prover9": "LADR fork (see prover9/ladr)", "results": results}
    with open(os.path.join(OUT, "MANIFEST.json"), "w") as f:
        json.dump(manifest, f, indent=1)
    print("\nmanifest written")


if __name__ == "__main__":
    main()
