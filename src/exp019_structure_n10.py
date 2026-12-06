"""Independent analysis: pattern hunt + structure of fixed classes for 000003.

Assumptions:
- exp017_fixed_masks_n10.txt: 28 canonical masks (bliss) of quotient-fixed classes
- exp018_phase2_n10.json: labeled census
- Quotient-fixed model: disjoint unions of K_m (m!=2), odd C_m, isolates
"""
import json
import itertools
from collections import Counter
from pathlib import Path

import networkx as nx

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent


def mask_edges(mask: int, n: int):
    es = []
    e = 0
    for i in range(n):
        for j in range(i + 1, n):
            if (mask >> e) & 1:
                es.append((i, j))
            e += 1
    return es


def edges_mask(es, n: int) -> int:
    s = set((min(u, v), max(u, v)) for u, v in es)
    m = 0
    e = 0
    for i in range(n):
        for j in range(i + 1, n):
            if (i, j) in s:
                m |= 1 << e
            e += 1
    return m


def aut_size(n: int, mask: int) -> int:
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


def classify_fixed(mask: int, n: int) -> str:
    """Classify a quotient-fixed graph into structural families."""
    g = nx.Graph()
    g.add_nodes_from(range(n))
    g.add_edges_from(mask_edges(mask, n))
    degs = sorted((d for _, d in g.degree()), reverse=True)
    comps = sorted((len(c) for c in nx.connected_components(g)), reverse=True)
    edges = g.number_of_edges()

    # empty graph
    if edges == 0:
        return "empty"
    # complete graph K_n
    if edges == n * (n - 1) // 2:
        return f"K_{n}"
    # disjoint union of cliques only (cluster graph, no C_m m>=3 odd, no P3)
    # cluster = every component is a clique
    is_cluster = all(
        g.subgraph(c).number_of_edges() == len(c) * (len(c) - 1) // 2
        for c in nx.connected_components(g)
    )
    if is_cluster:
        # exclude K_2 components (m=2 forbidden in model? model says m!=2 for K_m)
        # actually model: K_m with m!=2, odd C_m, isolates. Isolates = K_1.
        # K_2 = single edge = P2. Does model allow?
        # Prior note: "disjoint unions of K_m (m≠2), odd C_m, isolates"
        # So K_2 (single edge) is NOT in model?
        sizes = sorted((len(c) for c in nx.connected_components(g)), reverse=True)
        # check each component is clique
        if all(
            g.subgraph(c).number_of_edges() == len(c) * (len(c) - 1) // 2
            for c in nx.connected_components(g)
        ):
            # component sizes
            return "cluster:" + "+".join(f"K{s}" for s in sizes)

    # single cycle?
    if edges == n and all(d == 2 for d in degs) and nx.is_connected(g):
        # find cycle length
        return f"C_{n}"

    # general: report degree sequence + comps
    return f"other:deg={degs},comps={comps},E={edges}"


def main():
    # load fixed masks n=10
    masks = []
    p = ROOT / "experiments" / "exp017_fixed_masks_n10.txt"
    for line in p.read_text().splitlines():
        line = line.strip()
        if line:
            masks.append(int(line))
    print(f"n=10 fixed classes: {len(masks)}")

    n = 10
    rows = []
    for m in sorted(masks):
        g = nx.Graph()
        g.add_nodes_from(range(n))
        g.add_edges_from(mask_edges(m, n))
        degs = sorted((d for _, d in g.degree()), reverse=True)
        comps = sorted((len(c) for c in nx.connected_components(g)), reverse=True)
        a = aut_size(n, m)
        fam = classify_fixed(m, n)
        rows.append(
            {
                "mask": m,
                "E": g.number_of_edges(),
                "deg": degs,
                "comps": comps,
                "aut": a,
                "family": fam,
                "class_size": 3628800 // a if a else 0,  # n!/|Aut|
            }
        )
        print(f"  E={g.number_of_edges():2d} aut={a:5d} size={3628800 // a:7d} "
              f"comps={comps} deg={degs} -> {fam}")

    # sum class sizes should = total labeled graphs in fixed classes
    total = sum(r["class_size"] for r in rows)
    p10 = json.loads((ROOT / "experiments" / "exp018_phase2_n10.json").read_text())
    print(f"\nsum class_sizes = {total}")
    print(f"exp018 total_labeled = {p10['total_labeled_graphs_in_fixed_classes']}")
    print(f"match: {total == p10['total_labeled_graphs_in_fixed_classes']}")

    # family census
    fam_counts = Counter(r["family"].split(":")[0] for r in rows)
    print(f"\nfamily census: {dict(fam_counts)}")

    # sequence analysis
    labeled = [1, 2, 6, 23, 89, 451, 2503, 19452, 149596]
    quotient = [1, 2, 3, 5, 7, 10, 14, 20, 28]
    print("\n=== sequence ratios ===")
    for i in range(1, len(labeled)):
        r = labeled[i] / labeled[i - 1]
        q = quotient[i] / quotient[i - 1] if quotient[i - 1] else 0
        lq = labeled[i] / quotient[i]
        print(f"n={i+2}: L_ratio={r:.2f} Q_ratio={q:.2f} L/Q={lq:.1f}")

    # OEIS-like: check simple formulas for quotient
    print("\n=== quotient sequence probes ===")
    # Q(n) vs partitions, Bell, etc for n=2..10
    # known: Q = 1,2,3,5,7,10,14,20,28 for n=2..10
    # try: Q(n) = Q(n-1) + floor((n-1)/2) or similar
    diffs = [quotient[i] - quotient[i - 1] for i in range(1, len(quotient))]
    print(f"Q diffs: {diffs}")
    # second diffs
    d2 = [diffs[i] - diffs[i - 1] for i in range(1, len(diffs))]
    print(f"Q 2nd diffs: {d2}")

    # hypothesis: Q(n) counts number of "isomorphism types of con-fixed graphs on n vertices"
    # i.e. number of unlabeled graphs G with con(G) ~= G
    # For n=10 we have 28 such classes. Check structure families.
    non_cluster = [r for r in rows if not r["family"].startswith("cluster") and r["family"] not in ("empty",)]
    print(f"\nnon-cluster fixed classes: {len(non_cluster)}")
    for r in non_cluster:
        print(f"  {r['family']} E={r['E']} aut={r['aut']}")

    # save rows
    out = {
        "n": 10,
        "fixed_classes": rows,
        "family_census": dict(fam_counts),
        "sum_class_sizes": total,
        "exp018_total": p10["total_labeled_graphs_in_fixed_classes"],
        "match": total == p10["total_labeled_graphs_in_fixed_classes"],
        "labeled_sequence": labeled,
        "quotient_sequence": quotient,
        "quotient_diffs": diffs,
    }
    outp = HERE / "exp019_structure_n10.json"
    outp.write_text(json.dumps(out, indent=1))
    print(f"\nsaved {outp}")


if __name__ == "__main__":
    main()
