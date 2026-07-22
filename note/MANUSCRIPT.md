# Machine-checkable equivalence certificates at the length-14 Andrews–Curtis frontier

**Manuscript v3.1 — 2026-07-22. Supersedes v2.1 (v3.1 = v3.0 + round-12 referee fixes:
representative-level Theorem-6 language, exact §5 growth figures, extended AC-19 audit,
Theorem-6 record validator, terminology, missing reference). New in v3.0: Theorems 3–4 (both MS(3) cases
certified AC-equivalent to AK(3) — two of the four previously uncertified published claims are
now unconditional), the exact GS-bottleneck value 19 for MS(3), the ≥ 27 GS-bottleneck floor
for both MS(2) components (quantified asymmetry), the committed AC-19 membership audit, and an
independent re-derivation of the bounded component enumerations.**

Joe Carr¹
*¹ Independent Researcher (joe.carr.data@gmail.com). ORCID 0000-0003-4063-3243. This work
was carried out in collaboration with AI systems; per publisher and arXiv policy, AI systems
are not listed as authors, and their contributions are described in the disclosure statement
(§8).*

---

## Abstract

In rank 2, unconditional verification of the Andrews–Curtis conjecture stands at total relator
length 12: every balanced presentation of the trivial group on two generators with total
length at most 12 is AC-trivializable (Miasnikov–Myasnikov); at length 13, every such
presentation is AC-trivializable or AC-equivalent to the Akbulut–Kirby presentation AK(3) —
itself of length 13 and open (Havas–Ramsay). At length 14, the reinforcement-learning campaign
of Shehper et al. reduced the Miller–Schupp family to six hard presentations: four stated to
be AC-equivalent to AK(3) — with no move sequences published — and two left unresolved. We
prove four explicit AC-equivalences among these six, as machine-checkable elementary-move
certificates replayable in under one second by a small dependency-free verifier:
(1) the classical candidate ⟨x,y | x⁻¹y²x=y³, y⁻¹x²y=x³⟩ (Johnson 1980; an AC-candidate since
Burns–Macedońska 1993, credited to D. Solitar), which equals MS(2, x⁻²y⁻¹x²y) up to rotation,
is AC-equivalent to the unresolved presentation MS(2, yx²y⁻¹x⁻²), in 36 packaged moves
(58 classical); (2) the other unresolved presentation MS(2, yx²yx⁻²) is AC-equivalent to
MS(2, x⁻²y⁻¹x²y⁻¹), in 85 packaged moves (155 classical); (3) **MS(3, yx²y) is AC-equivalent
to AK(3)**, in 66 packaged moves (101 classical); (4) **MS(3, y⁻¹x²y⁻¹) is AC-equivalent to
AK(3)**, in 13 packaged moves (22 classical). Theorems 3–4 are, to our knowledge, the first
public explicit certificates for any of the four AK(3)-equivalences stated without proof by
Shehper et al.; they render the MS(3) branch of the length-14 collapse unconditional. The
pairs of Theorems 1–2 are exchanged by the automorphism σ: x↦x, y↦y⁻¹, so those theorems
state that σ is AC-realized on the two remaining open classes — the analogue, at the open
frontier, of Panteleev–Ushakov's realization of Aut(F₂) on AK(n). The certified connected blocks of
the six-case benchmark are now {MS(3,yx²y), MS(3,y⁻¹x²y⁻¹), AK(3)}, {P1, MS(2,yx²y⁻¹x⁻²)},
and {MS(2,yx²yx⁻²), MS(2,x⁻²y⁻¹x²y⁻¹)}; the full collapse to AK(3) now depends on exactly the
two remaining uncertified MS(2) claims of Shehper et al. We complement the certificates with a
computer-assisted exhaustive minimax analysis of the canonical substitution-move (GS) graph:
the GS bottleneck distance from MS(3, yx²y) to AK(3) is exactly 19, while any GS path joining
MS(2, x⁻²y⁻¹x²y) or MS(2, x⁻²y⁻¹x²y⁻¹) to AK(3) — or to each other — must reach total
relator length at least 27 (exhaustions of 6,212,968 and 13,504,944 canonical states). We further
analyze the public classification table of the "Two-Hump" campaign (Fagan et al.), derive a
σ-merge program of 214 explicit candidate class mergers, and commit a membership audit of
their AC-19 solved set confirming all six benchmark presentations and AK(3) absent. All
certificates, both search engines, the verifier, and one-command reproduction scripts are
archived at https://github.com/joe-carr-data/ac-certificates (tag v1.0) and permanently at https://doi.org/10.5281/zenodo.21499081 (DOI 10.5281/zenodo.21499081).

