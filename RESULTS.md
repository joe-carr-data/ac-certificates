# Andrews–Curtis search campaign — results (2026-07-21)

Human + AI collaboration. All claims below rest on **replayable
certificates** checked by `ac_verify.py`, a ~100-line dependency-free verifier
that re-derives every move in exact integer arithmetic and trusts nothing about
how a ledger was produced. Verifier validated by scramble-and-replay round-trip
plus corrupted-ledger rejection (`selftest_ac.py`).

## Headline results
*(corrected 2026-07-21 after adversarial review by the AI reviewer — see §Adversarial review)*
*(SECOND CORRECTION, same night: the "Two-Hump" paper — Fagan et al., ICML 2026,
arXiv:2606.21611, June 19 2026, same Gukov/Shehper group — solved 640/1190 MS
instances INCLUDING u066, and released AC-19: 140k+ verified AC-trivial
presentations ≤ length 19. We verified locally against their published data
(canonical-form membership, sanity-anchored): u066 IS in their solved set →
u066 novelty claim DEAD; residual claim is a possibly-shorter explicit
elementary-move certificate (167 primitive moves vs their 28–43 supermoves,
mean 8.7× expansion — direct comparison requires expanding their paths, not
yet done). CRUCIALLY: **both orphans (idx 0, idx 1) and the classical
symmetric length-14 candidate are ABSENT from AC-19** — they survived the
newest published campaign. The orphans are the note's headline now.)*

### 1. Two independent trivialization certificates (novelty claims all superseded)

*(Status labels below FINAL, post-round-3: see the SECOND CORRECTION banner above
and §Certificate-length comparison. Neither instance is new, and no robust
shorter-certificate claim survives. The certificates remain valid, independently
replayed artifacts.)*

| Cert | Presentation ⟨x,y \| r₁, r₂⟩ | Moves | Final status |
|------|------------------------------|-------|--------------|
| `certs/cert_u066.json` | r₁ = x⁻¹y³xy⁻⁴, r₂ = x⁻¹·(yxy³x⁻¹y) | 167 | solved earlier by Two-Hump (ICML 2026); our cert is an independent elementary-move artifact; length comparison currency-dependent (167 vs their expanded 114/216) |
| `certs/cert_u102.json` | r₁ = x⁻¹y³xy⁻⁴, r₂ = x⁻¹·(y⁻¹xy⁻³x⁻¹y⁻¹) | 178 | Shehper Thm 10 + Two-Hump; their expanded path (97/165) is shorter in both accountings |

Correction record: we had wrongly assumed all PPO solutions were a subset of
greedy-solved. The paper's *constant*-horizon PPO solutions were; its
*variable*-horizon PPO explicitly solved two greedy failures (pp. 19–21),
one of which is u102.

Why these fell to our greedy and not theirs: **unknown.** Our earlier claim
("solutions lie just past the published length cap") is false — the paper's cap
for these instances is 20, and independent replay shows both our solutions have
peak individual relator length 11, well inside every cap. The difference must
lie in search implementation details, not the cap.

### 2. Independent reproduction: idx 32 is AC-equivalent to AK(3)

A 30M-step simulated-annealing walk (cap 60) reduced unsolved instance u032
(len 14) to total length 13; the reached presentation is **AK(3)**
(x³=y⁴, xyx=yxy) up to generator swap, **relator inversion**, and cyclic
rotation (equivalence ops verified by independent replay in the adversarial review). Certificate:
`cert_reduce_32_seed1.json` (3,722,848 moves, replay-verified). Reproduces the
paper's structural finding by an independent method; also validated that our
pipeline handles multi-million-move ledgers.

### 3. Negative computational evidence on the two true orphans
*(softened after review: this is evidence from specific search configurations,
not a demonstrated obstruction)*

The paper's two irreducible length-14 presentations
(r₁ = x⁻¹y²xy⁻³, r₂ = x⁻¹·(yx²y^{±1}x⁻²); dataset idx 0 and 1) resisted:

- greedy, cap 30, 3M expanded nodes: no trivialization found (NOTE: this does
  NOT certify shell exhaustion — search stopped at the node budget with a
  nonempty frontier; a certified bounded-shell enumeration is future work);
- meet-in-the-middle — 2.5M-state backward ball around trivial + 2.5M forward
  nodes: no contact;
- annealing walker, cap 60, two-sided — 90M iterations (idx 0, two seeds) and
  60M (idx 1): never observed total length < 14 (idx 32 control dipped to 13
  within 30M);
- annealing walker, cap 60, one-sided (both modes) — 60M iterations each on
  idx 0: never below 14.

Honest scope (per adversarial review): the four methods share code and are
correlated, not independent; iteration counts across methods are not a common
unit; run logs/seeds were not all retained as immutable manifests; and one
control instance is a thin baseline. What this licenses: "across all retained
search configurations, no run found a sub-14 representative of either orphan"
— negative computational evidence only, NOT an invariant-level obstruction
(both orphans' exponent-sum matrices have det −1, so abelianization gives no
obstruction; no actual invariant has been exhibited).

The contrast with the idx 32 control is suggestive but rests on a single
control instance. No invariant explaining the resistance has been exhibited;
finding one (or ruling classes out via finite-quotient orbit computations) is
the mathematically substantive next step.

### 4. Finite-quotient AC-orbit sieve: no obstruction in 9 groups

`quotient_sieve.py` (idea from the adversarial review): for G in {S3, D4, A4,
F20, S4, A5, S5, PSL(2,7), PSL(2,11)}, computed the full AC-orbit partition of
G×G and tested whether the orphans' image pairs leave the generating-pair
orbit — exhaustive generating-pair enumeration for the seven small groups,
250 SAMPLED pairs for the two PSL groups. Result: **no obstruction** — for
orphans, AK(3), and both trivializable controls (controls passing is a smoke
test, not a soundness proof). All tested generating pairs lay in one AC-orbit
class per group.

**Round-2 review correction — this route is mathematically closed:** by
Borovik–Lubotzky–Myasnikov ("The finitary Andrews–Curtis conjecture",
arXiv:1103.1295), AC-components of normally generating tuples in ANY finite
group are completely determined by abelianization. The orphans' exponent-sum
matrices are unimodular (det −1), so their images lie in the generator pair's
class in every finite quotient — no finite group can ever obstruct them. The
sieve outcome was theorem-predicted, not a discovery; it stands only as an
independent computational illustration of BLM. Obstructions, if any, must come
from INFINITE quotients with decidable normal forms or genuinely
noncommutative invariants (Fox/relation-module).

## Adversarial review (2026-07-21)

A clean-room adversarial review (the AI reviewer) independently re-implemented
the AC-move semantics from the literature and replayed all certificates:
u066 and u102 replay exactly (0 divergences over 167/178 moves; peak relator
length 11), and the full 3,722,848-move u032 reduction replays exactly.
The review BROKE our original u102 novelty claim (Shehper Thm 10), the
"past the published cap" causal story (cap was 20, peak was 11), and the
"shell exhausted / rigidity" framing — all corrected above. It also flagged
input-validation gaps in ac_verify.py (malformed alphabets/booleans could
pass), since hardened; and confirmed the Prover9 encoding is sound and
complete for rank-2 AC-equivalence (second-relator conjugation is derivable
via swap; THEOREM PROVED cannot be a false positive on well-formed inputs).

## Methodology

Certificate-first discipline (adhd-derived): the verifier was written and
self-tested *before* any search; searchers cannot declare success — only an
independent replay PASS counts. Search stack, in escalation order:

1. `ac_search.py` — greedy best-first on total relator length, length cap as
   the key knob. 2 hits.
2. `ac_sweep.py` — parallel portfolio sweep of all 657 unsolved (8 workers,
   ~16 min): the 2 hits; escalated pass (1M nodes, cap 32, 100 shortest): 0.
3. `ac_mitm.py` — bidirectional meet-in-the-middle via move invertibility.
   Sanity-validated; no orphan contact.
4. `ac_anneal.py` — deep annealing walk, O(path) memory, snapshot on any
   below-start length. Produced result 2 and the rigidity evidence in 3.

## Reproduction

```
cd maths/andrews-curtis
uv run python ac_verify.py certs/cert_u066.json     # exit 0 = PASS
uv run python ac_verify.py certs/cert_u102.json
uv run python selftest_ac.py                        # verifier self-test
```

## Next escalation (not yet run)

Prover9/ATP-style encoding (Lisitsa's method: the only approach that has
cleared instances needing 1000+ move sequences) pointed at idx 0/idx 1; and/or
learned macro-moves. The orphans are beyond breadth-limited and
vanilla-annealing reach.

## Sources

- Shehper et al., arXiv:2408.15332 (dataset, orphan identification)
- Lisitsa, MS_n(w*) trivializations: livrepository.liverpool.ac.uk/3187270,
  SSRN 4882597, 5100345 (MS_9, 8634 moves), Zenodo 14647749
- Lisitsa, AK(3) stable trivialization revisited: arXiv:2501.18601
- Lackenby, thickenable presentations: arXiv:2606.06122

## Certificate-length comparison vs Two-Hump (2026-07-21, late)

We regenerated the Two-Hump greedy solutions locally (their notebook code,
numba-stubbed; u066: 43 supermoves / 438 nodes / 2.6s; u102: 37 / 350 / 2.0s —
u066 matches their Table 4 GS-Sub=43 exactly) and expanded each supermove path
into elementary moves via orbit-bridging BFS (`expand_twohump.py`; their states
are canonicalized up to swap/inversion/rotation). Composed ledgers PASS
ac_verify — i.e. we independently verified two Two-Hump results at the
elementary level.

| Instance | ours | theirs (cycle=1) | theirs (classical, cycle-k=k conj) |
|---|---|---|---|
| u066 | 167 | 114 | 216 |
| u102 | 178 | 97  | 165 |

Verdict: **no robust shorter-certificate claim.** u102: theirs shorter in both
accountings. u066: currency-dependent (ours shorter classically only), and
their PPO path (28 supermoves) would likely dominate anyway. The residual
contributions are the expansion/cross-validation pipeline and elementary-level
verification of their solutions. Expanded certs: certs/cert_twohump_*.json.

## Shell enumerations & the equivalence discovery (2026-07-21, round-3 execution)

**DISCOVERY (novelty check pending):** the classical Burns–Macedońska length-14
candidate ⟨x⁻¹y²x=y³, y⁻¹x²y=x³⟩ is **AC-equivalent to orphan idx1**
(MS(2, yx²y⁻¹x⁻²)). Found by Two-Hump GS-Sub (14 supermoves, cap 25); converted
by orbit-bridging into a 36-elementary-move certificate
(`certs/cert_sym_equiv_orphan1.json`), independently replayed: terminal state in
idx1's swap/inversion/rotation orbit. Two of the three open length-14 candidates
are ONE problem.

**Complete bounded-shell enumerations** (their engine, total-length < 25,
searches EXHAUSTED below node budgets — runs/hunt_manifest.jsonl):
- idx0 component: 168,304 canonical states — contains no trivial, no AK(3..7), no idx1.
- idx1 (≡ symmetric) component: 135,892 canonical states — no trivial, no AK(3..7), no idx0.
- Corollary (engine-relative, correctly scoped): no path that STAYS below
  total length 25 connects either component to a trivializable state. (A
  sub-25 state may still trivialize via excursions above the cap.)
- CAVEAT (must verify before print): assumes their supermove closure equals
  elementary-AC closure within a total-length cap (plausible — rotation-
  canonicalized cyclic words make conjugation free — but unproven by us).

ATP micro-study v2 (with auto_denials fix, artifacts in prover9/microstudy/):
all four sanity variants (v1/v2 × narrow/widened) PROVED in ~0.02s, confirming
the round-3 falsification of our "encoding fragility" claim.

Cap-30 hunts (30M nodes) running at report time.

## Round-4 corrections (2026-07-22)
- ac_verify.py gained an equivalence mode (finding 5); both equivalence certs PASS.
- Enumeration figures (168,304 / 135,892) are GS-Sub ENGINE-relative exhaustions,
  not yet independently-confirmed component cardinalities (class-BFS with 4
  validation gates designed, pending). "Exactly two classes" claim withdrawn:
  certificates prove two equivalence PAIRS; idx0 vs idx1 inequivalence is only
  known below cap 25, engine-relative.
- Shehper's four MS->AK(3) claims: NO ledgers exist in their repo (the AI reviewer audit,
  commit fd65d8f) — the conditional corollary must cite them as unverified.
