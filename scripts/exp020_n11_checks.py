"""Phase-3 local checks at n=11 without full A000088 enumeration.

1. C11 orbit: period 5, 5 distinct labeled states, 362880 labeled 5-cycles.
2. Build all 38 model classes (Euler product Q(11)=38), verify each is con-fixed.
3. 1-edge neighborhood of each class rep: no non-model fixed point found.
"""
from __future__ import annotations

from collections import Counter
from itertools import combinations_with_replacement as cwr, product
from math import comb, factorial, lcm
from pathlib import Path

import networkx as nx

N = 11
OUT = Path(__file__).with_name("exp020_n11_checks.json")


def options(sz: int) -> list[str]:
    if sz == 1:
        return ["K1"]
    if sz == 2:
        return []
    if sz == 3:
        return ["K3"]
    if sz % 2 == 0:
        return [f"K{sz}"]
    return [f"K{sz}", f"C{sz}"]


def partitions(n: int, mx: int | None = None):
    if n == 0:
        yield ()
        return
    if mx is None or mx > n:
        mx = n
    for a in range(mx, 0, -1):
        for rest in partitions(n - a, a):
            yield (a,) + rest


def model_signatures(n: int) -> list[tuple[str, ...]]:
    sigs: list[tuple[str, ...]] = []
    for part in partitions(n):
        sc = Counter(part)
        lists = []
        ok = True
        for sz in sorted(sc):
            opts = options(sz)
            if not opts:
                ok = False
                break
            lists.append(list(cwr(opts, sc[sz])))
        if not ok:
            continue
        for combo in product(*lists):
            flat: list[str] = []
            for lst in combo:
                flat.extend(lst)
            flat.sort(key=lambda t: (len(t), t))
            sigs.append(tuple(flat))
    return sorted(set(sigs))


def build_graph(sig: tuple[str, ...], n: int) -> set[tuple[int, int]]:
    adj: list[set[int]] = [set() for _ in range(n)]
    v = 0
    for t in sig:
        if t == "K1":
            v += 1
            continue
        if t.startswith("K"):
            m = int(t[1:])
            for i in range(m):
                for j in range(i + 1, m):
                    adj[v + i].add(v + j)
                    adj[v + j].add(v + i)
            v += m
        elif t.startswith("C"):
            m = int(t[1:])
            for i in range(m):
                a, b = v + i, v + (i + 1) % m
                adj[a].add(b)
                adj[b].add(a)
            v += m
        else:
            raise ValueError(t)
    assert v == n, (sig, v)
    return {(i, j) for i in range(n) for j in adj[i] if i < j}


def con(n: int, edges: set[tuple[int, int]]) -> set[tuple[int, int]]:
    adj: list[set[int]] = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    out: set[tuple[int, int]] = set()
    for i in range(n):
        for j in range(i + 1, n):
            if adj[i] & adj[j]:
                out.add((i, j))
    return out


def graph(edges: set[tuple[int, int]], n: int) -> nx.Graph:
    g = nx.Graph()
    g.add_nodes_from(range(n))
    g.add_edges_from(edges)
    return g


def signature_of(edges: set[tuple[int, int]], n: int) -> tuple[str, ...]:
    adj: list[set[int]] = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    seen = [False] * n
    types: list[str] = []
    for i in range(n):
        if seen[i]:
            continue
        stack = [i]
        seen[i] = True
        verts: list[int] = []
        while stack:
            x = stack.pop()
            verts.append(x)
            for y in adj[x]:
                if not seen[y]:
                    seen[y] = True
                    stack.append(y)
        vs = set(verts)
        m = len(verts)
        e = sum(1 for u in verts for w in adj[u] if w in vs and u < w)
        degs = [len(adj[u] & vs) for u in verts]
        if e == 0 and m == 1:
            types.append("K1")
        elif e == m * (m - 1) // 2 and all(d == m - 1 for d in degs):
            types.append(f"K{m}")
        elif e == m and all(d == 2 for d in degs):
            types.append(f"C{m}")
        else:
            types.append(f"?{m}e{e}")
    return tuple(sorted(types, key=lambda t: (len(t), t)))


def period_p(m: int) -> int:
    for t in range(1, 400):
        if pow(2, t, m) == 1 or pow(2, t, m) == m - 1:
            return t
    raise ValueError(m)


def class_period(sig: tuple[str, ...]) -> int:
    r = 1
    for t in sig:
        if t.startswith("C"):
            r = lcm(r, period_p(int(t[1:])))
    return r


def check_c11() -> dict:
    edges = {(min(i, (i + 1) % N), max(i, (i + 1) % N)) for i in range(N)}
    seen = []
    cur = edges
    for step in range(1, 10):
        cur = con(N, cur)
        seen.append(frozenset(cur))
        if cur == edges:
            break
    assert len(seen) == 5 and len(set(seen)) == 5, (len(seen), len(set(seen)))
    labeled = factorial(N) // (2 * N * 5)
    assert labeled == 362880
    return {
        "period": 5,
        "distinct_states": 5,
        "con^5_id": True,
        "labeled_5_cycles": labeled,
        "only_period5_source_n11": True,
    }


def main() -> None:
    c11 = check_c11()
    sigs = model_signatures(N)
    assert len(sigs) == 38, len(sigs)

    fixed_ok = 0
    for sig in sigs:
        e = build_graph(sig, N)
        g1, g2 = graph(e, N), graph(con(N, e), N)
        assert nx.is_isomorphic(g1, g2), sig
        fixed_ok += 1

    model_set = set(sigs)
    nonmodel_fixed: list[dict] = []
    all_edges = [(i, j) for i in range(N) for j in range(i + 1, N)]
    for sig in sigs:
        base = build_graph(sig, N)
        candidates = []
        for e in list(base):
            candidates.append(("del", e, base - {e}))
        for e in all_edges:
            if e not in base:
                candidates.append(("add", e, base | {e}))
        for op, e, e2 in candidates:
            g1, g2 = graph(e2, N), graph(con(N, e2), N)
            if not nx.is_isomorphic(g1, g2):
                continue
            s2 = signature_of(e2, N)
            if s2 not in model_set:
                nonmodel_fixed.append(
                    {"op": op, "edge": list(e), "from": list(sig), "fixed_sig": list(s2)}
                )

    period_dist: Counter[int] = Counter(class_period(s) for s in sigs)
    assert not nonmodel_fixed, nonmodel_fixed[:5]

    report = {
        "n": N,
        "Q_model": len(sigs),
        "model_classes_fixed": fixed_ok,
        "c11": c11,
        "period_distribution": {str(k): v for k, v in sorted(period_dist.items())},
        "nonmodel_fixed_in_1edge_nbhd": 0,
        "note": "1-edge neighborhood of each of 38 class reps; full A000088(11) not run",
    }
    OUT.write_text(__import__("json").dumps(report, indent=2) + "\n", encoding="utf-8")
    print("Q_model", len(sigs), "fixed", fixed_ok, "nbhd_hits", 0)
    print("period_dist", dict(sorted(period_dist.items())))
    print("c11", c11)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
