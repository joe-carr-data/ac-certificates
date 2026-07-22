#!/bin/sh
# One-command reproduction of the article's claims (manuscript §8).
# Default interpreter: plain python3 (stdlib-only). Override: PY=... ./repro.sh
set -e
cd "$(dirname "$0")"
PY="${PY:-python3}"
SKIPPED=0
echo "== Theorem 1 =="; $PY ac_verify.py certs/cert_sym_equiv_orphan1.json
echo "== Theorem 2 =="; $PY ac_verify.py certs/cert_idx0_equiv_mirror.json
echo "== Theorem 3: MS(3,yx2y) ~ AK(3) =="
$PY ac_verify.py certs/bottleneck_ak_f3_cert.json
$PY ac_verify.py certs/cert_ms3_yx2y_equiv_ak3.json
echo "== Theorem 4: MS(3,y-1x2y-1) ~ AK(3) =="
$PY ac_verify.py certs/cert_ms3_yinvx2yinv_equiv_ak3.json
echo "== Verifier self-test =="; $PY selftest_ac.py
echo "== Two-Hump cross-validations =="
$PY ac_verify.py certs/cert_twohump_u066.json
$PY ac_verify.py certs/cert_twohump_u102.json
$PY ac_verify.py certs/cert_u066.json
$PY ac_verify.py certs/cert_u102.json
echo "== Theorem-6 record validation =="
$PY validate_bottleneck.py
echo "== Finite-quotient sieve (illustrates BLM) =="
$PY quotient_sieve.py > /dev/null && echo "SIEVE OK (9 groups, no obstruction)"
echo "== Table-2 analysis (261 classes, hard validation gates) =="
if [ -f cached-sources/twohump_layout.txt ]; then $PY reverse261.py; else
  echo "SKIPPED: regenerate cached-sources/twohump_layout.txt first (see cached-sources/README.md)"; SKIPPED=1; fi
echo "== AC-19 membership audit =="
if [ -f cached-sources/AC19.txt.gz ]; then $PY ac19_audit.py; else
  echo "SKIPPED: fetch AC-19 data first (see cached-sources/README.md)"; SKIPPED=1; fi
echo "== OPTIONAL: Theorem-6 C++ regression gates (recompute, ~40s each) =="
echo "   clang++ -O3 -std=c++17 -o bn bn.cpp"
echo "   ./bn 500000 26 smoke   # expect: COLLISION ak <-> f3 at barrier 19"
echo "   ./bn 6000000 25        # expect: EXHAUSTED; ak 1,532,732 p16 135,892 p25 168,304"
echo "   (gates append a record line to runs/bottleneck_cpp.jsonl; discard with git checkout)"
if [ "$SKIPPED" = "1" ]; then
  echo "REPRODUCTION PARTIAL: all self-contained steps passed; third-party-dependent steps skipped"
else
  echo "ALL REPRODUCTION STEPS COMPLETE"
fi