- Novelty phrasing set to: "first public explicit elementary certificates known
  to us" (Two-Hump Table 2 groups P1/P2 under one label, no certificates).

## Reverse-engineering Two-Hump's 261 classes (2026-07-22, from their PUBLIC Table 2)

Parsed their full 1190-row classification (170 w-rows x 7 n-columns; 550 labeled
cells — exact) from the cached paper text; tested symmetry-quotient hypotheses.
RESULT: **no pure symmetry quotient reproduces their partition** (H1 rot/inv/swap:
550 keys; H2 +gen-inversions and H3 +full-signed: 275 keys with both splits and
merges vs their labels). DECISIVE FINGERPRINTS OF PATH-BASED MERGING:
- 354/550 members carry class-labels SHORTER than their own length (= paths to
  shorter representatives existed in their pipeline);
- class 14_2 (contains BOTH P1 and P2, per their own table): 6 members = 3
  sigma-pairs = 3 distinct sigma-keys — only connecting paths can unify them;
- class 14_1 (idx0's class): 36 members, lengths 14-21, exactly 18 sigma-pairs.

CONSEQUENCES (round-6 hardened wording): The Two-Hump partition is not
reproduced by any tested pure symmetry quotient. Cyclic rotation, relator
inversion, and relator ordering preserve length, and all 550 parsed
presentations are already cyclically reduced (verified 0/550 length changes),
so cyclic-word normalization cannot explain the 354 members whose class-label
length is below their own length. A uniform Whitehead/Aut(F2) quotient cannot
explain the partition either: sigma alone produces 214 pairs crossing their
class boundaries. Best-supported interpretation: Table 2 records connection
information computed through their AC/substitution search — strong evidence of
unpublished connections (plausibly incl. P1-P2), though the table does not
reveal whether replayable paths were retained. To the best of our knowledge,
our two ledgers remain the first public explicit machine-checkable certificates
for the stated frontier equivalences; the novelty is PUBLIC REPLAYABILITY, not
priority over their unpublished classification computation.

SIGMA-MERGE COROLLARY (round 6, new): the 550 unsolved form 275 sigma-pairs
(61 intra-label, 214 CROSS-label). Joining their partition with sigma-edges
gives 133 components. Conditional corollary: if sigma is AC-realized on all
214 cross-label pairs, their 261 classes collapse to at most 133. Our two
certificates are intra-class and authorize none of the 214 yet — but the 214
pairs are now a PRIORITIZED CERTIFICATE-HUNT LIST: every sigma-certificate on
a cross-label pair is a new, publishable class-merger. (Parse validation:
all 261 Table-3 occurrence counts reproduced, sum 550, zero mismatches.)

HUNT PORTFOLIO: Table 2 supplies 36 members of idx0's class (lengths
14x2,15x4,17x2,18x6,19x12,20x4,21x6) and 6 of idx1's (14x2,15x4). Start
multi-source hunts from shortest/corridor-friendly members; the length spread
gives ENDPOINT lengths, not path peaks — use strict cap 32 first pass, cap 40
as heuristic escalation only. Script: reverse261.py.

