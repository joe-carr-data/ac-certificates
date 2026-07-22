#!/usr/bin/env python3
"""Reverse-engineer Two-Hump's 261-class quotient from their PUBLIC Table 2.
Parses the cached paper layout text; tests symmetry-quotient hypotheses for
EXACT reproduction of their 550-row -> 261-class partition."""
import re, sys, json
from collections import defaultdict

import os
_HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(_HERE, "cached-sources", "twohump_layout.txt")

def parse_w(s):
    s = s.replace("−", "-").replace(" ", "")
    out = []
    for m in re.finditer(r"([xy])(-?\d+)?", s):
        g = 1 if m.group(1) == "x" else 2
        e = int(m.group(2)) if m.group(2) else 1
        out += [g if e > 0 else -g] * abs(e)
    return out

def freered(w):
    o = []
    for a in w:
        if o and o[-1] == -a: o.pop()
        else: o.append(a)
    return o

CELL = re.compile(r"^(trivial|\d{3,4})$")
rows = []
for line in open(SRC):
    t = line.split()
    if len(t) >= 8 and all(CELL.match(c) for c in t[-7:]) and not CELL.match(t[0]):
        w = parse_w("".join(t[:-7]))
        if w: rows.append((w, t[-7:]))
print(f"parsed rows: {len(rows)} (expect 170)", file=sys.stderr)
assert len(rows) == 170, f"Table-2 parse broke: {len(rows)} rows"

# build labeled presentations
def MS(n, w): return (freered([-1]+[2]*n+[1]+[-2]*(n+1)), freered([-1]+w))
labeled = []
for w, cells in rows:
    for i, c in enumerate(cells):
        if c != "trivial":
            lab = (int(c[:2]), int(c[2:]))
            labeled.append((lab, MS(i+1, w)))
print(f"labeled cells: {len(labeled)} (expect 550)", file=sys.stderr)
assert len(labeled) == 550, f"Table-2 parse broke: {len(labeled)} cells"

# canonicalization machinery
def minrot(w):
    if not w: return ()
    ww, n, best = w+w, len(w), None
    for i in range(n):
        c = tuple(ww[i:i+n])
        if best is None or c < best: best = c
    return best
def base_canon(r1, r2):
    best = None
    for a in (list(r1), [-x for x in reversed(r1)]):
        ma = minrot(a)
        for b in (list(r2), [-x for x in reversed(r2)]):
            mb = minrot(b)
            for p in ((ma, mb), (mb, ma)):
                if best is None or p < best: best = p
    return best
def gmap(w, f): return [f[a] if a>0 else -f[-a] for a in w]
SIGN = [{1:1,2:2},{1:-1,2:2},{1:1,2:-2},{1:-1,2:-2}]
SWAP = {1:2,2:1}
def canon(r1, r2, use_sign, use_swap):
    best = None
    gens = [(r1,r2)]
    if use_swap: gens.append((gmap(r1,SWAP), gmap(r2,SWAP)))
    for a,b in gens:
        for f in (SIGN if use_sign else SIGN[:1]):
            k = base_canon(gmap(a,f), gmap(b,f))
            if best is None or k < best: best = k
    return best

HYP = {"H1 rot+inv+swap": (False,False),
       "H2 +gen-inversions": (True,False),
       "H3 +gen-swap(full signed)": (True,True)}
for name,(us,uw) in HYP.items():
    key2labs, lab2keys = defaultdict(set), defaultdict(set)
    for lab, (r1,r2) in labeled:
        k = canon(r1,r2,us,uw)
        key2labs[k].add(lab); lab2keys[lab].add(k)
    n_classes = len(key2labs)
    split = sum(1 for l,ks in lab2keys.items() if len(ks)>1)   # their class -> multiple keys
    merged = sum(1 for k,ls in key2labs.items() if len(ls)>1)  # our key spans their classes
    print(f"{name}: classes={n_classes} | their-classes-split-by-us={split} | our-keys-merging-their-classes={merged}")

