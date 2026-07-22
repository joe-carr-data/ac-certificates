# Andrews–Curtis certificate campaign — artifact release

Machine-checkable results at the length-14 frontier of the Andrews–Curtis
conjecture.

**Start here:** (1) `note/MANUSCRIPT.md` — the paper (v3.1, the only
authoritative claims); (2) run the verification below; (3) `RESULTS.md` — the
claims ledger with the full correction history; (4) `runs/README.md` — the
map from each search record to the claim it supports.

## Verify the four theorems (self-contained, < 1 minute, stdlib only)

```
python3 ac_verify.py certs/cert_sym_equiv_orphan1.json        # Thm 1: 36 [58]
python3 ac_verify.py certs/cert_idx0_equiv_mirror.json        # Thm 2: 85 [155]
python3 ac_verify.py certs/bottleneck_ak_f3_cert.json         # Thm 3: 66 [101]
python3 ac_verify.py certs/cert_ms3_yx2y_equiv_ak3.json       # Thm 3': 71 [106]
python3 ac_verify.py certs/cert_ms3_yinvx2yinv_equiv_ak3.json # Thm 4: 13 [22]
python3 selftest_ac.py                                        # verifier self-test
```

`./repro.sh` additionally runs the Table-2 analysis and AC-19 audit; those
steps require third-party inputs you must regenerate first — see
`cached-sources/README.md` (provenance + SHA-256 for every external file).

`certs/cert_reduce_32_seed1.json.gz` is a historical 3,722,848-move
length-reduction ledger (u032 -> a length-13 representative of AK(3) up to
generator swap; see RESULTS.md). It is NOT covered by `ac_verify.py`'s
trivialization/equivalence modes; replaying it requires a custom endpoint
check.

## Layout

- `ac_verify.py`, `selftest_ac.py` — trusted verifier + self-tests
- `certs/` — all certificates (5 equivalence, 2 trivialization, 1 reduction,
  2 cross-validations)
- `note/MANUSCRIPT.md` — the paper
- `RESULTS.md` — source of truth, including every retracted claim + correction
- `bn.cpp`, `ak_bottleneck.py` — bottleneck (minimax) search engines with
  regression gates (see MANIFEST.json)
- search stack: `ac_search/sweep/mitm/anneal.py`, `bridge_hunt.py`,
  `ak_hunt*.py`, `hunt_*.py`, `expand_*.py`, `sigma_pilot.py`
- `reverse261.py`, `ac19_audit.py` — Two-Hump table analysis + membership audit
- `prover9/` — ATP encodings (inputs only; build LADR/Prover9 separately)
- `targets/` — benchmark presentations (derived from the AC-Solver release of
  Shehper et al., arXiv:2408.15332)
- `invalidated/` — quarantined invalid artifacts, kept as part of the record
- `MANIFEST.json` — SHA-256 hashes, commands, expected outputs

## License

MIT (see LICENSE). Third-party inputs are not redistributed; see
`cached-sources/README.md`.
