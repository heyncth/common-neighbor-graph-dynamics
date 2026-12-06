# congraph-cycles

Reproducible source package for discovery **000003 — iteration of the
common-neighborhood graph** `con(G)` on labeled simple graphs.

**Claim (computer-verified n = 2..10).**

| n | labeled attractors `L(n)` | quotient attractors `Q(n)` | labeled cycle census (1 / 2 / 3) | max period |
|---|---------------------------|----------------------------|----------------------------------|------------|
| 2 | 1 | 1 | 1 / – / – | 1 |
| 3 | 2 | 2 | 2 / – / – | 1 |
| 4 | 6 | 3 | 6 / – / – | 1 |
| 5 | 23 | 5 | 17 / 6 / – | 2 |
| 6 | 89 | 7 | 53 / 36 / – | 2 |
| 7 | 451 | 10 | 205 / 126 / 120 | 3 |
| 8 | 2,503 | 14 | 871 / 672 / 960 | 3 |
| 9 | 19,452 | 20 | 3,876 / 4,536 / 11,040 | 3 |
| 10 | 149,596 | 28 | 18,820 / 34,776 / 96,000 | 3 |

- **`L(n)`** = number of attractor cycles of `con` on the `2^{n(n-1)/2}` labeled graphs.
- **`Q(n)`** = number of isomorphism classes fixed by `con` (all quotient orbits end at fixed points for n ≤ 10).
- General bound “cycles ≤ 3” is **FALSE** (witness: `C_11` has labeled period 5).
- `con(G₁ ⊔ G₂) ≅ con(G₁) ⊔ con(G₂)`; connected fixed points conjectured = `K_m` and odd `C_b`.

Author: Nguyễn Công Thuận Huy (Lớp 10/2, THCS & THPT Nguyễn Khuyến, Đà Nẵng).
Contact: `nguyencongthuanhuy@gmail.com`.

## Layout

```
congraph-cycles/
├── README.md                 # this file
├── SHA256SUMS                # hashes of all payload files
├── discovery/                # snapshot of discoveries/000003-congraph-iteration
│   ├── status.json
│   ├── proof.md              # Theorem 1 / Lemma 2 / T3 / Euler product
│   ├── evidence.md
│   ├── conjecture.md
│   ├── counterexamples.md
│   └── novelty.md
├── docs/
│   ├── doc_errata.md         # stale text to fix in math-discovery before PDF/OEIS
│   ├── oeis_draft_Qn_A397785.txt   # OEIS draft for A397785 = Q(n)
│   ├── oeis_draft_Ln.txt           # OEIS draft for A399891 = L(n)
│   ├── summary_n2_n10.tex
│   └── summary_n2_n10.pdf
├── results/                  # VERIFIED outputs (do not edit)
│   ├── exp012_labeled_n2_to_n7.json
│   ├── exp013_results_n8.json
│   ├── exp015_results_n9.json
│   ├── exp015b_class_periods_n9.json
│   ├── exp017_cpp_results.json
│   ├── exp017_fixed_masks_n9.txt
│   ├── exp017_fixed_masks_n10.txt
│   ├── exp018_phase2_n9.json
│   ├── exp018_phase2_n10.json
│   ├── exp019_structure_n10.json
│   └── c11_period5_witness.json
├── scripts/
│   └── crosscheck_orbit_euler.py   # Phase-1 gate (run this first)
├── src/                      # core experiment sources
│   ├── exp013_unlabeled_con_dynamics.py   # quotient + machinery (igraph BLISS)
│   ├── exp015_unlabeled_n9.py
│   ├── exp015b_class_periods_n9.py
│   ├── exp017_geng_dyn.cpp                # C++ quotient n≤10 (geng + bliss)
│   ├── exp018_phase2.cpp                  # C++ labeled phase-2 inside fixed classes
│   ├── exp019_model_count.py              # Euler-product / model multiset count
│   └── exp019_structure_n10.py            # structure census of 28 fixed classes
└── tools/
    ├── build_exp017.bat
    └── build_exp018.bat
```

Not vendored here (large / regenerable):

