# Evidence

## Experiments

- experiments/exp004_graph_common_neighbor.py (+ exp004_results.json)
  Original run, n = 2..6, three map variants. Attractor counts for
  con (ge1): 1, 2, 6, 23, 89 — reproduced exactly by exp012.
  NOTE: exp004's basin and max_transient fields are unreliable
  (a coloring bug skips depth assignment for paths merging into
  already-colored nodes — same bug family as exp009, fixed later).
  Attractor COUNTS in exp004 are correct.

- experiments/exp012_graph_ge1_n7.py (+ exp012_results.json)
  Correct re-implementation (in-depth peel + root/depth in reverse
  topological order), Gray-code incremental adjacency, n = 2..7,
  all three variants. Correct basin and max_transient values.

## Cross-validation

- exp012 attractor counts for n = 2..6 match exp004 exactly for all
  three variants.
- exp012 mono-variant counts = Bell numbers B_2..B_7 = 2, 5, 15, 52,
  203, 877 — provable a priori (cluster-graph bijection), so the
  enumeration machinery is certified correct independently of the
  con-dynamics results.

## Concrete cycle data (n = 7, ge1 map)

- Attractor census: 205 fixed points, 126 two-cycles, 120 three-cycles.
- Example 3-cycle (edge lists), all three graphs are Hamiltonian C_7:

      (05,06,14,16,23,25,34)
      (01,02,13,24,35,46,56)
      (03,04,12,15,26,36,45)

  Direct con-iteration on these three graphs returns to the first in
  exactly 3 steps (verified by hand recomputation).

## Scale

- n = 7: 2^21 = 2,097,152 graphs, all classified exhaustively.
- Total states classified across n = 2..7, all variants: ~4.3 million
  graph iterations.

## Extensions (2026-10-05 / 2026-12-06)

- exp013 (unlabeled_audit_n8.md): n = 8 quotient + phase-2 labeled.
  Labeled attractors 871/672/960 = 2503. Cycles still <= 3.
- exp015 + exp015b (2026-12-06): n = 9 quotient (274,668 classes,
  A000088 PASS) + phase-2 labeled (46,068 graphs in fixed classes).
  Labeled attractors 3876/4536/11040 = **19452**. Cycles still <= 3.
  Period sources at n = 9: C9 and C7∐2K1 give period 3; three C5-based
  classes give period 2; 15 clique/C3/empty classes give period 1.
- **Exhaustive n <= 9: no cycle of length > 3.** [Fact]
- **C_11 counterexample (2026-12-06): standard labeled cycle on 11
  vertices has period 5.** [Fact] Full 5-state orbit with per-step
  definition check: `c11_period5_witness.json`. Formula cross-check:
  2^5 = -1 (mod 11). Therefore "cycles <= 3 for all n" is FALSE.
  Other members of the same family: C_15 p=4, C_13 p=6, C_19 p=9.
- Distinction: exhaustive n <= 9 vs counterexample at n = 11 are
  separate facts. The n <= 9 tables above remain valid as finite
  theorems; the general bound does not hold.

## Extensions (2026-12-07)

- exp017 (geng + bliss, C++): n = 10 quotient over all 12,005,168
  unlabeled classes (A000088 PASS). All 28 attractors fixed,
  max transient 4. Masks cached: `experiments/cache/n10_masks.bin`.
  Cross-check: n = 9 quotient matches exp015 (attr=20, all fixed).
- exp018 (C++ phase-2): labeled dynamics inside fixed classes.
  - n = 9 gate vs exp015: PASS (46,068 graphs, 19,452 attractors,
    {1:3876, 2:4536, 3:11040}, maxp=3, gt3=0).
  - n = 10: 376,372 labeled graphs in 28 fixed classes.
    Attractors 18,820 / 34,776 / 96,000 = **149,596**.
    Max period 3, no cycle > 3, no transients within classes.
- **Exhaustive n <= 10: no cycle of length > 3.** [Fact]
- Labeled attractor sequence n = 2..10:
  **1, 2, 6, 23, 89, 451, 2503, 19452, 149596**.
- Quotient attractor sequence n = 2..10:
  **1, 2, 3, 5, 7, 10, 14, 20, 28** (all fixed points).

## Formal proof + Euler product (2026-12-07)

- proof.md rewritten: Theorem 1 (Host-Set/Orbit-Stabilizer), Lemma 2
  (disjoint-union preservation + bipartite exclusion), Theorem 3
  (connected fixed classification — partial, T3(c) open), Corollary 4
  (Euler product for Q(n)), Corollary 5 (labeled L(n) cycle splits).
- Euler product verified independently: F coeffs Q(0..11) =
  1,1,1,2,3,5,7,10,14,20,28,38. Q_model(11) = 38.
- Orbit-Stabilizer splits re-checked exact integers:
  n=9 3-cycles 6720+4320=11040; n=10 67200+14400+14400=96000.
- Step-doubling periods: p(5)=2,p(7)=3,p(9)=3,p(11)=5,p(13)=6.
- Model count (multiset with isomorphism correction for repeated
  parts): matches Q(n) for n=2..10 (ALL MATCH).
- Literature: Sonntag-Teichert 2012 / SBPO 2012 — con preserves
  disjoint unions; odd cycles fixed; eventual K_n iff connected
  non-bipartite non-odd-cycle. Full-text condition check pending.
