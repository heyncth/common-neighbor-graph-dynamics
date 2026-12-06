import json
import os
import itertools
from collections import deque

import igraph as ig
import networkx as nx

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_JSON = os.path.join(BASE, "experiments", "exp013_results_n8.json")

OEIS_A000088 = {1: 1, 2: 2, 3: 4, 4: 11, 5: 34, 6: 156, 7: 1044, 8: 12346}

_canon_cache = {}

def mask_edges(mask, n):
    es = []
    e = 0
    for i in range(n):
        for j in range(i + 1, n):
            if mask >> e & 1:
                es.append((i, j))
            e += 1
    return es

def edges_mask(es, n):
    s = set((min(u, v), max(u, v)) for u, v in es)
    m = 0
    e = 0
    for i in range(n):
        for j in range(i + 1, n):
            if (i, j) in s:
                m |= 1 << e
            e += 1
    return m

def canon(n, mask):
    key = (n, mask)
    hit = _canon_cache.get(key)
    if hit is not None:
        return hit
    g = ig.Graph(n=n, edges=mask_edges(mask, n))
    perm = g.canonical_permutation()
    gp = g.permute_vertices(perm)
    cm = edges_mask(gp.get_edgelist(), n)
    _canon_cache[key] = cm
    return cm

def con_mask(n, mask):
    adj = [0] * n
    for u, v in mask_edges(mask, n):
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    m = 0
    e = 0
    for i in range(n):
        for j in range(i + 1, n):
            if adj[i] & adj[j]:
                m |= 1 << e
            e += 1
    return m

def generate_classes(max_n):
    classes = {1: [0]}
    counts = {1: 1}
    for n in range(2, max_n + 1):
        seen = set()
        half = n - 1
        for pm in classes[n - 1]:
            pedges = mask_edges(pm, half)
            for sub in range(1 << half):
                es = list(pedges)
                for i in range(half):
                    if sub >> i & 1:
                        es.append((i, n - 1))
                c = canon(n, edges_mask(es, n))
                seen.add(c)
        classes[n] = sorted(seen)
        counts[n] = len(seen)
        print("generated n =", n, "classes =", len(seen), flush=True)
    return classes, counts

def quotient_dynamics(n, reps):
    idx = {m: i for i, m in enumerate(reps)}
    N = len(reps)
    nxt = [idx[canon(n, con_mask(n, m))] for m in reps]
    indeg = [0] * N
    for x in range(N):
        indeg[nxt[x]] += 1
    q = deque(i for i in range(N) if indeg[i] == 0)
    order = []
    while q:
        x = q.popleft()
        order.append(x)
        y = nxt[x]
        indeg[y] -= 1
        if indeg[y] == 0:
            q.append(y)
    cyc = [i for i in range(N) if indeg[i] > 0]
    depth = [0] * N
    root = [-1] * N
    for s in cyc:
        root[s] = s
    for x in reversed(order):
        root[x] = root[nxt[x]]
        depth[x] = depth[nxt[x]] + 1
    basins = {}
    for x in range(N):
        r = root[x]
        basins[r] = basins.get(r, 0) + 1
    seen = set()
    cycles = []
    for s in cyc:
        if s in seen:
            continue
        cur = []
        x = s
        while x not in seen:
            seen.add(x)
            cur.append(x)
            x = nxt[x]
        cycles.append(cur)
    cycles.sort(key=lambda c: (len(c), c[0]))
    return {
        "n": n,
        "states": N,
        "num_attractors": len(cycles),
        "cycle_length_counts": {str(L): sum(1 for c in cycles if len(c) == L)
                                for L in sorted(set(len(c) for c in cycles))},
        "max_transient": max(depth) if order else 0,
        "basin_sizes": {str(c[0]): basins[c[0]] for c in cycles},
        "cycles": [[reps[i] for i in c] for c in cycles],
        "cycle_of": {str(c[0]): [reps[i] for i in c] for c in cycles},
    }

def all_labelings(n, mask):
    es0 = mask_edges(mask, n)
    out = set()
    for p in itertools.permutations(range(n)):
        s = set((min(p[u], p[v]), max(p[u], p[v])) for u, v in es0)
        m = 0
        e = 0
        for i in range(n):
            for j in range(i + 1, n):
                if (i, j) in s:
                    m |= 1 << e
                e += 1
        out.add(m)
    return out

