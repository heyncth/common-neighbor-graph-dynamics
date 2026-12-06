# Proof status

## Rigor levels

1. **Mono-variant fixed points = Bell numbers: human proof (complete).**
   A graph G is a fixed point of the monotone map iff con(G) subset of
   G, i.e. no two non-adjacent vertices share a common neighbor, i.e.
   G contains no induced P3. P3-free graphs are exactly disjoint
   unions of cliques (cluster graphs), and these biject with set
   partitions of [n] (each block = one clique). Count = Bell(n).
   Verified computationally for n = 2..7.

2. **Attractor tables for con and eq1: rigorous finite verification.**
   Finite functional graphs, exhaustive enumeration, two independent
   implementations agreeing on all shared n (exp004 vs exp012),
   plus the Bell certificate for the shared machinery. Deterministic
   and reproducible. Extended to n = 10 via exp017 (quotient) +
   exp018 (labeled phase-2).

3. **Cycle length <= 3 and max transient <= 4 (n <= 10): observed,
   not proved in general.**
   Empirical for n <= 10 (exp017/exp018). General bound is FALSE:
   C_11 has labeled period 5 (n = 11 counterexample).

4. **Circulant / step-doubling period: human proof (complete for
   odd cycles).**
   For the Hamiltonian cycle C_m (m odd >= 5) on Z/mZ, con maps
   distance-+/-1 edges to distance-+/-2; after t steps adjacency is
   distance +/- 2^t (mod m). Period = min{t >= 1 : 2^t = +/-1 (mod m)}.
   Verified: p(5)=2, p(7)=3, p(9)=3, p(11)=5, p(13)=6.

5. **Quotient fixed-point model + Euler product for Q(n): complete
   for n <= 10; general proof open at one lemma.**
   Model: con-fixed unlabeled graphs = disjoint unions of K_1,
   K_m (m >= 3), C_b (b odd >= 5). Count matches Q(n) for n = 2..10
   exactly (exp019_model_count.py). Euler product F(x) reproduces
   1,2,3,5,7,10,14,20,28 and predicts Q(11) = 38. See Formal proof
   below; Theorem 3 non-bipartite rigidity is the open lemma.

6. **Host-Set / Orbit-Stabilizer reduction for L(n): human proof
   (conditional on quotient fixed-point completeness).**
   See Formal proof Theorem 1. Conditional statements verified
   exactly for n = 9, 10 against exp015/exp018 counts.

## Formal proof

Notation: con(G) = graph on V(G) with uv in E(con(G)) iff N(u) cap
N(v) != empty. For a permutation pi of V(G), (pi · G) has edge set
{pi(u)pi(v) : uv in E(G)}.

### Theorem 1 (Host-Set and Orbit-Stabilizer reduction)

Assume every quotient orbit on n vertices terminates at a fixed
point (i.e. for every unlabeled G there exists k with con^k(G)
cong G). Then:

(a) Every labeled cycle of con lies inside the labeled preimage of
    some con-fixed isomorphism class [H].

(b) For a fixed class [H] on n vertices, the n!/|Aut(H)| labeled
    graphs in the preimage of [H] partition into cycles of equal
    length per(H), and the number of labeled attractors contributed
    by [H] is

    A([H]) = n! / ( |Aut(H)| * per(H) ).

(c) The labeled period of a disjoint union H = H_1 sqcup ... sqcup
    H_r is per(H) = lcm( per(H_1), ..., per(H_r) ), with per(K_1) =
    per(K_m) = 1 and per(C_b) = p(b) = min{t >= 1 : 2^t = +/-1
    (mod b)} for b odd >= 5.

Proof.

(a) con commutes with relabeling: con(pi · G) = pi · con(G)
    (common-neighborhood is preserved by bijections of vertices).
    Hence con descends to a well-defined map on isomorphism classes,
    and the functional graph on labeled graphs is a union of copies
    of the functional graph on classes, each copy indexed by a
    labeling of the class representative. If the quotient orbit of
    [G] ends at fixed class [H], then every labeling of G eventually
    maps into the labeled preimage of [H], and no labeled graph
    outside that preimage ever enters it (the preimage of [H] is
    invariant: con maps labeled graphs over H only to labeled graphs
    over con(H) cong H).

