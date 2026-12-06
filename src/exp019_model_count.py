"""Fix model count with proper isomorphism (multiset of typed components).

Model: disjoint union of components, each component is either:
- K_a for a >= 1 (a=1 is isolate; a=2 FORBIDDEN as single edge = P2, con(P2)=empty != P2)
- C_b for b odd >= 5 (C_3 = K_3 already counted as clique; even cycles not fixed)

con preserves disjoint unions, so con-fixed graphs = unions of con-fixed connected graphs.
Connected con-fixed (verified n<=10 + literature): K_a (a>=1), C_b (b odd >=5).
Wait: is K_2 = P2 con-fixed? con(P2) = empty (no common neighbor on 2 verts). Not fixed.
Is K_1 fixed? vacuously yes (no edges).
Is C_3 = K_3 fixed? con(K_3)=K_3 yes.

So allowed component types by size:
  size 1: K_1 only (1 way)
  size 2: NONE (K_2 not fixed, C_2 doesn't exist)
  size 3: K_3 only (1 way)  [C_3 = K_3]
  size m >= 4 even: K_m only (1 way)  [C_even not fixed]
  size m >= 5 odd: K_m or C_m (2 ways)

Count unlabeled graphs = count multisets of such components summing to n.
"""
from collections import Counter
from functools import lru_cache
from itertools import combinations_with_replacement


def component_options(size: int) -> list[str]:
    if size == 1:
        return ["K1"]
    if size == 2:
        return []  # forbidden
    if size == 3:
        return ["K3"]
    if size % 2 == 0:  # even >= 4
        return [f"K{size}"]
    # odd >= 5
    return [f"K{size}", f"C{size}"]


def partitions(n: int, maxp: int | None = None):
    if n == 0:
        yield ()
        return
    if maxp is None or maxp > n:
        maxp = n
    for first in range(maxp, 0, -1):
        for rest in partitions(n - first, first):
            yield (first,) + rest


def count_fixed_model(n: int) -> int:
    """Count unlabeled con-fixed graphs on n vertices (multiset of typed components)."""
    total = 0
    for part in partitions(n):
        # part is sorted tuple of component sizes, e.g. (1,1,5,5) for n=12
        # For each distinct size, we choose a multiset of types from that size's options.
        # Sizes may repeat: e.g. two size-5 components.
        # Group by size:
        size_counts = Counter(part)
        ways = 1
        ok = True
        for sz, cnt in size_counts.items():
            opts = component_options(sz)
            if not opts:
                ok = False
                break
            # number of multisets of size cnt from len(opts) types
            # = C(cnt + len(opts) - 1, cnt)
            from math import comb
            ways *= comb(cnt + len(opts) - 1, cnt)
        if ok:
            total += ways
    return total


def main():
    model = []
    actual = [1, 2, 3, 5, 7, 10, 14, 20, 28]  # Q(n) for n=2..10
    print("n | model | actual Q | match")
    for n in range(2, 11):
        c = count_fixed_model(n)
        model.append(c)
        a = actual[n - 2]
        print(f"{n:2d} | {c:5d} | {a:8d} | {c == a}")
    print(f"\nmodel: {model}")
    print(f"actual: {actual}")
    print(f"ALL MATCH: {model == actual}")

    # Also enumerate n=10 explicitly to list all 28 and compare with fixed masks
    print("\n=== n=10 model enumeration ===")
    from pathlib import Path
    import networkx as nx

    ROOT = Path(__file__).resolve().parents[1]
    masks = [
        int(x)
        for x in (ROOT / "experiments" / "exp017_fixed_masks_n10.txt")
        .read_text()
        .split()
        if x.strip()
    ]

    def mask_edges(mask, n):
        es = []
        e = 0
        for i in range(n):
            for j in range(i + 1, n):
                if (mask >> e) & 1:
                    es.append((i, j))
                e += 1
        return es

    def graph_key(mask, n):
        g = nx.Graph()
        g.add_nodes_from(range(n))
        g.add_edges_from(mask_edges(mask, n))
        # canonical string: sorted component "type signatures"
        sigs = []
        for comp in nx.connected_components(g):
            sub = g.subgraph(comp)
            m = len(comp)
            e = sub.number_of_edges()
            degs = sorted((d for _, d in sub.degree()), reverse=True)
            if e == m * (m - 1) // 2:
                sigs.append(f"K{m}")
            elif e == m and all(d == 2 for d in degs):
                sigs.append(f"C{m}")
            else:
                # should not happen for fixed classes
                sigs.append(f"X{m}e{e}d{degs}")
        return tuple(sorted(sigs))

    actual_sigs = sorted(graph_key(m, 10) for m in masks)
    print(f"actual fixed signatures ({len(actual_sigs)}):")
    for s in actual_sigs:
        print(f"  {s}")

    # model enumeration for n=10
    model_sigs = []
    for part in partitions(10):
        size_counts = Counter(part)
        # enumerate all type assignments
        type_lists = []
        ok = True
        for sz in sorted(size_counts):
            opts = component_options(sz)
            if not opts:
                ok = False
                break
            cnt = size_counts[sz]
            # all multisets of size cnt from opts
            from itertools import combinations_with_replacement as cwr
            type_lists.append([(sz, t) for t in cwr(opts, cnt)])
        if not ok:
            continue
        # cartesian product
        from itertools import product
        for combo in product(*type_lists):
            # combo is list of lists of (size, type) for each distinct size
            flat = []
            for lst in combo:
                flat.extend(lst)
            # flat has one (size,type) per component; sort by size then type for canonical
            flat_sorted = tuple(sorted(flat, key=lambda x: (x[0], x[1])))
            sigs = tuple(t for _, t in sorted(flat, key=lambda x: (x[0], x[1])))
            # actually sort types within same size already handled by cwr
            sigs = tuple(t for _, t in flat_sorted)
            model_sigs.append(sigs)

    # dedup (should already be unique if cwr correct)
    model_sigs = sorted(set(model_sigs))
    print(f"\nmodel signatures ({len(model_sigs)}):")
    for s in model_sigs:
        print(f"  {s}")

    print(f"\nmodel count: {len(model_sigs)}, actual: {len(actual_sigs)}")
    print(f"sets equal: {set(model_sigs) == set(actual_sigs)}")
    only_model = set(model_sigs) - set(actual_sigs)
    only_actual = set(actual_sigs) - set(model_sigs)
    if only_model:
        print(f"only in model: {only_model}")
    if only_actual:
        print(f"only in actual: {only_actual}")


if __name__ == "__main__":
    main()