# targeted diagnostics
print("\n--- diagnostics ---")
# label length vs presentation length: search-based merging fingerprint
n_shorter = sum(1 for lab,(r1,r2) in labeled if lab[0] < len(r1)+len(r2))
print(f"presentations whose label-length < own length (path-to-shorter evidence): {n_shorter}/550")
# class 14_1 and 14_2 membership detail
for want in [(14,1),(14,2)]:
    mem = [(r1,r2) for lab,(r1,r2) in labeled if lab==want]
    keysH1 = {canon(r1,r2,False,False) for r1,r2 in mem}
    keysH2 = {canon(r1,r2,True,False) for r1,r2 in mem}
    lens = sorted({len(r1)+len(r2) for r1,r2 in mem})
    print(f"class {want}: members={len(mem)}, lengths={lens}, distinct H1-keys={len(keysH1)}, H2-keys={len(keysH2)}")
# where do P1 and P2 sit?
P1 = MS(2, parse_w("x−2 y −1 x2 y".replace("−","-")))
P2 = MS(2, parse_w("yx2 y −1 x−2".replace("−","-")))
for name, P in [("P1",P1),("P2",P2)]:
    hits = [lab for lab,(r1,r2) in labeled
            if canon(r1,r2,False,False)==canon(P[0],P[1],False,False)]
    print(f"{name} row label(s): {hits}")

# --- round-7 validation gates (all HARD assertions) -------------------------
print("\n--- validations (round 7) ---")

# V1: Table-3 occurrence counts must match Table-2 per-label member counts.
t3 = {}
for line in open(SRC):
    t = line.split()
    if len(t) >= 4 and re.match(r"^\d{3,4}$", t[-2]) and re.match(r"^\d+$", t[-1]):
        lab = (int(t[-2][:2]), int(t[-2][2:]))
        t3[lab] = int(t[-1])
from collections import Counter
t2_counts = Counter(lab for lab, _ in labeled)
assert len(t3) == 261, f"Table-3 parse: {len(t3)} classes (expect 261)"
assert sum(t3.values()) == 550, f"Table-3 occurrences sum {sum(t3.values())}"
mismatch = [l for l in t3 if t3[l] != t2_counts.get(l, 0)]
assert not mismatch, f"Table-2 vs Table-3 count mismatches: {mismatch}"
print(f"V1: all 261 Table-3 occurrence counts match Table-2 membership "
      f"(sum {sum(t3.values())}, 0 mismatches)")

# V2: all 550 presentations are already cyclically reduced.
def cycred(w):
    w = list(w)
    while len(w) >= 2 and w[0] == -w[-1]: w = w[1:-1]
    return w
changed = sum(1 for _, (r1, r2) in labeled
              if len(cycred(r1)) != len(r1) or len(cycred(r2)) != len(r2))
assert changed == 0, f"{changed}/550 change length under cyclic reduction"
print("V2: 0/550 presentations change length under cyclic reduction")

# V3: sigma-pairing structure and the sigma-merge component count.
SIGMA = {1: 1, 2: -2}
h1 = lambda r1, r2: canon(r1, r2, False, False)
key_of = [h1(r1, r2) for _, (r1, r2) in labeled]
idx_of = {k: i for i, k in enumerate(key_of)}
parent = list(range(550))
def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]; a = parent[a]
    return a
def union(a, b): parent[find(a)] = find(b)
by_lab = defaultdict(list)
for i, (lab, _) in enumerate(labeled): by_lab[lab].append(i)
for members in by_lab.values():
    for m in members[1:]: union(members[0], m)
n_pairs = n_cross = 0
seen_pairs = set()
for i, (lab, (r1, r2)) in enumerate(labeled):
    sk = h1(gmap(r1, SIGMA), gmap(r2, SIGMA))
    j = idx_of.get(sk)
    if j is None or j == i: continue
    p = frozenset((i, j))
    if p in seen_pairs: continue
    seen_pairs.add(p); n_pairs += 1
    if labeled[i][0] != labeled[j][0]: n_cross += 1
    union(i, j)
comps = len({find(i) for i in range(550)})
assert (n_pairs, n_cross) == (275, 214), f"pairs {n_pairs}, cross {n_cross}"
assert comps == 133, f"sigma-merge components: {comps} (expect 133)"
print(f"V3: 275 sigma-pairs (214 cross-label, 61 intra); their 261 classes "
      f"+ sigma-edges = {comps} components")
print("ALL VALIDATIONS PASS")