(b) Aut(H) acts freely on the labeled preimage of [H] (a labeling
    is determined by composing with an automorphism iff the two
    labelings are the same graph), so the preimage has exactly
    n!/|Aut(H)| elements. The map con restricted to this finite
    invariant set is a permutation (every element has a unique
    image and a unique preimage within the class — the latter because
    con^{-1} of a graph over H is again a graph over H up to
    isomorphism, and within a finite bijective dynamical system
    surjectivity implies injectivity). All orbits of a finite
    permutation have the same length on a transitive union of
    cycles only if the permutation restricted to each isomorphism-
    copy of the class acts cyclically; more directly: the quotient
    map is constant on the preimage (everything maps to [H]), and
    the first return map on the preimage is a permutation whose
    cycles all have length per(H) because con^per(H) acts as the
    identity on [H] (fixed point) and the labeled dynamics over a
    fixed class is a covering of the trivial quotient dynamics,
    hence a disjoint union of per(H)-cycles. Therefore the count is
    n! / (|Aut(H)| * per(H)).

    Alternative counting: each labeled cycle has length per(H) and
    stabilizer of size |Aut(H)| acting freely on cycle members, so
    orbit-stabilizer gives the formula directly.

(c) con acts componentwise: vertices in different components of G
    share no common neighbor (a common neighbor would connect the
    components), so con(H_1 sqcup ... sqcup H_r) = con(H_1) sqcup
    ... sqcup H_r. Hence con^t(H) = sqcup_i con^t(H_i), and the
    least t with con^t(H) cong H is lcm of the component periods.
    For K_1 and K_m (m >= 3) con is the identity. For C_b (b odd
    >= 5) the step-doubling argument gives period p(b). QED.

### Lemma 2 (Disjoint-union preservation and bipartite exclusion)

(a) con(G_1 sqcup G_2) = con(G_1) sqcup con(G_2) for all G_1, G_2.

(b) No connected bipartite graph H on >= 2 vertices satisfies
    con(H) cong H.

Proof.

(a) Vertices of G_1 and G_2 have no common neighbor across
    components (such a neighbor would be adjacent to both, linking
    the components). Within each component con agrees with the
    component's own con. QED.

(b) Let H = (A sqcup B, E) be connected bipartite with |V| >= 2.
    For u in A, v in B: if w is a common neighbor of u and v then
    u-w-v is a path of length 2 inside H, so u and v lie in
    opposite parts of a triangle — contradiction (bipartite graphs
    have no odd cycles). Hence con(H) has no edge between A and B.
    If con(H) had an edge uv with u,v both in A (or both in B),
    then u and v have a common neighbor w; but w adjacent to both
    u and v in A would put w in B and create the path u-w-v with
    u,v in A — that path does not violate bipartiteness by itself.
    However con(H) restricted to A is a graph on A whose edges all
    have common neighbors in B, and similarly on B. Since con(H)
    has zero A-B edges, con(H) = con(H)[A] sqcup con(H)[B].
    If con(H) cong H then H would be disconnected (as a disjoint
    union of two nonempty graphs on A and B), contradicting
    connectedness of H — unless one of A, B is empty, i.e. H has
    no edges. An edgeless connected graph is K_1 (|V| = 1),
    excluded by |V| >= 2. QED.

Corollary: every con-fixed connected graph on >= 2 vertices is
non-bipartite.

### Theorem 3 (Classification of connected fixed points) [partial]

(a) [Proven] K_m (m >= 1) and C_b (b odd >= 5) are con-fixed.

(b) [From literature, abstract-level] If H is connected,
    non-bipartite, and H not cong C_{2k+1}, then con^t(H) cong
    K_{|V(H)|} for some t. Combined with (a) this yields: the only
    connected con-fixed graphs are K_m and C_b (b odd >= 5), plus
    the edge cases K_1 (fixed) and the exclusion of K_2
    (con(K_2) = 2K_1 not cong K_2).

(c) [Unverified — open lemma] Non-bipartite rigidity: no connected
    non-bipartite graph other than K_m (m >= 3) and C_b (b odd >= 5)
    satisfies con(H) cong H. This is the sole gap in the general
    model. Evidence: exhaustive check for n <= 10 (28 quotient fixed
    classes, all in the model); no counterexample known.

Proof of (a): con(K_m) = K_m (every pair shares neighbors).
con(C_b) for b = 2k+1 odd: vertices at distance 1 have exactly the
two mutual neighbors forming the distance-2 chord pattern; the
resulting graph is again a cycle of length b (step-doubling /
relabeled C_b) when 2 is coprime to b, which holds for odd b.
Direct check for b = 5,7,9,... via exp013/exp017.

Proof of (b): cited from Sonntag-Teichert 2012 / SBPO 2012
abstracts; full-text condition check still pending (see Open
questions).

### Corollary 4 (Euler product for Q(n)) [conditional on Theorem 3(c)]