## 1. Introduction

A balanced presentation ⟨x₁,…,xₙ | r₁,…,rₙ⟩ of the trivial group is **AC-trivializable** if it
can be transformed into ⟨x₁,…,xₙ | x₁,…,xₙ⟩ by a sequence of elementary moves: replacing some
rᵢ by rᵢ⁻¹, by rᵢrⱼ^{±1} (j≠i), or by w rᵢ w⁻¹ for a word w. The Andrews–Curtis conjecture
[AC65] asserts every balanced presentation of the trivial group is AC-trivializable; it has
stood open since 1965, with connections to the Zeeman conjecture and to 4-manifold topology
via the Akbulut–Kirby presentations AK(n) = ⟨x,y | xⁿ = yⁿ⁺¹, xyx = yxy⟩ [AK85].

**The rank-2 frontier.** Miasnikov–Myasnikov [MM03] proved that every balanced two-generator
presentation of the trivial group with total relator length ≤ 12 is AC-trivializable.
Havas–Ramsay [HR03] showed that at length 13 every such presentation is AC-trivializable or
AC-equivalent to AK(3); since AK(3) itself has total length 13 and remains open, AK(3) is the
unique minimal potential counterexample, and unconditional verification stops at 12. The
length-14 stratum has never been exhaustively classified. Within the Miller–Schupp family
[MS99] MS(n, w) = ⟨x,y | x⁻¹yⁿxy⁻⁽ⁿ⁺¹⁾, x⁻¹w⟩, Shehper et al. [S+24, §3.3] report six
length-14 presentations that resisted their greedy search:

- MS(2, x⁻²y⁻¹x²y) and MS(2, x⁻²y⁻¹x²y⁻¹),
- MS(3, yx²y) and MS(3, y⁻¹x²y⁻¹)   (the equal-sign MS(3) cases),
- MS(2, yx²yx⁻²) and MS(2, yx²y⁻¹x⁻²).

They state that the first four are AC-equivalent to AK(3); the last two are left unresolved
("the holdouts"). Crucially, **no move sequences for the four stated AK(3)-equivalences are
public**: the paper prints two unrelated paths, and an audit of the released repository, its
history, the associated Weights & Biases artifacts, the successor repository (ACSolverX), and
recorded talks found no ledgers (audit scope and date: §8; an unindexed or private artifact
cannot be excluded). The determination that the six failures are exactly the presentations
listed — in particular that the repeated MS(3) signs are correlated — follows from the paper's
count together with its released benchmark data, in which the two cross-sign MS(3) cases are
recorded as greedy-solved. **Theorems 3–4 below supply explicit public certificates for the
two MS(3) claims; the two MS(2) claims remain uncertified.**

Outside the Miller–Schupp family (up to the identification below), the classical presentation

  **P1 = ⟨x, y | x⁻¹y²x = y³, y⁻¹x²y = x³⟩**

appears in Johnson's 1980 lecture notes [J80, p. 41] and was posed as an Andrews–Curtis
candidate — credited to D. Solitar — as "Possible Counterexample 1" of the Burns–Macedońska
survey [BM93]. As relator words, P1 = (x⁻¹y²xy⁻³, y⁻¹x²yx⁻³), and its second relator is a
cyclic rotation of x⁻³y⁻¹x²y; hence P1 coincides, up to rotation, with MS(2, x⁻²y⁻¹x²y) — the
first of Shehper et al.'s stated AK(3) cases. The "Two-Hump" campaign [F+26] enumerated all
213,946 balanced presentations of total length ≤ 19 and released AC-19, a solved set of over
140,000 presentations; our committed audit (§8) confirms under their own canonicalizer that
all six benchmark presentations and AK(3) are absent from AC-19 and from its extended
release. Thus, within the named benchmarks and our audit scope, the length-14 presentations
with no public resolution were, before this work, the six benchmark cases; Theorems 3–4
resolve the two MS(3) cases into AK(3)'s class.

