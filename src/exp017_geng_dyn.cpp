// exp017: load geng graph6 reps, run quotient con-dynamics via bliss.
// Input: experiments/g6/n{N}.g6  Output: experiments/exp017_cpp_results.json
// Gate: A000088 counts; n=9 attractor stats vs exp015.
#include "graph.hh"
#include "stats.hh"

#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <fstream>
#include <functional>
#include <iostream>
#include <iterator>
#include <map>
#include <sstream>
#include <string>
#include <thread>
#include <thread>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>
#ifdef _WIN32
#include <direct.h>
#define MKDIR(p) _mkdir(p)
#else
#include <sys/stat.h>
#define MKDIR(p) mkdir(p, 0755)
#endif

using namespace std;
using Clock = chrono::steady_clock;

static const int OEIS_A000088[] = {
    0, 1, 2, 4, 11, 34, 156, 1044, 12346, 274668, 12005168
};
static const int MAX_N = 10;

static inline int eidx(int i, int j, int n) {
    return i * (2 * n - i - 1) / 2 + (j - i - 1);
}

static uint64_t canon(uint64_t mask, int n) {
    bliss::Graph g(n);
    int e = 0;
    for (int i = 0; i < n; i++)
        for (int j = i + 1; j < n; j++, e++)
            if ((mask >> e) & 1ULL) g.add_edge((unsigned)i, (unsigned)j);
    bliss::Stats stats;
    const unsigned int* cl = g.canonical_form(stats);
    uint64_t m = 0;
    e = 0;
    for (int i = 0; i < n; i++)
        for (int j = i + 1; j < n; j++, e++) {
            if (!((mask >> e) & 1ULL)) continue;
            int a = (int)cl[i], b = (int)cl[j];
            if (a > b) swap(a, b);
            m |= 1ULL << eidx(a, b, n);
        }
    return m;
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

// graph6: first char 63+n; bits are upper triangle COLUMN-major
// (for j=1..n-1, for i=0..j-1), 6 bits/char MSB-first. Remap to eidx (row-major).
static uint64_t g6_to_mask(const string& s, int n) {
    if (s.empty() || (int)(unsigned char)s[0] - 63 != n) {
        cerr << "bad graph6 header: " << s << "\n";
        exit(3);
    }
    const int need = n * (n - 1) / 2;
    // decode bits in graph6 column-major order into edge list
    vector<pair<int, int>> col_edges;
    col_edges.reserve(need);
    int bit_i = 0;
    for (size_t ci = 1; ci < s.size() && bit_i < need; ci++) {
        int v = (int)(unsigned char)s[ci] - 63;
        for (int k = 5; k >= 0 && bit_i < need; k--, bit_i++) {
            if (!((v >> k) & 1)) continue;
            // bit index -> (i,j) column-major: j grows so sum_{k<j} k <= t
            int t = bit_i, j = 1;
            while (t >= j) {
                t -= j;
                j++;
            }
            col_edges.push_back({t, j});
        }
    }
    uint64_t m = 0;
    for (auto& e : col_edges) {
        int a = e.first, b = e.second;
        if (a > b) swap(a, b);
        m |= 1ULL << eidx(a, b, n);
    }
    return m;
}

static vector<uint64_t> load_g6(const string& path, int n) {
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
        out.push_back(g6_to_mask(line, n));
    }
    return out;
}

// cache: bliss-canonical masks as raw uint64 LE
static string masks_cache_path(int n) {
    ostringstream os;
    os << "experiments/cache/n" << n << "_masks.bin";
    return os.str();
}

static bool load_masks_cache(int n, vector<uint64_t>& out) {
    ifstream in(masks_cache_path(n), ios::binary);
    if (!in) return false;
    in.seekg(0, ios::end);
    auto sz = in.tellg();
    if (sz <= 0 || sz % 8 != 0) return false;
    in.seekg(0);
    out.resize((size_t)sz / 8);
    in.read(reinterpret_cast<char*>(out.data()), sz);
    return (bool)in;
}

static void save_masks_cache(int n, const vector<uint64_t>& reps) {
    MKDIR("experiments/cache");
    ofstream o(masks_cache_path(n), ios::binary | ios::trunc);
    o.write(reinterpret_cast<const char*>(reps.data()),
            (streamsize)(reps.size() * sizeof(uint64_t)));
}

