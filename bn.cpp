// Bidirectional multi-source bottleneck (minimax) Dijkstra on the GS-substitution
// graph — C++ port of ak_bottleneck.py v2 (all review round 10 findings included).
//
// SEMANTICS ARE A FAITHFUL TRANSLATION of cached-sources/two_hump_greedy.py:
//   - letters: Y=0, y=1, X=2, x=3  (2 bits: bit1 = generator, bit0 = sign);
//     numeric order == their lex order "Y < y < X < x"; inverse = v^1;
//     is_inverse(a,b) == ((a^b)==1)
//   - reduce_relator_nj  == free reduction (stack) + full cyclic reduction
//   - find_minimal_rotation == Booth's algorithm (translated line-by-line)
//   - canonical_relator == min(Booth(r), Booth(r^-1)); canonical_pair sorts
//     (len, lex) shorter-first
//   - get_neighbors_nj == for c in {r2, r2^-1}, all cyclic alignments (i,j)
//     with cancelling junction, product = rot_i(r1) ++ rot_j(c); neighbors
//     (product, r2) and (r1, product); reduce; accept iff total < CAP (strict)
// Two safe deviations (graph-identical): the unchanged relator of a pair is
// already canonical, so it is not re-canonicalized (idempotent); rotations are
// index arithmetic, materialized only on junction hits.
//
// Search: bucket queue by barrier (labels settle in nondecreasing barrier
// order); collision candidates scored cb = max(dist_s, dist_o) over BOTH
// sides; termination only when current bucket >= best cb (minimax-optimal).
//
// Regression gates (MUST pass before trusting new territory):
//   smoke:  {AK(3), MS(3,yxxy)} collide at barrier exactly 19
//   cap 25: exhausts with settled ak=1,532,732(+1 = source counting), see gate
//           script; p16=135,892  p25=168,304  (matches Python + GS-Sub)
//
// Build: clang++ -O3 -std=c++17 -o bn bn.cpp
// Usage: ./bn <max_settled> <exclusive_cap> [smoke]
#include <cstdio>
#include <cstdint>
#include <cstring>
#include <cstdlib>
#include <string>
#include <vector>
#include <unordered_map>
#include <chrono>

static int CAP;

// ---------- words ----------
struct Word {
    uint8_t len = 0;
    uint8_t a[72];
};
static inline bool is_inv(uint8_t p, uint8_t q) { return (p ^ q) == 1; }

static Word from_str(const char* s) {
    Word w;
    for (const char* p = s; *p; ++p) {
        uint8_t v = *p == 'x' ? 3 : *p == 'X' ? 2 : *p == 'y' ? 1 : 0;
        w.a[w.len++] = v;
    }
    return w;
}
static std::string to_str(const Word& w) {
    static const char C[4] = {'Y', 'y', 'X', 'x'};
    std::string s;
    for (int i = 0; i < w.len; i++) s += C[w.a[i]];
    return s;
}
static Word inverse(const Word& w) {
    Word r; r.len = w.len;
    for (int i = 0; i < w.len; i++) r.a[i] = w.a[w.len - 1 - i] ^ 1;
    return r;
}
// free reduction (stack) + full cyclic reduction  == reduce_relator_nj
static Word reduce(const Word& w) {
    Word r; r.len = 0;
    for (int i = 0; i < w.len; i++) {
        if (r.len && is_inv(r.a[r.len - 1], w.a[i])) r.len--;
        else r.a[r.len++] = w.a[i];
    }
    int lo = 0, hi = r.len;
    while (hi - lo >= 2 && is_inv(r.a[lo], r.a[hi - 1])) { lo++; hi--; }
    Word out; out.len = 0;
    for (int i = lo; i < hi; i++) out.a[out.len++] = r.a[i];
    return out;
}
// Booth's algorithm — line-by-line translation of find_minimal_rotation
static Word booth(const Word& w) {
    int n = w.len;
    if (n == 0) return w;
    static thread_local std::vector<uint8_t> rel;
    static thread_local std::vector<int> f;
    rel.assign(2 * n, 0);
    for (int i = 0; i < n; i++) rel[i] = rel[i + n] = w.a[i];
    f.assign(2 * n, -1);
    int k = 0;
    for (int j = 1; j < 2 * n; j++) {
        int i = f[j - k - 1];
        while (i != -1 && rel[j] != rel[k + i + 1]) {
            if (rel[j] < rel[k + i + 1]) k = j - i - 1;
            i = f[i];
        }
        if (i == -1 && rel[j] != rel[k]) {
            if (rel[j] < rel[k]) k = j;
            f[j - k] = -1;
        } else f[j - k] = i + 1;
    }
    Word out; out.len = n;
    for (int i = 0; i < n; i++) out.a[i] = rel[k + i];
    return out;
}
static inline bool lex_ge(const Word& a, const Word& b) {   // a >= b, equal len
    for (int i = 0; i < a.len; i++) {
        if (a.a[i] != b.a[i]) return a.a[i] > b.a[i];
    }
    return true;
}
static Word canon_rel(const Word& r) {
    Word m1 = booth(r), m2 = booth(inverse(r));
    return lex_ge(m1, m2) ? m2 : m1;
}