## Sigma-factory pilot (2026-07-22, sigma_pilot.py)

Pairing machinery validated: the 550 unsolved form exactly 275 sigma-pairs,
214 cross-label, 61 intra — reproducing the round-6 counts independently.

PILOT v1 (10 shortest cross-label pairs, all length 15, their-greedy, strict
cap L+11=26, budget 3M nodes, both directions): **0 hits, and every search
EXHAUSTED its frontier** (~38-39k canonical states, nodes==seen << budget).
So these are engine-relative DISCONNECTIONS at cap 26, not budget misses:
each component is closed below total length 26 and does not contain its
sigma-partner. The R1 certificates' cap-25 success on the length-14 pairs was
NOT generic — sigma-realization on the 214 list needs higher excursions.

STRUCTURAL OBSERVATION (cost-halving): the reverse-direction search is the
sigma-mirror image of the forward search (sigma commutes with the move set and
preserves length), so fwd/rev explore isomorphic graphs — confirmed
empirically: identical node counts on all 10 pairs, both directions. Only one
direction per pair needs hunting; all sweeps are now fwd-only.

RUNNING (detached): staged sweep — all 214 pairs at cap L+11, then 30
shortest at L+14, then 12 shortest at L+17 (budget 3M each, sequential).
Results append runs/sigma_pilot.jsonl; hit paths save to
runs/sigma_pair_*_path.json (bridge + ac_verify before ANY claim).