def labeled_periods(n, masks):
    masks = set(masks)
    nxt = {m: con_mask(n, m) for m in masks}
    for m, y in nxt.items():
        if y not in masks:
            raise RuntimeError("class closure broken at n=%d" % n)
    kind = {}
    for start in masks:
        if start in kind:
            continue
        path = []
        x = start
        while x not in kind:
            kind[x] = -1
            path.append(x)
            x = nxt[x]
        if kind[x] == -1:
            i = path.index(x)
            cyc = path[i:]
            L = len(cyc)
            for y in cyc:
                kind[y] = L
            for y in path[:i]:
                kind[y] = 0
        else:
            for y in path:
                kind[y] = 0
    cycles_by_len = {}
    for m, k in kind.items():
        if k and k > 0:
            cycles_by_len.setdefault(str(k), []).append(m)
    num_cycles = {L: len(ms) // int(L) for L, ms in cycles_by_len.items()}
    cycles = []
    seen = set()
    for m, k in kind.items():
        if k and k > 0 and m not in seen:
            c = []
            x = m
            while x not in seen:
                seen.add(x)
                c.append(x)
                x = nxt[x]
            cycles.append(c)
    return {
        "graphs": len(masks),
        "num_labeled_attractors": sum(num_cycles.values()),
        "cycle_length_counts": dict(sorted(num_cycles.items())),
        "transient_graphs": sum(1 for k in kind.values() if k == 0),
        "max_labeled_period": max((int(L) for L in num_cycles), default=0),
        "kind": kind,
        "nxt": nxt,
        "cycles": cycles,
    }

def is_hamiltonian_cycle(n, mask):
    deg = [0] * n
    for u, v in mask_edges(mask, n):
        deg[u] += 1
        deg[v] += 1
    if any(d != 2 for d in deg):
        return False
    seenv = set()
    stack = [0]
    while stack:
        x = stack.pop()
        if x in seenv:
            continue
        seenv.add(x)
        for u, v in mask_edges(mask, n):
            if u == x and v not in seenv:
                stack.append(v)
            elif v == x and u not in seenv:
                stack.append(u)
    return len(seenv) == n

def triple_orbit_size(n, triple):
    es = [mask_edges(m, n) for m in triple]
    keys = set()
    for p in itertools.permutations(range(n)):
        rel = []
        for e0s in es:
            s = set((min(p[u], p[v]), max(p[u], p[v])) for u, v in e0s)
            m = 0
            e = 0
            for i in range(n):
                for j in range(i + 1, n):
                    if (i, j) in s:
                        m |= 1 << e
                    e += 1
            rel.append(m)
        keys.add(tuple(sorted(rel)))
    return len(keys)

def aut_size(n, mask):
    es = set(mask_edges(mask, n))
    cnt = 0
    for p in itertools.permutations(range(n)):
        ok = True
        for u, v in es:
            a, b = p[u], p[v]
            if a > b:
                a, b = b, a
            if (a, b) not in es:
                ok = False
                break
        if ok:
            cnt += 1
    return cnt

def invariants(n, mask):
    es = mask_edges(mask, n)
    g = nx.Graph()
    g.add_nodes_from(range(n))
    g.add_edges_from(es)
    deg = sorted((d for _, d in g.degree()), reverse=True)
    comps = sorted((len(c) for c in nx.connected_components(g)), reverse=True)
    diam = max((nx.diameter(g.subgraph(c)) for c in nx.connected_components(g)),
               default=0)
    clique = max((len(c) for c in nx.find_cliques(g)), default=0)
    return {
        "edges": [list(e) for e in es],
        "num_edges": len(es),
        "degree_sequence": deg,
        "component_sizes": comps,
        "diameter_max_component": diam,
        "clique_number": clique,
        "aut_size": aut_size(n, mask),
        "is_2regular_connected": deg == [2] * n and len(comps) == 1,
    }

def analyze_n(n, reps):
    res = quotient_dynamics(n, reps)
    artifacts = []
    for cyc in res["cycles"]:
        entry = {"cycle_len": len(cyc), "states": []}
        for m in cyc:
            inv = invariants(n, m)
            inv["canonical_mask"] = m
            entry["states"].append(inv)
        artifacts.append(entry)
    res.pop("cycles")
    res.pop("cycle_of")
    res["cycle_artifacts"] = artifacts
    res["cycles_gt3"] = [a for a in artifacts if a["cycle_len"] > 3]
    return res

def phase2_labeled(n, fixed_masks):
    union = set()
    class_sizes = {}
    for m in fixed_masks:
        L = all_labelings(n, m)
        class_sizes[m] = len(L)
        union |= L
    per = labeled_periods(n, union)
    res = {
        "fixed_classes": len(fixed_masks),
        "class_sizes": {str(m): s for m, s in sorted(class_sizes.items())},
        "total_labeled_graphs_in_fixed_classes": per["graphs"],
        "sum_class_sizes_check": sum(class_sizes.values()) == len(union),
        "num_labeled_attractors": per["num_labeled_attractors"],
        "labeled_cycle_length_counts": per["cycle_length_counts"],
        "max_labeled_period": per["max_labeled_period"],
        "transient_graphs_within_classes": per["transient_graphs"],
    }
    fam = {"all_hamiltonian": 0, "other": 0}
    ham_by_len = {}
    gt3 = []
    for cyc in per["cycles"]:
        L = len(cyc)
        all_ham = all(is_hamiltonian_cycle(n, m) for m in cyc)
        if L > 3:
            gt3.append({"period": L, "states": [mask_edges(m, n) for m in cyc]})
        fam["all_hamiltonian" if all_ham else "other"] += 1
        ham_by_len[str(L)] = ham_by_len.get(str(L), 0) + (1 if all_ham else 0)
    res["cycle_family"] = fam
    res["all_hamiltonian_by_len"] = ham_by_len
    res["labeled_cycles_gt3"] = gt3
    threes = [c for c in per["cycles"] if len(c) == 3]
    if threes:
        orbit = triple_orbit_size(n, threes[0])
        res["three_cycles"] = len(threes)
        res["orbit_size_of_first_triple_under_Sn"] = orbit
        res["all_3cycle_triples_single_Sn_orbit"] = (orbit == len(threes))
        res["all_3cycle_states_hamiltonian"] = all(
            is_hamiltonian_cycle(n, m) for c in threes for m in c)
    return res

def main():
    classes, counts = generate_classes(8)
    print("counts:", counts, flush=True)
    ok = all(counts[n] == OEIS_A000088[n] for n in range(1, 9))
    print("A000088 validation:", "PASS" if ok else "FAIL " + str(counts), flush=True)
    if not ok:
        return

    results = {"counts": {str(k): v for k, v in counts.items()},
               "a000088_ok": ok, "n": {}}
    for n in range(2, 9):
        r = analyze_n(n, classes[n])
        results["n"][str(n)] = r
        print("n =", n, "attractors =", r["num_attractors"],
              "lens =", r["cycle_length_counts"],
              "maxt =", r["max_transient"],
              "gt3 =", len(r["cycles_gt3"]), flush=True)
        if n == 7:
            print("n7 quotient 3-cycles:",
                  r["cycle_length_counts"].get("3", 0), flush=True)

    results["phase2_labeled"] = {}
    for n in (7, 8):
        fixed_masks = [a["states"][0]["canonical_mask"]
                       for a in results["n"][str(n)]["cycle_artifacts"]
                       if a["cycle_len"] == 1]
        p2 = phase2_labeled(n, fixed_masks)
        results["phase2_labeled"][str(n)] = p2
        print("phase2 n =", n, "labeled graphs swept =",
              p2["total_labeled_graphs_in_fixed_classes"],
              "attractors =", p2["labeled_cycle_length_counts"],
              "max period =", p2["max_labeled_period"], flush=True)
        if n == 7 and "three_cycles" in p2:
            print("  n7 labeled 3-cycles:", p2["three_cycles"],
                  "all Hamiltonian:", p2["all_3cycle_states_hamiltonian"],
                  "single Sn orbit:", p2["all_3cycle_triples_single_Sn_orbit"],
                  "(orbit size", p2["orbit_size_of_first_triple_under_Sn"], ")",
                  flush=True)

    ref_path = os.path.join(BASE, "experiments", "exp012_results.json")
    if os.path.exists(ref_path):
        with open(ref_path) as f:
            ref = json.load(f)
        from collections import Counter as _Counter
        rc = _Counter(a["cycle_len"] for a in ref["n7_ge1"]["attractors"])
        results["exp012_reference_n7"] = dict(sorted(rc.items()))
        p2_7 = results["phase2_labeled"]["7"]
        results["phase2_n7_matches_exp012"] = (
            {k: int(v) for k, v in p2_7["labeled_cycle_length_counts"].items()}
            == {str(k): v for k, v in rc.items()})
        print("phase2 n=7 vs exp012 labeled census:",
              results["phase2_n7_matches_exp012"], flush=True)

    results["conjecture_cycles_le3"] = all(
        all(int(L) <= 3 for L in n["cycle_length_counts"])
        for n in results["n"].values()
    ) and all(
        p["max_labeled_period"] <= 3
        for p in results["phase2_labeled"].values()
    )
    results["labeled_cycles_gt3_found"] = any(
        p["labeled_cycles_gt3"]
        for p in results["phase2_labeled"].values()
    )
    with open(OUT_JSON, "w") as f:
        json.dump(results, f, indent=1)
    print("saved", OUT_JSON, flush=True)
    print("conjecture cycles <= 3 (quotient n=2..8 + labeled phase2 n=7,8):",
          results["conjecture_cycles_le3"], flush=True)
    print("labeled cycles > 3 found:", results["labeled_cycles_gt3_found"],
          flush=True)

if __name__ == "__main__":
    main()