**Contributions.**
1. Four explicit AC-equivalence certificates (Theorems 1–4): the two σ-realization theorems
   on the open MS(2) classes, and the first public certificates connecting both MS(3) cases
   to AK(3) — making the MS(3) branch of the length-14 collapse unconditional (Corollary 5's
   dependency shrinks to the two MS(2) claims).
2. A computer-assisted exhaustive minimax analysis of the canonical GS-substitution graph:
   d_GS(MS(3,yx²y), AK(3)) = 19 exactly, while every GS path joining MS(2,x⁻²y⁻¹x²y) or
   MS(2,x⁻²y⁻¹x²y⁻¹) to AK(3), or to each other, must reach total length ≥ 27 — a quantified
   asymmetry between the "easy" and "hard" halves of the benchmark (§5).
3. An analysis of the public Two-Hump classification table (not reproduced by any of three
   tested symmetry quotients; fingerprints consistent with unpublished computed connections),
   a σ-merge program of 214 explicit candidate class mergers, and a committed AC-19
   membership audit (§6, §8).
4. Verified negative results and computational practice notes, including a Prover9 pitfall
   (`auto_denials`) that makes disjunctive-goal reachability encodings report SEARCH FAILED
   despite finding proofs of the reachable disjuncts (§7).

Every positive AC-equivalence and AC-trivialization claim in this paper ships as a
machine-replayable JSON move-ledger checked by an independent verifier; the analysis claims
of §5–§6 regenerate from committed scripts with hard validation gates; §8 gives one-command
reproduction.

## 2. Moves, conventions, and certificates

**Words and presentations.** Relators are words over {x, y, x⁻¹, y⁻¹}, encoded as integer
sequences (1 = x, 2 = y, negatives = inverses), always freely reduced. A state is an ordered
pair (r₁, r₂).

**Elementary moves.** Our ledgers use: (i) inversion rᵢ ← rᵢ⁻¹; (ii) multiplication
rᵢ ← rᵢrⱼ^{±1} (i ≠ j); (iii) conjugation by a single generator rᵢ ← g rᵢ g⁻¹,
g ∈ {x, y, x⁻¹, y⁻¹}; and (iv) cyclic rotation of rᵢ by k positions, packaged as one move.
Left rotation of a cyclically reduced relator r = uv (u the length-k prefix) equals
conjugation by u⁻¹: u⁻¹(uv)u = vu. **Both accountings are reported everywhere**: "packaged"
counts each move above as 1; "classical" counts a rotation of a length-L relator by k as
min(k mod L, L − k mod L) single-generator conjugations — the shorter direction — evaluated
against the relator's length *at move time*, and every other move as 1. (An earlier draft
computed rotation costs against initial relator lengths; adversarial review caught this, the
verifier now tracks state lengths, and a regression test pins the corrected counts.)

**Orbit convention.** The symmetry group Σ generated by (a) swapping r₁ ↔ r₂, (b) inverting
either relator, and (c) cyclically rotating either relator, consists entirely of
AC-realizable operations: swap is realized by a 6-move elementary identity, inversion is move
(i), rotation is move (iv). An **equivalence certificate** for P ~AC~ Q is a ledger
transforming P into some member of Σ·Q; the verifier checks membership in the full orbit
explicitly. All equivalences claimed below are therefore genuine AC-equivalences of the named
presentations.

**Certificates and verifier.** A certificate is a JSON file with fields `initial`, `target`,
`claim`, and `moves`. The verifier `ac_verify.py` (small, standard library only) re-derives
every move in exact integer arithmetic, trusts nothing about how a ledger was produced,
validates the shape and alphabet of every word field strictly, and in equivalence mode checks
that the terminal state equals the recorded `reached` state *and* that it lies in Σ·target.
The verifier was written and self-tested before any search ("certificate-first" discipline);
its self-test covers trivialization and equivalence modes, corrupted-ledger and
malformed-field rejection, cycle-move accounting, and a classical-count regression.

## 3. Four equivalence theorems

Throughout, MS(n, w) = ⟨x,y | x⁻¹yⁿxy⁻⁽ⁿ⁺¹⁾, x⁻¹w⟩. The six benchmark presentations:

| # | Presentation | Total length | Status in [S+24] | Status here |
|---|---|---|---|---|
| 1 | MS(2, x⁻²y⁻¹x²y) = P1 (up to rotation) | 14 | stated AK(3)-equiv., uncertified | ~ #6 (Thm 1) |
| 2 | MS(2, x⁻²y⁻¹x²y⁻¹) | 14 | stated AK(3)-equiv., uncertified | ~ #5 (Thm 2) |
| 3 | MS(3, yx²y) | 14 | stated AK(3)-equiv., uncertified | **~ AK(3) (Thm 3)** |
| 4 | MS(3, y⁻¹x²y⁻¹) | 14 | stated AK(3)-equiv., uncertified | **~ AK(3) (Thm 4)** |
| 5 | MS(2, yx²yx⁻²) | 14 | unresolved holdout | ~ #2 (Thm 2) |
| 6 | MS(2, yx²y⁻¹x⁻²) | 14 | unresolved holdout | ~ #1 (Thm 1) |

**Theorem 1.** P1 = ⟨x,y | x⁻¹y²x=y³, y⁻¹x²y=x³⟩ is AC-equivalent to MS(2, yx²y⁻¹x⁻²).
*Proof.* Certificate `cert_sym_equiv_orphan1.json`: 36 packaged moves (58 classical),
elementary peak total length 27 (single relator 17). Replay < 1 s. ∎

**Theorem 2.** MS(2, yx²yx⁻²) is AC-equivalent to MS(2, x⁻²y⁻¹x²y⁻¹).
*Proof.* Certificate `cert_idx0_equiv_mirror.json`: 85 packaged moves (155 classical),
elementary peak 33 (single relator 21). Replay < 1 s. ∎

**Theorem 3.** MS(3, yx²y) is AC-equivalent to AK(3).
*Proof.* Certificate `bottleneck_ak_f3_cert.json`: 66 packaged moves (101 classical),
transforming AK(3) into a Σ-orbit member of MS(3, yx²y); elementary peak 24 (single relator
15). A second, independently found certificate (`cert_ms3_yx2y_equiv_ak3.json`, 71 moves,
elementary peak 22) proves the same statement. Replay < 1 s each. ∎

**Theorem 4.** MS(3, y⁻¹x²y⁻¹) is AC-equivalent to AK(3).
*Proof.* Certificate `cert_ms3_yinvx2yinv_equiv_ak3.json`: 13 packaged moves (22 classical),
elementary peak 23 (single relator 14). Replay < 1 s. ∎

Verification data (clean re-run; full hashes, commands, and expected outputs in
`MANIFEST.json`):

| Certificate | SHA-256 (prefix) | Moves | Elementary peak total / single |
|---|---|---|---|
| cert_sym_equiv_orphan1.json | b8ead47e… | 36 (58) | 27 / 17 |
| cert_idx0_equiv_mirror.json | 6f55a391… | 85 (155) | 33 / 21 |
| bottleneck_ak_f3_cert.json | 8f16b97a… | 66 (101) | 24 / 15 |
| cert_ms3_yx2y_equiv_ak3.json | 9cfeff76… | 71 (106) | 22 / 15 |
| cert_ms3_yinvx2yinv_equiv_ak3.json | 20d9fd3d… | 13 (22) | 23 / 14 |