| Artifact | Where | Size | Needed for |
|----------|-------|------|------------|
| BLISS 0.77 sources | `math-discovery/vendor/bliss-0.77` | ~6 MB | rebuild exp017 |
| `geng` graph6 lists `g6/n{N}.g6` | `math-discovery/experiments/g6/` | n=10: 132 MB | cold start exp017 (or use masks cache) |
| masks/dyn cache | `math-discovery/experiments/cache/` | n=10 masks: 96 MB | warm start exp017 |

Python deps: `igraph`, `networkx` (exp013/015). C++: MSVC C++17 + BLISS static lib (exp017); exp018 is dependency-free C++17.

## Quick verify (Phase-1 gate)

```bash
python scripts/crosscheck_orbit_euler.py
# expect: ALL CROSSCHECKS PASS
```

Checks:

1. **Euler product** `F(x)=∏(1-x^m)^{-a_m}` (`a₂=0`, `a_m=2` odd m≥5, else 1) reproduces `Q(2..10)` and gives `Q_model(11)=38`.
2. **Orbit–Stabilizer host-set identity** `∑_k k·A_k(n) = ∑_classes n!/|Aut|` for n=7..10.
3. **Per-class** `class_size = n!/|Aut|`, `n_attractors = class_size/period` (n=9 exp015b, n=10 exp019).
4. **Cycle census** fixed/2/3 for n=7..10 matches `status.json`.
5. **A000088** states for n=8,9,10 match OEIS.

## Reproduce quotient (exp017) — expensive cold

Requires BLISS + `geng` graph6 inputs (or an existing masks cache).

```bat
:: from math-discovery root, after vcvars64
tools\build_exp017.bat
experiments\exp017_geng_dyn.exe
```

Warm path: if `experiments/cache/n{N}_masks.bin` and `n{N}_dyn.json` exist and sizes match A000088, the binary loads cache (`masks(CACHE)` / `dyn(CACHE)`).

## Reproduce labeled phase-2 (exp018)

Input: `results/exp017_fixed_masks_n{N}.txt` (copy into `experiments/` layout expected by the binary, or run from a tree that has `experiments/exp017_fixed_masks_n{N}.txt`).

```bat
tools\build_exp018.bat
:: usage: exp018_phase2 <n> <masks_file>
experiments\exp018_phase2.exe 10 experiments\exp017_fixed_masks_n10.txt
```

Expected: `num_labeled_attractors=149596`, cycle counts `{1:18820,2:34776,3:96000}` (n=10); `{1:3876,2:4536,3:11040}` (n=9).

## Reproduce structure / model (fast)

```bash
python src/exp019_model_count.py      # Q_model matches Q(2..10), Q(11)=38
python src/exp019_structure_n10.py    # 28 fixed classes, sum class sizes = 376372
```

## Sequences (OEIS)

- **[A399891](https://oeis.org/A399891) — L(n), n≥2:** `1, 2, 6, 23, 89, 451, 2503, 19452, 149596` — attractors of iterated `con` on labeled graphs.
- **[A397785](https://oeis.org/A397785) — Q(n), n≥2:** `1, 2, 3, 5, 7, 10, 14, 20, 28` — cycles of `con` on isomorphism classes = unlabeled graphs with `con(G) ≅ G` (Euler product in `discovery/proof.md`).

Official OEIS entries (allocated 2026-12-07): drafts in `docs/oeis_draft_Qn_A397785.txt`, `docs/oeis_draft_Ln.txt`.

## Integrity

```bash
# from package root
sha256sum -c SHA256SUMS
python scripts/crosscheck_orbit_euler.py
```

Original experiment tree (authoritative for audit hashes):  
`D:\Users\Admin\Desktop\ncthRs\math-discovery`  
(`audit/verify_000003_sync.py` → ALL CHECKS PASS).

## Evidence labels

- **[Fact]** numbers in `results/` and crosscheck PASS.
- **[Inference]** Euler product ↔ model for all n, conditional on open lemma T3(c) (non-bipartite rigidity).
- **[Unverified]** no quotient cycle length ≥ 2 for any n; full-text hypotheses of Sonntag–Teichert 2012.
- **[Speculation]** closed form for `L(n)` beyond EGF / Möbius framework in proof.md.