// ---------- packed state key ----------
struct Key {
    uint64_t w1, w2;
    uint8_t l1, l2;
    bool operator==(const Key& o) const {
        return w1 == o.w1 && w2 == o.w2 && l1 == o.l1 && l2 == o.l2;
    }
};
static inline uint64_t pack(const Word& w) {
    uint64_t v = 0;
    for (int i = 0; i < w.len; i++) v |= (uint64_t)w.a[i] << (2 * i);
    return v;
}
static Word unpack(uint64_t v, uint8_t len) {
    Word w; w.len = len;
    for (int i = 0; i < len; i++) w.a[i] = (v >> (2 * i)) & 3;
    return w;
}
struct KeyHash {
    size_t operator()(const Key& k) const {
        uint64_t h = k.w1 * 0x9E3779B97F4A7C15ULL;
        h ^= (k.w2 + 0xBF58476D1CE4E5B9ULL) * 0x94D049BB133111EBULL;
        h ^= (uint64_t)k.l1 << 32 | k.l2;
        h ^= h >> 29; h *= 0xBF58476D1CE4E5B9ULL; h ^= h >> 32;
        return (size_t)h;
    }
};
// canonical pair -> Key   (shorter relator first; both already canonical)
static Key make_key(const Word& c1, const Word& c2) {
    const Word *p = &c1, *q = &c2;
    if (c1.len > c2.len || (c1.len == c2.len && lex_ge(c1, c2)))
        { p = &c2; q = &c1; }
    Key k; k.w1 = pack(*p); k.l1 = p->len; k.w2 = pack(*q); k.l2 = q->len;
    return k;
}
static Key canon_state(const Word& r1, const Word& r2) {
    return make_key(canon_rel(reduce(r1)), canon_rel(reduce(r2)));
}

// ---------- neighbor generation (== get_neighbors_nj + solver acceptance) ----
template <class F>
static void neighbors(const Key& key, F&& emit) {
    Word r1 = unpack(key.w1, key.l1), r2 = unpack(key.w2, key.l2);
    Word cands[2] = {r2, inverse(r2)};
    const Word* bases[2] = {&r1, &r1};
    for (int ci = 0; ci < 2; ci++) {
        const Word& c = cands[ci];
        int n1 = r1.len, nc = c.len;
        if (!n1 || !nc) continue;
        for (int i = 0; i < n1; i++) {
            uint8_t last1 = r1.a[(2 * n1 - 1 - i) % n1];     // rot_i(r1) last
            for (int j = 0; j < nc; j++) {
                uint8_t first2 = c.a[(nc - j) % nc];          // rot_j(c) first
                if (!is_inv(last1, first2)) continue;
                Word prod; prod.len = 0;                      // rot_i(r1)++rot_j(c)
                for (int t = 0; t < n1; t++) prod.a[prod.len++] = r1.a[(t + n1 - i) % n1];
                for (int t = 0; t < nc; t++) prod.a[prod.len++] = c.a[(t + nc - j) % nc];
                Word pr = reduce(prod);
                if (!pr.len) continue;                        // defensive
                Word pc = canon_rel(pr);
                // neighbor A: (product, r2)   [r2 already canonical]
                if (pr.len + r2.len < CAP) {
                    Word r2c = unpack(key.w2, key.l2);        // canonical already
                    emit(make_key(pc, r2c), pr.len + r2.len);
                }
                // neighbor B: (r1, product)   [r1 already canonical]
                if (r1.len + pr.len < CAP) {
                    Word r1c = unpack(key.w1, key.l1);
                    emit(make_key(r1c, pc), r1.len + pr.len);
                }
            }
        }
    }
    (void)bases;
}