## Round-7 corrections (2026-07-22, adversarial review of MANUSCRIPT v2.0)

Both theorems SURVIVED full independent replay (packaged counts, peaks,
terminal states, hashes all confirmed). Corrections applied in v2.1:

1. **Frontier statement was WRONG in v2.0's abstract**: unconditional
   AC-triviality is known only through total length 12 (MM); at length 13
   every case is trivializable OR AK(3)-equivalent (HR), and AK(3) — itself
   length 13 — is open. "Verified frontier at 13" overstated.
2. **Verifier accounting bug (real code bug)**: classical rotation costs were
   computed against INITIAL relator lengths, not state-at-move-time. Fixed in
   ac_verify.py; convention now: cycle-by-k on length-L relator =
   min(k mod L, L-k mod L) conjugations, state-aware. CORRECTED CURRENCIES:
   **36 packaged / 58 classical** and **85 packaged / 155 classical**
   (supersede ~57/~143 everywhere). Regression test added to selftest_ac.py.
3. Equivalence-mode validation gaps closed (target/reached fields now
   strictly validated; malformed booleans/zeros rejected — previously passed).
   Equivalence-mode + cycle-accounting self-tests added.
4. §4 scope tightened: the conditional collapse concerns the SIX-CASE
   Miller-Schupp benchmark, not the (never exhaustively classified) full
   length-14 stratum.
