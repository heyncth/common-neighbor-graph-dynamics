# Counterexample search (7-stage adversarial protocol)

| stage | attack | result |
|-------|--------|--------|
| 1. small n | exact classify n = 2..6 (exp004) | counts 1,2,6,23,89 |
| 2. independent implementation | exp012 Gray-code + peel, n = 2..7 | matches exp004 on shared n; extends to 451 |
| 3. semantic check on map definition | mono-variant fixed points computed = Bell numbers, proven independently (cluster graphs) | machinery certified |
| 4. concrete witness | hand-recomputed con-iteration of a 3-cycles' graphs at n = 7 | returns in exactly 3 steps |
| 5. larger n | n = 7 full (2^21 states) | cycles <= 3, transient <= 4 hold |
| 6. "period > 3 somewhere?" | no cycle of length > 3 in ~4.3M state-iterations | later closed: n<=10 exhaustive via stages 8/9/11 still maxp 3; general bound dies at stage 10 (C_11) |
| 7. triviality | is the map just an obscure repackaging of graph square/complement? | no: con(G) differs from G^2 (excludes adjacent pairs with no shared neighbor, includes them when shared) and from complement iteration; but see relation note below |
| 8. n = 8 exhaustive (exp013) | quotient + phase-2 labeled host-set sweep | still max period 3; no cycle > 3 |
| 9. n = 9 exhaustive (exp015) | quotient 274668 classes + phase-2 labeled 46068 graphs | still max period 3; no cycle > 3 |
| 10. circulant C_n, n odd | iterate con on standard cycle labeling for n = 3..31 | **COUNTEREXAMPLE: C_11 has period 5**; also C_15 p=4, C_13 p=6, C_19 p=9 |
| 11. n = 10 exhaustive (exp017/exp018) | quotient 12005168 classes + phase-2 labeled 376372 graphs | still max period 3; no cycle > 3; 28 quotient fixed, 149596 labeled attractors |

## COUNTEREXAMPLE (2026-12-06): period <= 3 is FALSE

**Witness:** standard labeled cycle C_11 on vertices {0..10}.
Full 5-state orbit + per-step verification: `c11_period5_witness.json`
(same directory). Masks (edge-bitmask, pairs in lex order):

    step 0: 23117249288603137   = edges of C_11 (i,i+1 mod 11)
    step 1: 10205701558503682
    step 2: 290418210185288
    step 3: 2397004674240644
    step 4: 18423287431216
    step 5: back to step 0  (con^5 = id on this orbit)

Verification performed:
- All 5 masks pairwise distinct.
- Each transition recomputed from the definition (edge iff >=1 common
  neighbor, replace rule): `steps_verified: true` in the witness JSON.
- Formula cross-check: period = smallest k >= 1 with 2^k = ±1 (mod 11);
  2^5 = 32 = -1 (mod 11) => k = 5. Matches measured period.

**What dies:** the conjecture "every attractor cycle of con has length
<= 3" (all n). Survives as a finite statement for n <= 10 only
(exp004/012/013/015/017/018 exhaustive).

**What survives:**
- Host-set theorem (labeled cycle lies inside a quotient fixed class):
  C_11 class is quotient-fixed (con(C_11) ~= C_11) yet labeled period 5
  => **quotient fixed does NOT imply labeled fixed**.
- Circulant step-doubling mechanism: now the SOURCE of the
  counterexample, not just an explanation of short cycles.
- Mono/Bell certificate: unaffected.

**Scope warning (do not overclaim):** period formula
ord_{(Z/nZ)*/{±1}}(2) is proved only for the C_n family (distance set
{+/-1} and its images under doubling). It is NOT a formula for the
period of an arbitrary graph or arbitrary circulant.

Adversarial hypotheses considered and killed:

- "exp004 counts might be wrong." Killed by exact match with the
  independent exp012 implementation plus the Bell certificate.
- "basin/max_transient values might contradict the tables."
  exp004's transient field WAS buggy; exp012 recomputed them with
  the corrected peel algorithm; attractor counts were never affected
  (path-coloring sets cycle representatives regardless of depth).
- "Maybe observed short cycles are an artifact of labeled-graph
  redundancy." Cycle lengths are property of the functional graph
  itself, unaffected by isomorphism-reductions; labeled counts
  inflate attractor COUNTS but not cycle lengths.
- Known-result trap: complement-graph iteration has period <= 3
  (noted in research_state). Is con(G) secretly complement-related?
  con(G) = pairs with a common neighbor = not a complement of a
  simple local operation on G; no reduction found. If a connection
  exists it would explain the <= 3 bound — flagged as open risk for
  novelty (recorded in novelty.md).

Known/harmless degenerate cases:

- n = 2: con(G) = empty graph always (no vertex pairs can share a
  neighbor on 2 vertices with the pair itself excluded) — fixed point
  count 1 trivially.
- Empty graph and graphs with no P3 of length 2 paths behave trivially.
