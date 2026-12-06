# Doc errata — items to fix in math-discovery before PDF / OEIS

Phase-1 audit (2026-12-07). Severity: **[must-fix]** blocks release,
**[should-fix]** wrong or stale, **[note]** historical, keep or annotate.

Source of truth for numbers: `results/exp017_cpp_results.json`,
`results/exp018_phase2_n{9,10}.json`, `results/exp015b_class_periods_n9.json`,
`discovery/status.json` (post-2026-12-07 sync).

## must-fix (still wrong / missing in some docs)

| # | File | Problem | Fix |
|---|------|---------|-----|
| 1 | `discoveries/.../conjecture.md` L24–34 | Table labeled **"n = 2..7"** only; no n=8,9,10 rows. Sequence line already has 9 terms but table stops at 7. | Extend table to n=10: attractors `451, 2503, 19452, 149596`; cycle sets `{1,2,3}` for n≥7 (n≤10 only); maxt 4. Mark header `n = 2..10`. |
| 2 | `discoveries/.../conjecture.md` L40–42 | "max transient = 4 at n = 7" + "every cycle has length <= 3" as open observation without n=8..10 scope. | Scope: maxt=4 for n≤10 (exp013/015/017); cycles≤3 **only n≤10**; general bound FALSE (C_11 p=5). |
| 3 | `research_state.md` L72 | `discoveries/000003-congraph-iteration: COMPUTER-VERIFIED n<=7` | → `n<=10 (labeled host-set phase-2; quotient exp017)`. |
| 4 | `research_state.md` L80, L103–104 | Still frames n=8 as next step ("n=8 with BLISS…", "DISC 000003 deepening: n=8 term…"). | Mark n=8,9,10 **done** (exp013/015/017/018). Next open: n=11 model check / OEIS / T3(c). |
| 5 | `discoveries/.../novelty.md` L52 | "candidate for 1, 2, 6, 23, 89, 451 **if n = 8 term obtainable**" | n=8..10 obtained. Update ladder wording to 9-term L(n) + 9-term Q(n). |
| 6 | `discoveries/.../status.json` → add | No `n8_quotient` block (n=10 has one; n=9 covered via exp015 counts). | Add `n8_quotient: {states: 12346, fixed_classes: 14, max_transient: 4, all_fixed: true}` from exp013. Optional `n9_quotient: {states: 274668, fixed_classes: 20, ...}`. |

## should-fix (stale but not false enough to block)

| # | File | Problem | Fix |
|---|------|---------|-----|
| 7 | `counterexamples.md` stage 6 | "hypothesis survives n <= 7 only; n = 8 open (documented)" | Stale: stages 8–11 already supersede. Rewrite stage 6 result → "later closed at n≤10; see stages 8–11". |
| 8 | `discoveries/.../proof.md` (root copy vs package) | Live proof.md is current; package snapshot must stay in lockstep after any edit. | After any proof.md edit: re-copy to `congraph-cycles/discovery/`, re-run SHA256. |
| 9 | `evidence.md` / `counterexamples.md` vs `proof.md` | evidence has Euler product block; conjecture.md does **not** mention Q(n) Euler product or model. | Add 5-line pointer: model + `F(x)` + `Q(11)=38` + open lemma T3(c). |
| 10 | Root `README.md` "Reproducing" | Mentions exp scripts generally; no 000003 n=10 / bliss / geng path. | Point to `congraph-cycles/README.md` for DISC 000003 reproduction. |

## already correct (do not re-break)

| Item | Status |
|------|--------|
| `1.7 million` → `274,668` for A000088(9) | **Fixed** in proof.md (verify asserts `274,668` present, `1.7 million` absent). |
| L(n) 9 terms in status / conjecture / evidence | Present: `1, 2, 6, 23, 89, 451, 2503, 19452, 149596`. |
| Q(n) 9 terms in status | Present: `1, 2, 3, 5, 7, 10, 14, 20, 28`. |
| exp017/exp018 JSON | Untouched; hashes in `math-discovery/audit/state_hashes_20261207.txt`. |
| `audit/verify_000003_sync.py` | ALL CHECKS PASS as of Phase-1 start. |

## Explicit non-goals this phase

- Do **not** edit `exp017_cpp_results.json`, `exp018_phase2_n*.json`, `exp015b_*.json`, fixed-mask `.txt`.
- Do **not** claim n≥11 exhaustive (A000088(11) ≈ 1.02e9 — model only).
- Do **not** submit OEIS until errata #1–5 applied and Phase-2 PDF outline approved.

## Suggested fix order

1. conjecture.md table + scope (#1, #2, #9)
2. status.json n8/n9 quotient blocks (#6)
3. research_state.md + novelty.md (#3–#5)
4. counterexamples stage-6 annotate (#7)
5. Re-run `audit/verify_000003_sync.py` + refresh hashes + re-copy package `discovery/`
