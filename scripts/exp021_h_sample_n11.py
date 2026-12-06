"""Hunt for counterexamples to Hypothesis H at n=11 by random sampling.

Full A000088(11) ~ 1.02e9 is out of scope. Sample random labeled graphs,
iterate con to a fixed point or cycle, and check:
1. quotient orbit length == 1 (H) for every sample
2. every cyclic unlabeled class is a model class (K1 / Ka / odd Cb unions)
3. orbit length and period match orbit-stabilizer prediction when fixed
"""
from __future__ import annotations

import json
import random
from collections import Counter
from pathlib import Path

import networkx as nx

N = 11
SAMPLES = 5000
SEED = 20261207
OUT = Path(__file__).with_name("exp021_h_sample_n11.json")


def con(edges: set[tuple[int, int]], n: int = N) -> set[tuple[int, int]]:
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


def to_nx(edges: set[tuple[int, int]]) -> nx.Graph:
    g = nx.Graph()
    g.add_nodes_from(range(N))
    g.add_edges_from(edges)
    return g


def signature(edges: set[tuple[int, int]]) -> tuple[str, ...]:
    adj: list[set[int]] = [set() for _ in range(N)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    seen = [False] * N
    types: list[str] = []
    for i in range(N):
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


def is_model_sig(sig: tuple[str, ...]) -> bool:
    return all(not t.startswith("?") for t in sig)


def period_p(m: int) -> int:
    for t in range(1, 400):
        if pow(2, t, m) == 1 or pow(2, t, m) == m - 1:
            return t
    raise ValueError(m)


def predicted_period(sig: tuple[str, ...]) -> int:
    from math import lcm

    r = 1
    for t in sig:
        if t.startswith("C"):
            r = lcm(r, period_p(int(t[1:])))
    return r


def random_graph(rng: random.Random) -> set[tuple[int, int]]:
    p = rng.random()
    # mix densities
    edges: set[tuple[int, int]] = set()
    for i in range(N):
        for j in range(i + 1, N):
            if rng.random() < p:
                edges.add((i, j))
    return edges


def iterate_orbit(edges: set[tuple[int, int]], max_steps: int = 64):
    """Return labeled orbit info.

    labeled_period: min t>=1 with con^t(G) == G as edge sets (0 if never in max_steps).
    quotient_period: min t>=1 with con^t(G) ~= G (exact iso), 0 if never.
    cycle_labeled: edge-sets on labeled cycle once found.
    """
    # labeled: exact edge-set equality
    lab_states: list[set[tuple[int, int]]] = [edges]
    cur = edges
    labeled_period = 0
    labeled_transient = -1
    for step in range(1, max_steps + 1):
        cur = con(cur)
        if cur == edges:
            labeled_period = step
            labeled_transient = step - 1  # states before return all distinct if first hit
            # actually transient = first return time - period = step - step = 0 only if pure cycle
            # For functional graphs: first time we see a repeat, period = step - index_of_first_occurrence
            # Here we only check return to start; if there was a shorter cycle not containing start, miss.
            # Full Floyd/Brent below for safety.
            break
        lab_states.append(cur)

    # Full Brent cycle detection on labeled edge-sets (handles transient into cycle)
    labeled_period, labeled_transient, cycle_start_state = _brent_labeled(edges, max_steps)

    # quotient: exact isomorphism against all prior states
    q_states: list[set[tuple[int, int]]] = [edges]
    q_period = 0
    q_transient = -1
    cur = edges
    for step in range(1, max_steps + 1):
        cur = con(cur)
        hit = None
        for i, s in enumerate(q_states):
            if s == cur or nx.is_isomorphic(to_nx(s), to_nx(cur)):
                hit = i
                break
        if hit is not None:
            q_period = step - hit
            q_transient = hit
            break
        q_states.append(cur)

    return {
        "labeled_period": labeled_period,
        "labeled_transient": labeled_transient,
        "quotient_period": q_period,
        "quotient_transient": q_transient,
        "cycle_labeled_states": _labeled_cycle(edges, labeled_period, labeled_transient)
        if labeled_period
        else [],
    }


def _brent_labeled(
    edges: set[tuple[int, int]], max_steps: int
) -> tuple[int, int, set[tuple[int, int]]]:
    """Brent's algorithm: return (period, transient, first cycle state) for labeled map."""
    power = lam = 1
    tortoise = edges
    hare = con(edges)
    while tortoise != hare:
        if power == lam:
            tortoise = hare
            power *= 2
            lam = 0
        hare = con(hare)
        lam += 1
        if lam > max_steps:
            return 0, -1, edges
    # find mu (transient)
    tortoise = edges
    hare = edges
    for _ in range(lam):
        hare = con(hare)
    mu = 0
    while tortoise != hare:
        tortoise = con(tortoise)
        hare = con(hare)
        mu += 1
        if mu > max_steps:
            return 0, -1, edges
    # cycle start state
    cyc = edges
    for _ in range(mu):
        cyc = con(cyc)
    return lam, mu, cyc


def _labeled_cycle(
    start: set[tuple[int, int]], period: int, transient: int
) -> list[set[tuple[int, int]]]:
    cur = start
    for _ in range(transient):
        cur = con(cur)
    out = [cur]
    for _ in range(period - 1):
        cur = con(cur)
        out.append(cur)
    return out


def main() -> None:
    rng = random.Random(SEED)
    h_violations = []
    nonmodel_fixed = []
    period_mismatch = []
    labeled_period_hist: Counter[int] = Counter()
    quotient_period_hist: Counter[int] = Counter()
    transient_hist: Counter[int] = Counter()
    fixed = 0
    samples_ok = 0

    for t in range(SAMPLES):
        g0 = random_graph(rng)
        info = iterate_orbit(g0)
        qp, lp = info["quotient_period"], info["labeled_period"]
        if qp <= 0 or lp <= 0:
            transient_hist["no_cycle"] += 1
            continue
        samples_ok += 1
        cycle_states = info["cycle_labeled_states"]
        # H: every quotient cycle is a fixed point => quotient period == 1
        if qp > 1:
            sigs = {signature(e) for e in cycle_states}
            h_violations.append(
                {"quotient_period": qp, "labeled_period": lp,
                 "sigs": [list(s) for s in sigs], "t": t}
            )
        else:
            fixed += 1
            sig = signature(cycle_states[0])
            if not is_model_sig(sig):
                nonmodel_fixed.append({"sig": list(sig), "t": t})
            pred = predicted_period(sig)
            # labeled orbit in a fixed class should have length = predicted period
            # (all states in class, orbit length = per(G) under Host-Set)
            # For a single sample start, labeled_period divides pred; full class orbit = pred.
            # We only assert: lp divides pred, and if start is in the class, lp | pred.
            if pred % lp != 0:
                period_mismatch.append(
                    {"sig": list(sig), "pred": pred, "labeled_period": lp, "t": t}
                )
        labeled_period_hist[lp] += 1
        quotient_period_hist[qp] += 1
        transient_hist[info["labeled_transient"]] += 1

    report = {
        "n": N,
        "samples_requested": SAMPLES,
        "samples_with_cycle": samples_ok,
        "seed": SEED,
        "quotient_period_histogram": {
            str(k): v for k, v in sorted(quotient_period_hist.items())
        },
        "labeled_period_histogram": {
            str(k): v for k, v in sorted(labeled_period_hist.items())
        },
        "labeled_transient_histogram": {
            str(k): v for k, v in sorted(transient_hist.items())
        },
        "quotient_fixed_seen": fixed,
        "h_violations_quotient_period_gt1": len(h_violations),
        "nonmodel_fixed": len(nonmodel_fixed),
        "labeled_period_not_dividing_pred": len(period_mismatch),
        "h_violations_detail": h_violations[:10],
        "nonmodel_fixed_detail": nonmodel_fixed[:10],
        "period_mismatch_detail": period_mismatch[:10],
        "note": "random labeled sample; H => quotient period 1; labeled period | pred; not a proof of H",
    }
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in (
        "samples_with_cycle", "quotient_period_histogram",
        "h_violations_quotient_period_gt1", "nonmodel_fixed",
        "labeled_period_not_dividing_pred", "quotient_fixed_seen",
    )}, indent=2))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