5. §5 wording: "not a symmetry quotient" → "not reproduced by any of three
   TESTED symmetry quotients"; "only connecting paths can unify" →
   "consistent with connection information beyond the tested symmetries".
6. Off-by-one: their engine accepts states with total length < max_len
   (strict), so cap-25 exhaustions license "cannot stay strictly below 25"
   (i.e. must reach >= 25), not "must exceed 25". Same for the sigma pilot
   (< 26).
7. **enum_shell.py invalidation now documented and quarantined**: the
   class-BFS enumeration was caught incomplete by its own gate (recorded at
   discovery in enum_raw.py but never in RESULTS.md — fixed now). Artifacts
   moved to invalidated/ with a failure README. Its numbers are meaningless.
8. Artifact gaps closed: MANIFEST.json (hashes/commands/expected outputs),
   LICENSE (MIT, user to confirm), repro.sh no longer masks failures,
   reverse261.py now HARD-ASSERTS its validations (V1: all 261 Table-3
   occurrence counts match Table-2 membership; V2: 0/550 cyclic-reduction
   changes; V3: 275/214/61 sigma-pairs and the 133-component computation).
9. Sigma-pilot v1 frozen as immutable manifest (runs/sigma_pilot_v1_frozen.json,
   with engine/script hashes); exhaustion field now requires
   nodes == seen < budget. review verdict: both the exhaustion inference and
   the fwd/rev sigma-mirror redundancy argument are SOUND.
10. Bibliography verified end-to-end by research agent (all items sourced).
    PROVENANCE CORRECTION: the classical presentation P1 traces to Johnson
    1980 (LMS LNS 42, p. 41) and enters the AC literature as Burns-Macedonska
    1993 "Possible Counterexample 1", credited to D. Solitar — NOT Rapaport
    1968 (BM cite Rapaport for a different example) and NOT Akbulut-Kirby.