static void parallel_for(int N, const function<void(int)>& fn) {
    int nthreads = min<int>(8, max(1, N));
    if (N < 64 || nthreads == 1) {
        for (int i = 0; i < N; i++) fn(i);
        return;
    }
    vector<thread> ts;
    ts.reserve(nthreads);
    for (int t = 0; t < nthreads; t++) {
        ts.emplace_back([&, t]() {
            for (int i = t; i < N; i += nthreads) fn(i);
        });
    }
    for (auto& th : ts) th.join();
}

static vector<uint64_t> get_reps(int n) {
    vector<uint64_t> reps;
    if (load_masks_cache(n, reps) && (int)reps.size() == OEIS_A000088[n]) {
        cout << " masks(CACHE)" << flush;
        return reps;
    }
    ostringstream ps;
    ps << "experiments/g6/n" << n << ".g6";
    reps = load_g6(ps.str(), n);
    const int R = (int)reps.size();
    parallel_for(R, [&](int i) { reps[i] = canon(reps[i], n); });
    sort(reps.begin(), reps.end());
    reps.erase(unique(reps.begin(), reps.end()), reps.end());
    if ((int)reps.size() != OEIS_A000088[n]) {
        cout << "  A000088 FAIL expected " << OEIS_A000088[n]
             << " got " << reps.size() << "\n" << flush;
        exit(1);
    }
    save_masks_cache(n, reps);
    return reps;
}

struct DynResult {
    int states = 0;
    int num_attractors = 0;
    map<string, int> cycle_length_counts;
    int max_transient = 0;
    vector<vector<uint64_t>> cycles;
    vector<int> basin_sizes;
};

