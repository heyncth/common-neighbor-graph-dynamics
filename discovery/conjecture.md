# Conjecture / computational theorem: iterated common-neighborhood graph con(G)

> **STATUS UPDATE 2026-12-06:** the cycle-length bound in observation 1
> is **FALSE in general**. Exhaustive search still finds only cycles of
> length <= 3 for n <= 10 (exp013, exp015, exp017, exp018), but the
> standard labeled cycle C_11 has period 5 under con (witness:
> `c11_period5_witness.json`, details: `counterexamples.md`
> §COUNTEREXAMPLE). The bound survives only as the finite statement
> for n <= 10. The circulant mechanism below is correct and is exactly
> what produces the C_11 period-5 orbit. Original text kept unchanged
> for history.

For a labeled graph G on vertex set {0..n-1}, define

    con(G):  {u,v} is an edge of con(G)  iff  u and v have at least
             common neighbor in G  (adjacency in G irrelevant).

con(G) is the "common neighborhood graph" — the single-step map is
known (literature: "On the common neighborhood graphs", Proc. Third
Malaysian Conference in Statistics / related Sciencedirect article).
We study its DYNAMICS: iterate con on ALL labeled graphs on n
vertices and classify the functional graph.

**Theorem (exhaustive computation, n = 2..10 — see proof.md).**

| n | 2^E states | attractors of con | cycle lengths present | max transient |
|---|-----------|-------------------|----------------------|---------------|
| 2 | 2 | 1 | {1} | 1 |
| 3 | 8 | 2 | {1} | 2 |
| 4 | 64 | 6 | {1} | 2 |
| 5 | 1024 | 23 | {1,2} | 3 |
| 6 | 32768 | 89 | {1,2} | 3 |
| 7 | 2097152 | 451 | {1,2,3} | 4 |
| 8 | 268435456 | 2503 | {1,2,3} | 4 |
| 9 | 68719476736 | 19452 | {1,2,3} | 4 |
| 10 | 35184372088832 | 149596 | {1,2,3} | 4 |

(n = 8..10 via host-set phase-2: exp013, exp015, exp017, exp018.)

Sequence (n >= 2):  **1, 2, 6, 23, 89, 451, 2503, 19452, 149596**
(n = 2..10) — not in OEIS.

Quotient sequence Q(n) (n = 2..10): **1, 2, 3, 5, 7, 10, 14, 20, 28**
(all quotient orbits fixed for n <= 10; Euler product for Q in
`proof.md` Corollary 4; model predicts Q(11) = 38).

Three structural observations:

1. **Extremely fast convergence.** Every orbit reaches its attractor
   in at most 4 steps for n <= 10 (max transient = 4 at n = 7..10),
   and every cycle has length <= 3 **for n <= 10 only**. General
   bound FALSE: C_11 has labeled period 5 (see `counterexamples.md`).
   Point to Euler product / model: `proof.md` Corollary 4
   (F(x) = prod (1-x^m)^{-a_m}) and open lemma T3(c).
2. **Exact-one-common-neighbor variant** (edge iff exactly 1 common
   neighbor): attractor counts n = 2..7 = **1, 2, 5, 17, 127, 1612**,
   max transient 16, cycles again of length <= 3.
3. **Monotone variant** (edges only ever added when a common neighbor
   appears — con(G) unioned into G): attractor counts = **2, 5, 15,
   52, 203, 877 for n = 2..7, which are the Bell numbers B_2..B_7
   exactly.** Human proof: fixed points are exactly the graphs with
   con(G) subset of G, i.e. graphs with no induced P3, i.e. disjoint
   unions of cliques = cluster graphs, in bijection with set
   partitions of [n]. This Bell match is an independent correctness
   certificate for the enumeration code.

**Mechanism behind the 3-cycle at n = 7 (human explanation).**
The three graphs in the shortest 3-cycle are all Hamiltonian cycle
graphs C_7. On a circulant graph with distance set {+/- d} iteration
of con sends {+/- d} to {+/- 2d} (two-step paths double the step).
Hence the orbit of C_7 goes C_7(step 1) -> step 2 -> step 4 -> step
8 = 1: period 3 = multiplicative order of 2 mod 7. Similarly 2-cycles
appear at n = 5, 6 and should be governed by the same doubling rule
on circulant distance sets.