Remaining pre-arXiv blockers: user decisions (affiliation, credit model,
license confirmation, repo+DOI), AC-19 membership-audit script (in-session
audit must be re-committed as script + hashed report), venue-format
typesetting, final independent read of v2.1.

## Bottleneck-Dijkstra ladder (2026-07-22, worktree ac-bridge-campaign)

Minimax-optimal bidirectional search (ak_bottleneck.py v2 -> bn.cpp, 11.4x,
regression-gated bit-for-bit vs Python and vs the GS-Sub enumerations:
cap-25 components exactly 1,532,732 / 135,892 / 168,304).

POSITIVE (all replayed by ac_verify, equivalence mode):
- MS(3,yx2y) ~ AK(3): greedy path peak 22 (71 mv cert); bottleneck search
  proves OPTIMAL minimax barrier = 19 (66-mv cert, cert replays PASS).
- MS(3,y-1x2y-1) ~ AK(3): 13-mv cert (5 supermoves).

NEGATIVE LADDER (engine-relative, GS-substitution graph, three sources
ak / p16=form1 / p25=form2 — verdicts cover ALL THREE pairwise):
- cap 26 EXHAUSTED (6,212,968 states): no bridge with bottleneck <= 25.
- cap 27 EXHAUSTED (13,504,944 states): no bridge with bottleneck <= 26.
- cap 28 hit 40M-settled budget at barrier 27: <= 27 undecided.

QUANTIFIED ASYMMETRY (the headline number): within the GS graph,
  d_minimax(MS(3), AK(3)) = 19 exactly, while
  d_minimax(MS(2) forms, AK(3)) >= 27, and d_minimax(p16, p25) >= 27.
The MS(2) quartet is not just slower — it is at least 8 energy levels
farther from AK(3) than the MS(3) pair in minimax distance.

Next lever if deepening: no-parent lean mode + layer parallelism (round-10
suggestions) to push the cap-28 layer past 40M within RAM.

## Pitfall-claim precision fix (2026-07-22, pre-submission live re-run)

The auto_denials pitfall was REPRODUCED LIVE before submission and the
manuscript's mechanism claim corrected: the unfixed 4-disjunct run finds NO
proof at all (0 THEOREM PROVED in 60s and 300s; 36,600+ given clauses;
Prover9 warns split denials sharing constants may subsume one another's
descendants), while the fixed run proves in 0.02s and the unfixed
SINGLE-disjunct control proves instantly. The earlier wording ("silently
converts found proofs into SEARCH FAILED") over-narrated internals never
observed; corrected to the empirical statement. Demonstrating outputs:
prover9/microstudy/pitfall-evidence/.

## Round-14 corrections (final full-context review before freeze)

1. PITFALL RE-CORRECTED: the round-13-era "no proof found at all" claim was
   itself a log-reading error (grep for the THEOREM PROVED banner, which
   prints only on successful termination). The shipped unfixed log contains
   % Proof 1 and % Proof 2 at 0.00 s: two of four disjuncts ARE refuted;
   the run continues for the remaining conclusions and exits SEARCH FAILED.
   The original "found proofs, continued, reported SEARCH FAILED" reading
   was correct. Evidence regenerated with a graceful in-input budget
   (SEARCH FAILED footer captured); two evidence files that had been
   truncated to zero bytes by a scrubbing bug were regenerated.
2. TITLE re-corrected: "shortest open cases" indefensible (AK(3), length 13,
   is open and unresolved here) -> "Machine-checkable equivalence
   certificates at the length-14 Andrews-Curtis frontier".
3. S6 sigma-pilot sentence no longer cross-references Theorem 6 (P1/P2 are
   not sigma-partners); stated as separate evidence.
4. Unsupported clean-room-replay sentence removed (not licensed by the
   shipped artifact).
5. "One-command reproduction" -> "one-command checking of the self-contained
   claims"; requirements.txt and prover9/README wording narrowed.
6. Stale pyproject.toml hash in MANIFEST repaired.