// ---------- MS family + sources ----------
static Word MS_r1(int n) {
    Word w; w.len = 0;
    w.a[w.len++] = 2;                                  // X
    for (int i = 0; i < n; i++) w.a[w.len++] = 1;      // y^n
    w.a[w.len++] = 3;                                  // x
    for (int i = 0; i < n + 1; i++) w.a[w.len++] = 0;  // Y^{n+1}
    return reduce(w);
}
static Word MS_r2(const char* wstr) {
    Word w; w.len = 0;
    w.a[w.len++] = 2;                                  // X
    Word t = from_str(wstr);
    for (int i = 0; i < t.len; i++) w.a[w.len++] = t.a[i];
    return reduce(w);
}

// ---------- search ----------
struct SideData {
    std::unordered_map<Key, uint8_t, KeyHash> dist;
    std::unordered_map<Key, Key, KeyHash> parent;
    long settled = 0;
    std::string name;
};

int main(int argc, char** argv) {
    long max_settled = argc > 1 ? atol(argv[1]) : 6000000;
    CAP = argc > 2 ? atoi(argv[2]) : 25;
    bool smoke = argc > 3 && !strcmp(argv[3], "smoke");

    std::vector<SideData> sides;
    std::vector<std::pair<Word, Word>> srcs;
    {
        SideData ak; ak.name = "ak";
        sides.push_back(std::move(ak));
        srcs.push_back({from_str("xyxYXY"), from_str("xxxYYYY")});
        if (smoke) {
            SideData f3; f3.name = "f3";
            sides.push_back(std::move(f3));
            srcs.push_back({MS_r1(3), MS_r2("yxxy")});
        } else {
            SideData a; a.name = "p16"; sides.push_back(std::move(a));
            srcs.push_back({MS_r1(2), MS_r2("XXYxxy")});
            SideData b; b.name = "p25"; sides.push_back(std::move(b));
            srcs.push_back({MS_r1(2), MS_r2("XXYxxY")});
        }
    }
    int S = (int)sides.size();
    fprintf(stderr, "bn: exclusive cap %d (max energy %d), sides", CAP, CAP - 1);
    for (auto& s : sides) fprintf(stderr, " %s", s.name.c_str());
    fprintf(stderr, ", budget %ld\n", max_settled);

    // bucket queue: buckets[b] = (key, side)
    std::vector<std::vector<std::pair<Key, int>>> buckets(CAP + 1);
    for (int s = 0; s < S; s++) {
        Key k = canon_state(srcs[s].first, srcs[s].second);
        int e = k.l1 + k.l2;
        for (int o = 0; o < s; o++)
            if (sides[o].dist.count(k)) { fprintf(stderr, "duplicate sources\n"); return 2; }
        sides[s].dist[k] = (uint8_t)e;
        sides[s].parent[k] = k;              // self-parent marks source
        buckets[e].push_back({k, s});
    }

    auto t0 = std::chrono::steady_clock::now();
    long total = 0;
    int barrier_seen = 0;
    bool have_best = false;
    int best_cb = 0, best_s = 0, best_o = 0;
    Key best_key{};
    bool budget_hit = false;

    for (int b = 0; b <= CAP && !budget_hit; b++) {
        if (have_best && best_cb <= b) break;                 // minimax-optimal
        for (size_t qi = 0; qi < buckets[b].size(); qi++) {   // grows during loop
            if (have_best && best_cb <= b) break;
            auto [k, s] = buckets[b][qi];
            auto it = sides[s].dist.find(k);
            if (it == sides[s].dist.end() || it->second != b) continue;  // stale
            if (++total > max_settled) { budget_hit = true; break; }
            sides[s].settled++;
            if (b > barrier_seen) {
                barrier_seen = b;
                double dt = std::chrono::duration<double>(
                    std::chrono::steady_clock::now() - t0).count();
                fprintf(stderr, "[%.1fs] barrier %d | settled", dt, b);
                for (auto& sd : sides) fprintf(stderr, " %s:%ld", sd.name.c_str(), sd.settled);
                fprintf(stderr, "\n");
            }
            neighbors(k, [&](const Key& nk, int ne) {
                int nb = b > ne ? b : ne;
                auto& ds = sides[s].dist;
                auto dit = ds.find(nk);
                if (dit == ds.end() || nb < dit->second) {
                    ds[nk] = (uint8_t)nb;
                    sides[s].parent[nk] = k;
                    buckets[nb].push_back({nk, s});
                }
                for (int o = 0; o < S; o++) {
                    if (o == s) continue;
                    auto oit = sides[o].dist.find(nk);
                    if (oit != sides[o].dist.end()) {
                        int cb = std::max<int>(sides[s].dist[nk], oit->second);
                        if (!have_best || cb < best_cb) {
                            have_best = true; best_cb = cb;
                            best_s = s; best_o = o; best_key = nk;
                        }
                    }
                }
            });
        }
        buckets[b].clear(); buckets[b].shrink_to_fit();
    }

    double secs = std::chrono::duration<double>(
        std::chrono::steady_clock::now() - t0).count();
    bool exhausted = !budget_hit && !have_best;
    // exhausted means: every bucket drained (loop ended naturally, no best)
    FILE* out = fopen("runs/bottleneck_cpp.jsonl", "a");
    fprintf(out, "{\"engine\":\"bn.cpp\",\"cap_exclusive\":%d,\"max_settled\":%ld,"
                 "\"settled\":{", CAP, max_settled);
    for (int s = 0; s < S; s++)
        fprintf(out, "%s\"%s\":%ld", s ? "," : "", sides[s].name.c_str(), sides[s].settled);
    fprintf(out, "},\"total_settled\":%ld,\"barrier_reached\":%d,"
                 "\"exhausted\":%s,\"collision\":%s,\"seconds\":%.1f",
            total, barrier_seen, exhausted ? "true" : "false",
            have_best ? "true" : "false", secs);
    if (have_best) {
        // reconstruct both halves
        auto chain = [&](int s, Key k) {
            std::vector<Key> p{k};
            while (!(sides[s].parent[k] == k)) { k = sides[s].parent[k]; p.push_back(k); }
            std::vector<Key> r(p.rbegin(), p.rend());
            return r;                                   // source ... meet
        };
        auto pa = chain(best_s, best_key), pb = chain(best_o, best_key);
        std::vector<Key> full = pa;
        for (int i = (int)pb.size() - 2; i >= 0; i--) full.push_back(pb[i]);
        int peak = 0;
        for (auto& k : full) peak = std::max(peak, k.l1 + k.l2);
        char fn[256];
        snprintf(fn, sizeof fn, "runs/bottleneck_cpp_%s_%s_path.json",
                 sides[best_s].name.c_str(), sides[best_o].name.c_str());
        FILE* pf = fopen(fn, "w");
        fprintf(pf, "[");
        for (size_t i = 0; i < full.size(); i++) {
            fprintf(pf, "%s[\"%s\",\"%s\"]", i ? "," : "",
                    to_str(unpack(full[i].w1, full[i].l1)).c_str(),
                    to_str(unpack(full[i].w2, full[i].l2)).c_str());
        }
        fprintf(pf, "]\n"); fclose(pf);
        fprintf(out, ",\"sides\":[\"%s\",\"%s\"],\"meet_barrier\":%d,"
                     "\"path_peak_check\":%d,\"path_states\":%zu,\"path_file\":\"%s\"",
                sides[best_s].name.c_str(), sides[best_o].name.c_str(),
                best_cb, peak, full.size(), fn);
        fprintf(stderr, "\nCOLLISION %s <-> %s at barrier %d (path peak %d, %zu states)"
                        "\n  PATH -> %s\n  NEXT: expand_bridge + ac_verify\n",
                sides[best_s].name.c_str(), sides[best_o].name.c_str(),
                best_cb, peak, full.size(), fn);
        if (peak > best_cb) { fprintf(stderr, "PEAK ASSERTION FAILED\n"); return 3; }
    } else {
        fprintf(stderr, "\nNO COLLISION [%s]  barrier reached %d, settled %ld (%.1fs)\n",
                exhausted ? "EXHAUSTED (cap-complete)" : "budget",
                barrier_seen, total, secs);
    }
    fprintf(out, "}\n"); fclose(out);
    return 0;
}