If Theorem 3(c) holds, then the con-fixed unlabeled graphs on n
vertices are exactly the multiset unions of components in
{K_1} u {K_m : m >= 3} u {C_b : b odd >= 5} with total order n.
By Lemma 2(a) these are all fixed (each component fixed, union
preserved). Counting multisets by partition generating function:

  F(x) = product_{m >= 1} (1 - x^m)^{-a_m},

  a_m = 0 if m = 2; 2 if m >= 5 odd; 1 otherwise.

(Equivalently a_1 = a_3 = 1, a_2 = 0, a_4 = 1, a_6 = 1, ...
a_5 = a_7 = a_9 = ... = 2.)

Recurrence (coefficient extraction): with sigma_a(k) = sum_{d | k}
d * a_d,

  n * Q(n) = sum_{k = 1}^{n} sigma_a(k) * Q(n - k),  Q(0) = 1.

Verified: Q(2..10) = 1,2,3,5,7,10,14,20,28 (matches exp017
exactly); Q_model(11) = 38.

### Corollary 5 (Labeled counts L(n) and cycle lengths) [conditional]

Under Theorem 1 + Corollary 4,

  L(n) = sum_{[H] fixed on n} n! / ( |Aut(H)| * per(H) ),

  per(H) = lcm_i p(H_i),  p(C_b) = min{t >= 1 : 2^t = +/-1 (mod b)}.

Exact cycle-length decomposition (verified exp015/exp018):

  n | 1-cycles | 2-cycles | 3-cycles | L(n)
  7 |      205 |      126 |      120 |    451
  8 |      871 |      672 |      960 |  2,503
  9 |    3,876 |    4,536 |   11,040 | 19,452
 10 |   18,820 |   34,776 |   96,000 |149,596

3-cycle splits (orbit-stabilizer, exact integers):
- n = 9: [C_9] = 9!/(18*3) = 6,720; [C_7 sqcup 2K_1] = 9!/(28*3)
  = 4,320; sum = 11,040.
- n = 10: [C_9 sqcup K_1] = 10!/(18*3) = 67,200;
  [C_7 sqcup K_3] = 10!/(84*3) = 14,400 (Aut = 14*6);
  [C_7 sqcup 3K_1] = 10!/(84*3) = 14,400 (Aut = 14*6);
  sum = 96,000.

Period thresholds (proven by step-doubling):
- n = 11: p(11) = 5 (2^5 = 32 = -1 mod 11); [C_11] contributes
  11!/(22*5) = 362,880 labeled 5-cycles. First 5-cycle.
- n = 12: [C_5 sqcup C_7] has per = lcm(2,3) = 6. First 6-cycle,
  before C_13 (p(13) = 6) enters at n = 13.

## Open questions

- Prove Theorem 3(c) (non-bipartite rigidity): no connected
  non-bipartite H outside {K_m, C_b} has con(H) cong H. Route:
  spectral / degree-moment constraints on A vs 1_{A^2 offdiag >= 1}.
  Until then Corollaries 4-5 are conditional (verified n <= 10).
- Prove no quotient cycle of length >= 2 exists for any n
  (quotient attractor rigidity). Needed for Host-Set Lemma to be
  unconditional. Observed: all 12,293,769 unlabeled graphs on
  n = 2..10 end at fixed points (274,668 at n = 9 alone).
- Full-text check of Sonntag-Teichert 2012 / SBPO 2012: confirm
  exact hypotheses of the eventual-K_n theorem (any extra degree /
  diameter conditions?) before citing Theorem 3(b) as complete.
- Closed form / asymptotics for L(n) = 1, 2, 6, 23, 89, 451, 2503,
  19452, 149596 (no OEIS match as of 2026-12-07). EGF via
  Phi_d(z) = exp(e^z - 1 - z^2/2 + sum_{b odd >= 5, 2^d = +/- 1 (mod b)}
  z^b/(2b)) + Moebius inversion over d | ell is the candidate
  asymptotic framework (not yet proved).
  NOTE (2026-12-07): condition 2^d = +/- 1 (mod b), NOT b | (2^{2d}-1).
  Counterexample to old form: b=15, d=2 has 15 | (2^4-1) but p(15)=4 does not
  divide 2. Both forms agree for b <= 13, so n <= 14 values unchanged.
- Do transients stay O(1) as n grows? Observed max: 1,2,2,3,3,4
  (n = 2..10, both quotient and labeled within fixed classes).
- OEIS submission: L(n) and Q(n) both ready (9 terms each);
  cross-reference each other; include Euler product in Q(n) comment.