static DynResult quotient_dynamics(int n, const vector<uint64_t>& reps) {
    const int N = (int)reps.size();
    unordered_map<uint64_t, int> idx;
    idx.reserve((size_t)N * 2);
    for (int i = 0; i < N; i++) idx[reps[i]] = i;

    vector<int> nxt(N, -1);
    parallel_for(N, [&](int i) {
        uint64_t y = canon(con_mask(reps[i], n), n);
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
    deque<int> q;
    for (int i = 0; i < N; i++) if (indeg[i] == 0) q.push_back(i);
    vector<int> order;
    order.reserve(N);
    while (!q.empty()) {
        int x = q.front();
        q.pop_front();
        order.push_back(x);
        int y = nxt[x];
        if (--indeg[y] == 0) q.push_back(y);
    }

    vector<int> depth(N, 0);
    vector<int> root(N, -1);
    for (int i = 0; i < N; i++) if (indeg[i] > 0) root[i] = i;
    for (auto it = order.rbegin(); it != order.rend(); ++it) {
        int x = *it;
        root[x] = root[nxt[x]];
        depth[x] = depth[nxt[x]] + 1;
    }

    DynResult r;
    r.states = N;
    r.max_transient = 0;
    for (int x = 0; x < N; x++) r.max_transient = max(r.max_transient, depth[x]);

    unordered_map<int, int> basin;
    basin.reserve(N / 4 + 8);
    for (int x = 0; x < N; x++) basin[root[x]]++;

    vector<char> seen(N, 0);
    for (int s = 0; s < N; s++) {
        if (indeg[s] <= 0 || seen[s]) continue;
        vector<uint64_t> cyc;
        int x = s;
        while (!seen[x]) {
            seen[x] = 1;
            cyc.push_back(reps[x]);
            x = nxt[x];
        }
        r.cycles.push_back(move(cyc));
    }
    sort(r.cycles.begin(), r.cycles.end(),
         [](const vector<uint64_t>& a, const vector<uint64_t>& b) {
             if (a.size() != b.size()) return a.size() < b.size();
             return a[0] < b[0];
         });
    r.num_attractors = (int)r.cycles.size();
    for (auto& cyc : r.cycles) {
        r.cycle_length_counts[to_string(cyc.size())]++;
        r.basin_sizes.push_back(basin[idx.at(cyc[0])]);
    }
    return r;
}

static string dyn_cache_path(int n) {
    ostringstream os;
    os << "experiments/cache/n" << n << "_dyn.json";
    return os.str();
}

// serialize DynResult to compact JSON (no spaces)
static string dyn_to_json(const DynResult& r) {
    ostringstream o;
    o << "{\"states\":" << r.states
      << ",\"num_attractors\":" << r.num_attractors
      << ",\"cycle_length_counts\":{";
    bool first = true;
    for (auto& kv : r.cycle_length_counts) {
        if (!first) o << ",";
        first = false;
        o << "\"" << kv.first << "\":" << kv.second;
    }
    o << "},\"max_transient\":" << r.max_transient
      << ",\"basin_sizes\":[";
    for (size_t i = 0; i < r.basin_sizes.size(); i++) {
        if (i) o << ",";
        o << r.basin_sizes[i];
    }
    o << "],\"cycles\":[";
    for (size_t i = 0; i < r.cycles.size(); i++) {
        if (i) o << ",";
        o << "[";
        for (size_t j = 0; j < r.cycles[i].size(); j++) {
            if (j) o << ",";
            o << r.cycles[i][j];
        }
        o << "]";
    }
    o << "]}";
    return o.str();
}

static bool load_dyn_cache(int n, DynResult& r) {
    ifstream in(dyn_cache_path(n));
    if (!in) return false;
    string s((istreambuf_iterator<char>(in)), istreambuf_iterator<char>());
    // minimal parse: only need fields we wrote with known order
    auto find_num = [&](const string& key) -> long long {
        auto p = s.find("\"" + key + "\":");
        if (p == string::npos) return -1;
        p += key.size() + 3;
        return atoll(s.c_str() + p);
    };
    long long states = find_num("states");
    long long attr = find_num("num_attractors");
    long long maxt = find_num("max_transient");
    if (states < 0 || attr < 0) return false;
    r.states = (int)states;
    r.num_attractors = (int)attr;
    r.max_transient = (int)maxt;
    // cycle_length_counts
    r.cycle_length_counts.clear();
    auto clp = s.find("\"cycle_length_counts\":{");
    if (clp != string::npos) {
        clp = s.find('{', clp);
        auto cle = s.find('}', clp);
        string body = s.substr(clp + 1, cle - clp - 1);
        istringstream is(body);
        string tok;
        while (getline(is, tok, ',')) {
            auto c = tok.find(':');
            if (c == string::npos) continue;
            string k = tok.substr(0, c);
            if (k.size() >= 2 && k.front() == '"' && k.back() == '"')
                k = k.substr(1, k.size() - 2);
            r.cycle_length_counts[k] = atoi(tok.c_str() + c + 1);
        }
    }
    // basin_sizes
    r.basin_sizes.clear();
    auto bsp = s.find("\"basin_sizes\":[");
    if (bsp != string::npos) {
        bsp = s.find('[', bsp);
        auto bse = s.find(']', bsp);
        string body = s.substr(bsp + 1, bse - bsp - 1);
        istringstream is(body);
        string tok;
        while (getline(is, tok, ','))
            if (!tok.empty()) r.basin_sizes.push_back(atoi(tok.c_str()));
    }
    // cycles
    r.cycles.clear();
    size_t p = 0;
    while ((p = s.find("\"cycles\":[", p)) != string::npos) {
        // only the top-level one we wrote — take first after basin_sizes
        break;
    }
    auto cyp = s.find("\"cycles\":[");
    if (cyp == string::npos) return false;
    cyp = s.find('[', cyp);
    // parse nested arrays of uint64
    size_t i = cyp + 1;
    while (i < s.size() && s[i] != ']') {
        if (s[i] == '[') {
            i++;
            vector<uint64_t> cyc;
            while (i < s.size() && s[i] != ']') {
                char* end = nullptr;
                unsigned long long v = strtoull(s.c_str() + i, &end, 10);
                if (end == s.c_str() + i) break;
                cyc.push_back((uint64_t)v);
                i = (size_t)(end - s.c_str());
                if (i < s.size() && s[i] == ',') i++;
            }
            r.cycles.push_back(move(cyc));
            if (i < s.size() && s[i] == ']') i++;
        } else i++;
        if (i < s.size() && s[i] == ',') i++;
    }
    return (int)r.cycles.size() == r.num_attractors;
}

static void save_dyn_cache(int n, const DynResult& r) {
    MKDIR("experiments/cache");
    ofstream o(dyn_cache_path(n), ios::trunc);
    o << dyn_to_json(r);
}

static void write_json(const string& path,
                       const vector<int>& counts,
                       bool a_ok,
                       const vector<DynResult>& dyn,
                       double wall_s) {
    ofstream o(path);
    o << "{\n  \"counts\": {";
    for (int n = 1; n <= MAX_N; n++) {
        o << "\"" << n << "\": " << counts[n];
        if (n < MAX_N) o << ", ";
    }
    o << "},\n  \"a000088_ok\": " << (a_ok ? "true" : "false")
      << ",\n  \"source\": \"geng_bliss_0.77\"\n"
      << ",  \"wall_seconds\": " << wall_s << "\n"
      << ",  \"n\": {\n";
    for (int n = 2; n <= MAX_N; n++) {
        const auto& r = dyn[n];
        if (n > 2) o << ",\n";
        o << "    \"" << n << "\": {"
          << "\"states\": " << r.states
          << ", \"num_attractors\": " << r.num_attractors
          << ", \"cycle_length_counts\": {";
        bool first = true;
        for (auto& kv : r.cycle_length_counts) {
            if (!first) o << ", ";
            first = false;
            o << "\"" << kv.first << "\": " << kv.second;
        }
        o << "}, \"max_transient\": " << r.max_transient
          << ", \"basin_sizes\": [";
        for (size_t i = 0; i < r.basin_sizes.size(); i++) {
            if (i) o << ", ";
            o << r.basin_sizes[i];
        }
        o << "], \"cycles\": [";
        for (size_t i = 0; i < r.cycles.size(); i++) {
            if (i) o << ", ";
            o << "[";
            for (size_t j = 0; j < r.cycles[i].size(); j++) {
                if (j) o << ", ";
                o << r.cycles[i][j];
            }
            o << "]";
        }
        o << "]}";
    }
    o << "\n  }\n}\n";
}

int main() {
    auto t0 = Clock::now();
    vector<int> counts(MAX_N + 1, 0);
    vector<DynResult> dyn(MAX_N + 1);

    for (int n = 1; n <= MAX_N; n++) {
        auto tn = Clock::now();
        vector<uint64_t> reps = get_reps(n);
        counts[n] = (int)reps.size();
        double lsec = chrono::duration<double>(Clock::now() - tn).count();
        cout << "reps n = " << n << " classes = " << counts[n]
             << " (" << lsec << "s)  A000088 ok" << flush;

        if (n >= 2) {
            auto td = Clock::now();
            if (!load_dyn_cache(n, dyn[n])) {
                dyn[n] = quotient_dynamics(n, reps);
                save_dyn_cache(n, dyn[n]);
            } else {
                cout << " dyn(CACHE)" << flush;
            }
            double dsec = chrono::duration<double>(Clock::now() - td).count();
            cout << " dyn_attr=" << dyn[n].num_attractors << " lens={";
            for (auto& kv : dyn[n].cycle_length_counts)
                cout << kv.first << ":" << kv.second << " ";
            cout << "} maxt=" << dyn[n].max_transient
                 << " (" << dsec << "s)\n" << flush;
        } else {
            cout << "\n" << flush;
        }
    }

    if (dyn[9].num_attractors != 20 || dyn[9].cycle_length_counts["1"] != 20) {
        cerr << "n=9 cross-check FAIL attr=" << dyn[9].num_attractors
             << " lens1=" << dyn[9].cycle_length_counts["1"] << "\n";
        return 1;
    }
    cout << "n=9 cross-check vs exp015: PASS (attr=20, all fixed)\n" << flush;

    bool a_ok = true;
    for (int n = 1; n <= MAX_N; n++)
        if (counts[n] != OEIS_A000088[n]) a_ok = false;

    double wall = chrono::duration<double>(Clock::now() - t0).count();
    write_json("experiments/exp017_cpp_results.json", counts, a_ok, dyn, wall);
    cout << "saved experiments/exp017_cpp_results.json in " << wall << "s\n";

    ofstream fm("experiments/exp017_fixed_masks_n10.txt");
    int fixed10 = 0;
    for (auto& cyc : dyn[10].cycles) {
        if (cyc.size() == 1) {
            fm << cyc[0] << "\n";
            fixed10++;
        }
    }
    fm.close();
    cout << "n=10 fixed classes for phase2: " << fixed10 << "\n";
    return a_ok ? 0 : 1;
}
