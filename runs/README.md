# runs/ — search & audit records. Which record supports which claim.

| Record | Supports |
|---|---|
| bottleneck_cpp.jsonl | **Theorem 6**: smoke (barrier 19), cap-25 gate, cap-26/27 exhaustions, cap-28 budget stop. Validated by `validate_bottleneck.py` (part of `repro.sh`). |
| bottleneck_cpp_ak_f3_path.json | the optimal-barrier-19 GS path behind the 66-move Theorem-3 certificate |
| bottleneck.jsonl, bottleneck_ak_f3_path.json | Python-engine twins of the above (regression evidence) |
| bridge_hunt.jsonl, bridge_3_4_path.json | discovery of the Theorem-3 (71-move) path |
| ak_hunt2.jsonl, ak_from_4_path.json | discovery of Theorem 4; MS(2) cap-24 exhaustions / cap-28-32 budget misses |
| ac19_audit_report.json | §8 AC-19 membership audit output (regenerate via `ac19_audit.py`) |
| sigma_pilot.jsonl, sigma_pilot_v1_frozen.json | §6 sigma-pilot engine-relative disconnections (frozen manifest = citable record) |
| gssub_path_*.json, hunt_*_path.json, hunt_manifest.jsonl, hunt_ak_results.jsonl | GS-engine paths/manifests behind Theorems 1–2 discovery and the AK-link hunts |
| twohump_path_u066/u102.json | §7 cross-validation inputs (their solutions, regenerated) |
| gs_sub_manifest.json | engine-relative enumeration manifest (see RESULTS.md) |

Note: some JSON records contain absolute `path_file` fields from the machine
that produced them; the referenced files ship in this directory under the
same basename (validators resolve by basename).
