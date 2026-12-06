// exp018: phase-2 labeled dynamics for fixed quotient classes.
// Input: experiments/exp017_fixed_masks_n{N}.txt (one uint64 mask per line)
// Output: experiments/exp018_phase2_n{N}.json
// Gate: n=9 must match 46068 graphs / 19452 attr / {1:3876,2:4536,3:11040}.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <functional>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <thread>
#include <unordered_map>
#include <unordered_set>
#include <vector>

using namespace std;
using Clock = chrono::steady_clock;

static inline int eidx(int i, int j, int n) {
    return i * (2 * n - i - 1) / 2 + (j - i - 1);
}

static uint64_t con_mask(uint64_t mask, int n) {
    int adj[16] = {0};
    int e = 0;
    for (int i = 0; i < n; i++)
        for (int j = i + 1; j < n; j++, e++)
            if ((mask >> e) & 1ULL) {
                adj[i] |= 1 << j;
                adj[j] |= 1 << i;
            }
    uint64_t m = 0;
    e = 0;
    for (int i = 0; i < n; i++)
        for (int j = i + 1; j < n; j++, e++)
            if (adj[i] & adj[j]) m |= 1ULL << e;
    return m;
}

// Relabel mask by perm p: vertex i -> p[i]
static uint64_t relabel(uint64_t mask, const int* p, int n) {
    uint64_t m = 0;
    int e = 0;
    for (int i = 0; i < n; i++)
        for (int j = i + 1; j < n; j++, e++) {
            if (!((mask >> e) & 1ULL)) continue;
            int a = p[i], b = p[j];
            if (a > b) swap(a, b);
            m |= 1ULL << eidx(a, b, n);
        }
    return m;
}

static void parallel_for(int N, const function<void(int)>& fn) {
    int nthreads = min<int>(8, max(1, N));
    if (N < 64 || nthreads == 1) {
        for (int i = 0; i < N; i++) fn(i);
        return;
    }
    vector<thread> ts;
    ts.reserve(nthreads);
    for (int t = 0; t < nthreads; t++)
        ts.emplace_back([&, t]() {
            for (int i = t; i < N; i += nthreads) fn(i);
        });
    for (auto& th : ts) th.join();
}

static uint64_t fact(int n) {
    uint64_t r = 1;
    for (int i = 2; i <= n; i++) r *= (uint64_t)i;
    return r;
}

struct Phase2Result {
    int fixed_classes = 0;
    uint64_t total_labeled = 0;
    map<int, int> cycle_length_counts;
    int max_period = 0;
    int gt3 = 0;
    uint64_t transients = 0;
    vector<vector<uint64_t>> gt3_cycles;
};

