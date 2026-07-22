# cached-sources — third-party inputs (NOT redistributed)

The analysis scripts (`reverse261.py`, `sigma_pilot.py`, `ac19_audit.py`, and
the search stack's engine import) depend on third-party files that are NOT
included in this repository for copyright/licensing reasons. Regenerate each
one as described, then verify its SHA-256 against the value below — the
scripts' results are only comparable if the hashes match.

| File | Regeneration | SHA-256 |
|---|---|---|
| `twohump_layout.txt` | `pdftotext -layout` of arXiv:2606.21611v1 (Fagan et al., "The Two-Hump Problem") | 73ee25f3b4fbc0ff93ab67a66e9ea5a2436dfb32e236e2fd0c4e96cb9ab6d229 |
| `two_hump_greedy.py` | export of the greedy-solver notebook in github.com/Math-AI-Caltech/ACSolverX (commit 6a12515); cells concatenated as a module | eed33fa983d907bc26973a4c43e5727252f15ced7de9911ebf8d73405e60eaf4 |
| `AC19.txt.gz` | AC-19 solved-set release from ACSolverX (gzip of the 140,535-line file) | e1ad76257a48a7c787ab71f1fa84c8afe098798e8cdff0808d5be0f32e5063ee |
| `AC19_extended.txt.gz` | AC-19 extended release (156,762 lines), same source | 5f100cb1d123e766b7800d173a8072de7c27a1a92ebb052eed09a59fb0816d5d |
| `shehper.txt` | `pdftotext -layout` of arXiv:2408.15332v2 | 9c52b1b760b370118442e789967cbc22b1e9d52f79d818acdc493735bf193716 |
| `shehper_v1.txt` | `pdftotext -layout` of arXiv:2408.15332v1 | 1a07c9cec511b3c80661ca3941878f0c6e095e62570b0793e66963c5220b9bc3 |
| `panteleev.txt` | `pdftotext -layout` of arXiv:1609.00325v1 | 437e98f1ba21506cd69b899d4108ef621b92679bdf61559e32af4aeaebe89215 |
| `mm0304305.txt` | `pdftotext -layout` of arXiv:math/0304305v1 | e19ec95c21925520fa58a1b06dfa767d31327b0dacbecd813ef260b220444a91 |

Core verification (Theorems 1–4 via `ac_verify.py` + `selftest_ac.py`) is
fully self-contained and needs NONE of these files.
