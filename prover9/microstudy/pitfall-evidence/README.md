# auto_denials pitfall — demonstrating outputs (2026-07-22 re-run)

Same axioms and goal (sanity_v1_widened: 4-disjunct reachability goal),
Prover9 (LADR 2009-11A):

| Run | Input | Result |
|---|---|---|
| widened_no_fix_60s.out.gz | widened_no_fix.in (fix lines removed; graceful `assign(max_seconds, 60)`) | `Auto_denials: % assign(max_proofs, 4)`; **Proof 1 and Proof 2 found at 0.00 s** (two of the four disjuncts refuted — see the `% Proof N at ...` blocks); search CONTINUES for the remaining conclusions, exhausts the budget, exits **SEARCH FAILED** with no THEOREM PROVED banner |
| widened_with_fix.out | sanity_v1_widened.in (contains `clear(auto_denials). assign(max_proofs,1).`) | THEOREM PROVED in 0.02 s |
| narrow_no_fix.out | single-disjunct goal, fix lines removed | THEOREM PROVED instantly — single goals unaffected |

Conclusion (manuscript §7): the pitfall is a silently changed SUCCESS
CRITERION (prove-any becomes prove-all): proofs of the reachable disjuncts
ARE found — and easy to miss, since THEOREM PROVED prints only on successful
termination — but the run ends SEARCH FAILED because the remaining
conclusions cannot be proved. An earlier version of this note claimed no
proof was found at all; that was a log-reading error (grepping for the
THEOREM PROVED banner), corrected here.
