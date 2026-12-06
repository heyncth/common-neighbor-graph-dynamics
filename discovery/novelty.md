# Novelty check

## Searches performed (2026-10-04)

- OEIS:
  - "1,2,6,23,89,451" -> null (no match).
  - "1,2,6,23,89" -> only coincidental unrelated hits (A190910,
    A228392, ...).
  - "2,5,15,52,203,877" -> Bell numbers and neighbors (expected —
    this variant IS Bell, human-provable, so not novel itself;
    recorded as validation).
  - "451 1612 877", "203 877 1612 451" -> null.
  - "127 1612" -> unrelated.
- Web:
  - "iterated common neighbor graph dynamical system all labeled
    graphs fixed point attractor" -> no hits on this dynamics.
    Neighbors: graph dynamical systems literature (Gadouleau-Richard
    simple dynamics, GDS stability) — different setup (vertex-state
    systems, not iteration of a graph-to-graph map on the state
    space of all graphs).
  - "common neighborhood graph iterated con(G) fixed point iteration
    convergence period cycle" -> only classical fixed-point iteration
    papers; no con(G)-dynamics work.
  - "common neighbour graph repeated application eventually period
    at most 3 labeled graphs enumeration" -> nothing.

## What is known vs new

KNOWN (must credit):
- The single-step map con(G) ("common neighborhood graph",
  congraph): studied for specific graph classes, Hamiltonicity and
  clique bounds (paper located on ScienceDirect, "On the common
  neighborhood graphs"). Our step-1 map is this existing object.
- P3-free = disjoint union of cliques = Bell count (classical).

APPARENTLY NOVEL:
- The ITERATION of con over the space of all labeled graphs:
  attractor counts 1, 2, 6, 23, 89, 451, 2503, 19452, 149596
  (n = 2..10, host-set phase-2); cycles of length <= 3 for n <= 10
  (general bound FALSE — C_11 period 5); max transient <= 4 for n <= 10.
- Quotient fixed-class counts Q(n) = 1, 2, 3, 5, 7, 10, 14, 20, 28
  (n = 2..10) with Euler-product model (open lemma T3(c)).
- The exact-one-common-neighbor variant counts 1, 2, 5, 17, 127, 1612.
- The circulant step-doubling mechanism explaining the 3-cycle at n = 7
  (order of 2 mod 7) and C_11 period 5.

NOVELTY RISK (honest flag):
- Complement-graph iteration is known to have period <= 3 on
  connected graphs — a period-bound phenomenon of a different but
  thematically similar map. If literature exists connecting
  con-iteration to complement iteration, the period bound could be
  known-by-transfer. No such link found in searches; flagged.

Assessment: APPARENTLY NOVEL (as of 2026-12-07). OEIS submission
candidates ready: L(n) = 1, 2, 6, 23, 89, 451, 2503, 19452, 149596
and Q(n) = 1, 2, 3, 5, 7, 10, 14, 20, 28 (9 terms each; not on OEIS
as of 2026-12-07; cross-reference each other).