static vector<uint64_t> load_masks(const string& path) {
    ifstream in(path);
    if (!in) {
        cerr << "cannot open " << path << "\n";
        exit(3);
    }
    vector<uint64_t> out;
    string line;
    while (getline(in, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (line.empty()) continue;
        out.push_back(stoull(line));
    }
    return out;
}

// Generate all distinct labelings of each fixed mask; return sorted unique union.
static vector<uint64_t> all_labelings_union(int n, const vector<uint64_t>& fixed) {
    const uint64_t F = fact(n);
    vector<unordered_set<uint64_t>> locals(fixed.size());
    parallel_for((int)fixed.size(), [&](int ci) {
        int p[16];
        for (int i = 0; i < n; i++) p[i] = i;
        auto& S = locals[ci];
        S.reserve((size_t)(F / 8 + 16));
        do {
            S.insert(relabel(fixed[ci], p, n));
        } while (next_permutation(p, p + n));
    });
    unordered_set<uint64_t> U;
    for (auto& S : locals)
        U.insert(S.begin(), S.end());
    vector<uint64_t> out(U.begin(), U.end());
    sort(out.begin(), out.end());
    return out;
}

static Phase2Result phase2(int n, const vector<uint64_t>& fixed) {
    Phase2Result r;
    r.fixed_classes = (int)fixed.size();
    auto t0 = Clock::now();
    vector<uint64_t> universe = all_labelings_union(n, fixed);
    r.total_labeled = universe.size();
    double gsec = chrono::duration<double>(Clock::now() - t0).count();
    cout << "  labelings generated: " << r.total_labeled
         << " in " << gsec << "s\n" << flush;

    const int N = (int)universe.size();
    unordered_map<uint64_t, int> idx;
    idx.reserve((size_t)N * 2);
    for (int i = 0; i < N; i++) idx[universe[i]] = i;

    vector<int> nxt(N, -1);
    parallel_for(N, [&](int i) {
        uint64_t y = con_mask(universe[i], n);
        auto it = idx.find(y);
        if (it == idx.end()) {
            cerr << "FATAL: closure broken n=" << n << " i=" << i
                 << " y=" << y << "\n";
            exit(2);
        }
        nxt[i] = it->second;
    });

    vector<int> indeg(N, 0);
    for (int x = 0; x < N; x++) indeg[nxt[x]]++;
    vector<int> q;
    q.reserve(N);
    for (int i = 0; i < N; i++) if (indeg[i] == 0) q.push_back(i);
    vector<char> on_cycle(N, 1);
    for (size_t qi = 0; qi < q.size(); qi++) {
        int x = q[qi];
        on_cycle[x] = 0;
        int y = nxt[x];
        if (--indeg[y] == 0) q.push_back(y);
    }
    r.transients = 0;
    for (int i = 0; i < N; i++) if (!on_cycle[i]) r.transients++;

    vector<char> seen(N, 0);
    for (int s = 0; s < N; s++) {
        if (!on_cycle[s] || seen[s]) continue;
        vector<uint64_t> cyc;
        int x = s;
        while (!seen[x]) {
            seen[x] = 1;
            cyc.push_back(universe[x]);
            x = nxt[x];
        }
        int L = (int)cyc.size();
        r.cycle_length_counts[L]++;
        if (L > r.max_period) r.max_period = L;
        if (L > 3) {
            r.gt3++;
            r.gt3_cycles.push_back(move(cyc));
        }
    }
    return r;
}

static void write_json(const string& path, int n, const Phase2Result& r, double wall) {
    int tot = 0;
    for (auto& kv : r.cycle_length_counts) tot += kv.second;
    ofstream o(path);
    o << "{\n  \"n\": " << n
      << ",\n  \"fixed_classes\": " << r.fixed_classes
      << ",\n  \"total_labeled_graphs_in_fixed_classes\": " << r.total_labeled
      << ",\n  \"num_labeled_attractors\": " << tot
      << ",\n  \"labeled_cycle_length_counts\": {";
    bool first = true;
    for (auto& kv : r.cycle_length_counts) {
        if (!first) o << ", ";
        first = false;
        o << "\"" << kv.first << "\": " << kv.second;
    }
    o << "},\n  \"max_labeled_period\": " << r.max_period
      << ",\n  \"transient_graphs_within_classes\": " << r.transients
      << ",\n  \"labeled_cycles_gt3_count\": " << r.gt3
      << ",\n  \"wall_seconds\": " << wall
      << "\n}\n";
}

int main(int argc, char** argv) {
    if (argc < 3) {
        cerr << "usage: exp018_phase2 <n> <masks_file>\n";
        return 1;
    }
    int n = atoi(argv[1]);
    string path = argv[2];
    auto t0 = Clock::now();
    vector<uint64_t> fixed = load_masks(path);
    cout << "n=" << n << " fixed classes=" << fixed.size() << "\n" << flush;
    Phase2Result r = phase2(n, fixed);
    double wall = chrono::duration<double>(Clock::now() - t0).count();

    int tot = 0;
    cout << "graphs=" << r.total_labeled << " attr={";
    for (auto& kv : r.cycle_length_counts) {
        cout << kv.first << ":" << kv.second << " ";
        tot += kv.second;
    }
    cout << "} total_attr=" << tot
         << " maxp=" << r.max_period
         << " gt3=" << r.gt3
         << " trans=" << r.transients
         << " (" << wall << "s)\n";

    ostringstream op;
    op << "experiments/exp018_phase2_n" << n << ".json";
    write_json(op.str(), n, r, wall);
    cout << "saved " << op.str() << "\n";

    if (n == 9) {
        bool ok = (r.total_labeled == 46068 && tot == 19452 &&
                   r.cycle_length_counts[1] == 3876 &&
                   r.cycle_length_counts[2] == 4536 &&
                   r.cycle_length_counts[3] == 11040 &&
                   r.max_period == 3 && r.gt3 == 0);
        cout << "n=9 gate vs exp015: " << (ok ? "PASS" : "FAIL") << "\n";
        if (!ok) return 1;
    }
    return 0;
}