**Corollary (σ-realization at the frontier).** Let σ ∈ Aut(F₂) be x↦x, y↦y⁻¹. The pairs
(#1,#6), (#5,#2), and (#3,#4) are each exchanged by σ up to Σ. Theorems 1–2 therefore say
that σ is AC-realized on the two open MS(2) classes, with explicit elementary-move
witnesses — the frontier analogue of Panteleev–Ushakov's theorem [PU16, §3] that every
automorphism of F₂ is AC-realized on AK(n); and Theorems 3–4 show the third σ-pair lies in
AK(3)'s class, where [PU16] realizes all of Aut(F₂). Panteleev–Ushakov's §6.3 experiments
found automorphic equivalences among *random* Miller–Schupp presentations (their Table 3);
none of their listed pairs involves the presentations above (checked against the full text).
To our knowledge no published work states any of Theorems 1–4 with an explicit certificate.

**Discovery provenance.** All certificates were found by a three-stage pipeline:
(a) search on the canonical substitution-move ("GS") graph of [F+26] — greedy for Theorems
1–2 and the 71-move variant of Theorem 3 (which fell in seconds), and an exhaustive
bidirectional minimax (bottleneck-Dijkstra) search for the 66-move variant (§5);
(b) expansion of the resulting canonical-state path into elementary moves by orbit-bridging
breadth-first search (each consecutive canonical pair is bridged by explicit elementary
moves to an explicit orbit member); (c) independent replay by the verifier. The same
pipeline cross-validates two published Two-Hump trivializations at the elementary level (§7).

## 4. The certified component structure, and what remains conditional

The certified connected blocks of the six-case benchmark are now (each block is proven
connected by the named certificates; we do not claim these are maximal AC-components — indeed
Corollary 5 concerns evidence that they join):

```
  C₀ = { MS(3,yx²y), MS(3,y⁻¹x²y⁻¹), AK(3) }        (Theorems 3–4 — unconditional)
  C₁ = { P1 = MS(2,x⁻²y⁻¹x²y),  MS(2,yx²y⁻¹x⁻²) }   (Theorem 1)
  C₂ = { MS(2,yx²yx⁻²),  MS(2,x⁻²y⁻¹x²y⁻¹) }        (Theorem 2)
```

**Corollary 5 (conditional on the two remaining claims of [S+24, §3.3]).** Assume, as stated
but not certified in [S+24, §3.3], that MS(2, x⁻²y⁻¹x²y) and MS(2, x⁻²y⁻¹x²y⁻¹) are
AC-equivalent to AK(3). Then C₁ and C₂ join C₀, and **all six hard length-14 Miller–Schupp
presentations — including both holdouts and the classical candidate P1 — lie in the AC-class
of AK(3)**. Within this six-case benchmark, the remaining question is then exactly AK(3).

The dependency is now exactly two uncertified claims (reduced from four by Theorems 3–4),
and joining the three components requires two further edges: one connecting each MS(2)
component to C₀ (or one to C₀ and the two MS(2) components to each other). (The length-14
stratum as a whole has never been exhaustively classified, so this corollary concerns the
named benchmark.) Producing either explicit MS(2) → AK(3) certificate would make the
corresponding branch unconditional; §5 quantifies the computational barrier our searches
have established for such certificates.

## 5. Exhaustive minimax analysis: d_GS(MS(3), AK(3)) = 19 versus d_GS(MS(2), ·) ≥ 27

Both search engines operate on the canonical GS-substitution graph of [F+26]: vertices are
canonical states (pairs of cyclically reduced relators, canonicalized up to Σ), edges are
their substitution moves (cyclically aligned products with a cancelling junction), and the
**energy** of a vertex is its total relator length. For a path γ, define its **bottleneck**
B(γ) = max of energy over γ; for states S, T define d_GS(S, T) = min over GS paths of B(γ).
Our bidirectional multi-source bottleneck-Dijkstra implementation settles states in
nondecreasing bottleneck order (with collision candidates scored on both sides' labels and
optimal-termination), so exhaustion of all states below a bound is a complete search of that
energy sublevel. Two implementations — Python and an 11× C++ port — agree bit-for-bit on
regression gates (identical collision barrier on a known-equivalent pair; identical
component counts at exclusive cap 25).

**Theorem 6 (computer-assisted; engine-relative).** In the canonical GS-substitution graph,
with total cyclically reduced relator length as vertex energy:

  d_GS(MS(3, yx²y), AK(3)) = 19,

while

  d_GS(#1, AK(3)) ≥ 27,  d_GS(#2, AK(3)) ≥ 27,  and  d_GS(#1, #2) ≥ 27,

where #1 = MS(2, x⁻²y⁻¹x²y) and #2 = MS(2, x⁻²y⁻¹x²y⁻¹) are the searched representatives.
(The bounds are stated for these two presentations only: their block-mates #6 and #5 are
AC-equivalent to them by Theorems 1–2, but elementary AC-equivalence does not transfer d_GS
bounds, so no bound is asserted for the other representatives.) Thus the two searched MS(2)
representatives have GS bottleneck at least eight total-length units above the exactly
determined MS(3) bottleneck.

*Evidence.* Upper bound and exactness for MS(3): the minimax search from {AK(3), MS(3,yx²y)}
collided at barrier 19 after settling all states of lower barrier; the barrier-19 GS path
expands to the verified 66-move certificate of Theorem 3. Lower bounds: the exclusive-cap-26
search from the three sources {AK(3), MS(2,x⁻²y⁻¹x²y), MS(2,x⁻²y⁻¹x²y⁻¹)} exhausted
6,212,968 canonical states without any cross-source intersection, excluding every GS path of
bottleneck ≤ 25; the exclusive-cap-27 search exhausted 13,504,944 states, excluding
bottleneck ≤ 26. A cap-28 run reached its 40-million-state budget while processing barrier
27 and is inconclusive for bottleneck 27. ∎

**Scope restrictions (essential).** These are statements about the GS-substitution graph:
they are not AC-distance lower bounds, not elementary-path peak bounds, not move-count
bounds, and not evidence of AC-inequivalence. The GS generator emits only products with a
cancelling junction, so legal elementary multiplications without such a junction are outside
this graph; the corridor joining #1 and #2 to AK(3) — which exists if the two
remaining claims of [S+24] are correct — may open at GS bottleneck 27, at a higher level, or
only through non-GS elementary moves. Likewise, 19 is the exact minimax barrier *in the GS
graph*; this does not prove 19 optimal among elementary AC paths, nor 66 moves a shortest
certificate — the 66-move certificate is *derived from* an optimal-barrier GS path (its
expanded elementary peak, 24, is a separate quantity). All runs are computer-assisted;
source hashes, run records, and regression gates ship in the archive.

**Structural reading.** The asymmetry has a local explanation visible in first
neighborhoods: the MS(3) forms (relator split 9+5) have GS moves climbing only one unit
above their starting energy 14, while every first GS move from an MS(2) form (split 7+7)
jumps to energy 17 or 19. The exhaustion data also separates the two searched MS(2)
representatives: the sublevel region reachable from #2 grows by ×5.97 from energy ≤ 25 to
≤ 26 (424,352 → 2,534,472 settled states) versus ×2.39 for #1 (356,836 → 851,836), and at
the budget-terminated barrier-27 processing the partial settled counts are 5,640,276 (#2)
versus 1,987,856 (#1) — different basin geometry, not merely a later copy of the MS(3)
corridor. (All figures re-derived from the committed run records by
`validate_bottleneck.py`.)

**Independent re-derivation of the bounded enumerations.** At exclusive cap 25 the search
settles exactly 135,892 states from the C₁ representative and 168,304 from the C₂
representative — reproducing, with an independent search implementation (shared move
generator), the engine-relative component enumerations previously reported for these
classes, and adding the AK(3)-side count of 1,532,732 states below total length 25. The
three components are pairwise disjoint below total length 25, 26, and (per the above)
their pairwise joins require energy ≥ 27.

## 6. The Two-Hump classification table and the σ-merge program

[F+26] groups its 550 unsolved presentations into **261 equivalence classes** (their Tables
2–3) without publishing the classification algorithm or any connecting paths. We
reverse-engineered what the partition *can* and *cannot* be (script `reverse261.py`; hard
assertion gates: 170 rows, 550 labeled cells, all 261 published per-class occurrence counts
reproduced exactly, 0/550 length changes under cyclic reduction).

**Not a tested symmetry quotient.** Canonical forms under (H1) rotation + inversion + swap
give 550 distinct keys; adding generator inversions (H2) or all signed permutations (H3)
gives 275 keys that both split and merge their classes. None of the three reproduces the
partition; untested quotients cannot be excluded, but the fingerprints point elsewhere:
354/550 members carry class labels shorter than their own (cyclically reduced) length, and
their class 14₂ contains six members with three distinct H2-keys. The most plausible explanation is that
the table records connection information computed in the course of their search. This
constitutes strong evidence of unpublished AC-connections — including, plausibly, a path for
our Theorem 1 pair, since their table assigns both presentations the same class label.
Accordingly, the novelty we claim for Theorems 1–4 is public replayability, not priority
over unpublished computations.

**The σ-merge program.** The 550 unsolved presentations pair perfectly under σ into 275
pairs; 61 intra-class, **214 crossing their class boundaries**. Joining their partition with
the σ-edges yields 133 components (validated in `reverse261.py`). Conditionally: if σ is
AC-realized on all 214 cross-label pairs, the 261 classes collapse to at most 133. Each
certified cross-label σ-pair is an individually publishable class merger. A pilot sweep
(their-greedy engine, strict caps L+11): the ten shortest cross-label pairs all *exhaust*
their bounded components without contact — engine-relative disconnections, consistent with
§5's finding that σ-realization on these classes requires substantial energy excursions;
the full stratified sweep is future work. (Forward and reverse hunts are σ-mirror images —
proven by the length-preserving automorphism argument and confirmed by identical state
counts — halving the program's cost.)

## 7. Negative results and computational practice notes

**Finite quotients can never obstruct these classes.** By Borovik–Lubotzky–Myasnikov [BLM11]
the AC-components of normally generating pairs in any finite group are determined by
abelianization; the exponent matrices of all presentations above are unimodular, so their
images lie in the generating pair's component in every finite quotient. Our computational
sieve over nine finite groups illustrates the theorem. Obstructions, if any exist, must come
from infinite quotients or genuinely noncommutative invariants.

**Unguided saturation fails far below the frontier.** Prover9, on Lisitsa's implication-goal
encoding of AC-reachability (which has trivialized instances needing 1000+ moves under expert
guidance [Lis18, Lis25]), cannot re-prove a known 167-move trivialization in 2 h; E (auto and
auto-schedule) fails in 15 min. Bounded, structured search — not saturation — is currently
the only working route at this scale.

**A Prover9 pitfall worth recording.** On Horn reachability encodings whose goal is a
disjunction (e.g. "trivializable ∨ reaches AK(3)"), clausification of the negated goal
yields one denial (negative clause) per disjunct; Prover9's default `auto_denials` setting
then treats these as separate conclusions and raises `max_proofs` to their number (its log
prints `% assign(max_proofs, 4)`). This is documented behavior — the manual states that
multiple denials in a Horn set are assumed to be "separate conclusions" with "a separate
proof of each" [McC] — but for a disjunctive goal it silently changes the success criterion
from "prove any" to "prove all." In our four-disjunct sanity instance the unfixed run finds
refutations of two disjuncts within 0.01 s (`% Proof 1`/`2` blocks in the log) yet continues
searching for the remaining conclusions, exhausts its budget, and exits SEARCH FAILED —
easy to misread as total failure, since the THEOREM PROVED banner is printed only on
successful termination. Under `clear(auto_denials). assign(max_proofs,1).` the same input
terminates with THEOREM PROVED in 0.02 s; single-disjunct goals are unaffected. We
initially misattributed these failures to encoding fragility; the corrected calibration
matrix and the demonstrating outputs are in the repository.

**Elementary-level cross-validation of [F+26].** Our expansion pipeline regenerated their
greedy solutions for two solved instances (43 and 37 supermoves, the former matching their
published table exactly) and produced composed elementary ledgers passing our verifier (114
and 97 packaged moves). This validates their published solutions at the elementary-move
level, independently of their code.

**Invalidated artifacts are retained, quarantined.** An earlier attempt at an independent
elementary-move class enumeration was caught incomplete by its own validation gate; its
artifacts are quarantined in the archive (`invalidated/`) with a failure record. The §5
re-derivation supersedes it for the component counts.

## 8. Reproduction, audit scope, and data availability

One-command checking of the self-contained claims from the artifact archive (`./repro.sh`,
no failures masked; third-party-dependent analyses are skipped, with a truthful PARTIAL
banner, until their inputs are regenerated):
Theorems 1–4 replay; verifier self-tests + accounting regression; Table-2 analysis with hard
validation gates; the Theorem-6 record validator (`validate_bottleneck.py`: consistency of
every §5 figure against the committed run records, source hash included); the committed
AC-19 membership audit (`ac19_audit.py`, hard assertions
under [F+26]'s own canonicalizer: the positive anchor u066 present in AC-19; all six
benchmark presentations and AK(3) asserted absent from BOTH AC-19 (140,535 entries) and its
extended release (156,762); dataset hashes pinned). The archive contains: the verifier and self-test;
all certificates; both search engines (`ak_bottleneck.py`, `bn.cpp`) with their regression
gates; `MANIFEST.json` (full SHA-256 hashes, commands, expected outputs) and `LICENSE`; run
records including the frozen σ-pilot and the §5 exhaustion records; provenance notes (with SHA-256 hashes) for the
third-party inputs used by the parsers; the quarantined invalidated artifacts with their
failure records; and the claims ledger (`RESULTS.md`) documenting every retracted claim and
its correction. Repository: https://github.com/joe-carr-data/ac-certificates (release tag v1.0); permanent archive: https://doi.org/10.5281/zenodo.21499081 (DOI 10.5281/zenodo.21499081).

**Audit scope for the novelty statement** (as of 2026-07-22): arXiv (2408.15332 v1/v2;
2606.21611 incl. appendices; 1609.00325), the AC-Solver repository (HEAD and history), its
W&B artifacts, the ACSolverX repository and both AC-19 releases (membership audited under
their canonicalizer), the MATH-AI @ NeurIPS 2025 workshop paper on this problem family,
recorded talks, and a commissioned deep-research literature sweep. "First public" means: not
found in any of these; an unindexed or private artifact cannot be excluded, and [F+26]'s
table is itself evidence that stronger unpublished computations exist (§6).

**AI assistance disclosure.** Search code, certificates, verification tooling, and this
manuscript were produced in a human-directed collaboration with AI systems; every
mathematical claim rests on the replayable certificates and scripts in the archive, not on
AI assertion. The development record, including all corrected intermediate claims, is
documented in the archived claims ledger (`RESULTS.md`).

## References

- [AC65] J. J. Andrews, M. L. Curtis, *Free groups and handlebodies*, Proc. Amer. Math.
  Soc. 16(2) (1965), 192–195. doi:10.1090/S0002-9939-1965-0173241-8
- [AK85] S. Akbulut, R. Kirby, *A potential smooth counterexample in dimension 4 to the
  Poincaré conjecture, the Schoenflies conjecture, and the Andrews–Curtis conjecture*,
  Topology 24(4) (1985), 375–390. doi:10.1016/0040-9383(85)90010-2
- [BLM11] A. Borovik, A. Lubotzky, A. Myasnikov, *The finitary Andrews–Curtis conjecture*,
  arXiv:1103.1295.
- [BM93] R. G. Burns, O. Macedońska, *Balanced presentations of the trivial group*,
  Bull. London Math. Soc. 25(6) (1993), 513–526. doi:10.1112/blms/25.6.513
- [F+26] L. Fagan, M. Tarquini, A. Shehper, M. Manko, A. Gruen, C. Huang, G. Butbaia,
  D. Passaro, S. Gukov, *The Two-Hump Problem: Bridging the Difficulty Gap in Mathematical
  Reinforcement Learning*, ICML 2026, arXiv:2606.21611.
- [HR03] G. Havas, C. Ramsay, *Breadth-first search and the Andrews-Curtis conjecture*,
  Internat. J. Algebra Comput. 13(1) (2003), 61–68. doi:10.1142/S0218196703001365
- [J80] D. L. Johnson, *Topics in the Theory of Group Presentations*, London Math. Soc.
  Lecture Note Ser. 42, Cambridge Univ. Press, 1980 (p. 41).
- [Lis18] A. Lisitsa, *The Andrews–Curtis conjecture, term rewriting and first-order
  proofs*, ICMS 2018, LNCS 10931, Springer, 343–351. doi:10.1007/978-3-319-96418-8_41
- [Lis24] A. Lisitsa, *New Andrews–Curtis trivializations for Miller–Schupp group
  presentations*, Examples and Counterexamples 6 (2024), 100168.
  doi:10.1016/j.exco.2024.100168
- [Lis25] A. Lisitsa, *Stable Andrews-Curtis trivialization of AK(3) revisited. A case
  study using automated deduction*, J. Computational Algebra 16 (2025), 100041.
  doi:10.1016/j.jaca.2025.100041 (arXiv:2501.18601)
- [MM03] A. D. Miasnikov, A. G. Myasnikov, *Balanced presentations of the trivial group on
  two generators and the Andrews-Curtis conjecture*, arXiv:math/0304305.
- [MS99] C. F. Miller III, P. E. Schupp, *Some presentations of the trivial group*, in
  Groups, Languages and Geometry, Contemp. Math. 250, Amer. Math. Soc., 1999, 113–115.
  doi:10.1090/conm/250/03848
- [PU16] D. Panteleev, A. Ushakov, *Conjugacy search problem and the Andrews–Curtis
  conjecture*, arXiv:1609.00325.
- [S+24] A. Shehper, A. Medina-Mardones, L. Fagan, B. Lewandowski, A. Gruen, Y. Qiu,
  P. Kucharski, Z. Wang, S. Gukov, *What makes math problems hard for reinforcement
  learning: a case study*, arXiv:2408.15332.
- [McC] W. McCune, *Prover9 and Mace4*, http://www.cs.unm.edu/~mccune/prover9/, 2005–2010.
