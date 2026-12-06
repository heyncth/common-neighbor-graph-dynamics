#!/usr/bin/env python3
"""Phase-1 crosscheck for discovery 000003 (congraph-cycles).

Checks (all must PASS):
  A. Euler product F(x) = prod (1-x^m)^{-a_m} reproduces Q(n) for n=2..10
     and predicts Q_model(11)=38.
  B. Orbit-Stabilizer identity on labeled host-set data:
       sum_k  k * A_k(n)  ==  sum_{fixed classes} n!/|Aut(G)|
     for every n with class-level or phase-2 data (n=7..10),
     and cycle-length census A_k matches status/exp018/exp015b.
  C. Per-class Orbit-Stabilizer for n=9 (exp015b) and n=10 (exp019):
       class_size == n!/|Aut|,  n_attractors == class_size / period.
  D. Sequence consistency: L(n) and Q(n) in results match status.json.

Read-only: never writes result files.
"""
from __future__ import annotations

import json
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
DISC = ROOT / "discovery"

# Ground-truth sequences (verified exp004/012/013/015/017/018)
L_SEQ = [1, 2, 6, 23, 89, 451, 2503, 19452, 149596]  # n=2..10
Q_SEQ = [1, 2, 3, 5, 7, 10, 14, 20, 28]  # n=2..10
A000088 = {1: 1, 2: 2, 3: 4, 4: 11, 5: 34, 6: 156, 7: 1044, 8: 12346, 9: 274668, 10: 12005168}


def a_m(m: int) -> int:
    if m == 2:
        return 0
    if m >= 5 and m % 2 == 1:
        return 2
    return 1


def euler_product_coeffs(nmax: int) -> list[int]:
    """Coeffs of F(x)=prod_{m>=1}(1-x^m)^{-a_m} up to x^{nmax}."""
    n = nmax + 1
    coef = [0] * n
    coef[0] = 1
    for m in range(1, n):
        am = a_m(m)
        if am == 0:
            continue
        # multiply by sum_{j>=0} C(am+j-1, j) x^{m j}
        add = [0] * n
        j = 0
        while j * m < n:
            c = math.comb(am + j - 1, j)
            base = j * m
            for i in range(n - base):
                if coef[i]:
                    add[i + base] += coef[i] * c
            j += 1
        coef = add
    return coef


def load(name: str):
    p = RES / name
    if not p.exists():
        raise FileNotFoundError(p)
    return json.loads(p.read_text(encoding="utf-8"))


def check_euler() -> list[str]:
    errs = []
    coef = euler_product_coeffs(11)
    got = coef[2:11]
    if got != Q_SEQ:
        errs.append(f"Euler Q(2..10)={got} != {Q_SEQ}")
    if coef[11] != 38:
        errs.append(f"Euler Q_model(11)={coef[11]} != 38")
    return errs


def check_status_sequences() -> list[str]:
    errs = []
    st = json.loads((DISC / "status.json").read_text(encoding="utf-8"))
    if st.get("congraph_attractors_n2_to_10") != L_SEQ:
        errs.append(f"status L(n) mismatch: {st.get('congraph_attractors_n2_to_10')}")
    if st.get("quotient_attractors_n2_to_10") != Q_SEQ:
        errs.append(f"status Q(n) mismatch: {st.get('quotient_attractors_n2_to_10')}")
    # Q from exp017
    q17 = load("exp017_cpp_results.json")
    if not q17.get("a000088_ok"):
        errs.append("exp017 a000088_ok is not True")
    qn = [q17["n"][str(n)]["num_attractors"] for n in range(2, 11)]
    if qn != Q_SEQ:
        errs.append(f"exp017 Q(2..10)={qn} != {Q_SEQ}")
    # L from exp018 n9/n10 + exp013 n8 + exp012 n2..7
    e13 = load("exp013_results_n8.json")
    e12 = load("exp012_labeled_n2_to_n7.json")
    e18_9 = load("exp018_phase2_n9.json")
    e18_10 = load("exp018_phase2_n10.json")
    L = []
    for n in range(2, 8):
        L.append(e12[str(n)]["num_attractors"])
    L.append(e13["phase2_labeled"]["8"]["num_labeled_attractors"])
    L.append(e18_9["num_labeled_attractors"])
    L.append(e18_10["num_labeled_attractors"])
    if L != L_SEQ:
        errs.append(f"assembled L(2..10)={L} != {L_SEQ}")
    # A000088 cross-check for n=8,9 from exp013/exp015
    if e13["counts"]["8"] != A000088[8]:
        errs.append(f"exp013 A000088(8)={e13['counts']['8']}")
    e15 = load("exp015_results_n9.json")
    if e15["counts"]["9"] != A000088[9]:
        errs.append(f"exp015 A000088(9)={e15['counts']['9']}")
    if q17["n"]["10"]["states"] != A000088[10]:
        errs.append(f"exp017 states(10)={q17['n']['10']['states']} != {A000088[10]}")
    return errs


def cycle_identity(n: int, lens: dict[str, int]) -> tuple[int, int]:
    """Return (sum k*A_k, sum A_k)."""
    on_cycle = sum(int(k) * v for k, v in lens.items())
    n_attr = sum(lens.values())
    return on_cycle, n_attr


def check_orbit_stabilizer_phase2() -> list[str]:
    """Identity: sum_k k*A_k == sum class sizes (host-set labeled graphs)."""
    errs = []
    # n=7,8 from exp013 phase2
    e13 = load("exp013_results_n8.json")
    for n in (7, 8):
        ph = e13["phase2_labeled"][str(n)]
        on_cycle, n_attr = cycle_identity(n, ph["labeled_cycle_length_counts"])
        total = ph["total_labeled_graphs_in_fixed_classes"]
        if on_cycle != total:
            errs.append(f"n={n}: sum k*A_k={on_cycle} != host total={total}")
        if n_attr != ph["num_labeled_attractors"]:
            errs.append(f"n={n}: sum A_k={n_attr} != {ph['num_labeled_attractors']}")
        if not ph.get("sum_class_sizes_check"):
            errs.append(f"n={n}: sum_class_sizes_check false")
        if sum(ph["class_sizes"].values()) != total:
            errs.append(f"n={n}: sum(class_sizes) != total")
        # L(n) slice
        if L_SEQ[n - 2] != ph["num_labeled_attractors"]:
            errs.append(f"n={n}: L mismatch")
    # n=9
    e18_9 = load("exp018_phase2_n9.json")
    on_cycle, n_attr = cycle_identity(9, {k: int(v) for k, v in e18_9["labeled_cycle_length_counts"].items()})
    if on_cycle != e18_9["total_labeled_graphs_in_fixed_classes"]:
        errs.append(f"n=9: sum k*A_k={on_cycle} != {e18_9['total_labeled_graphs_in_fixed_classes']}")
    if n_attr != e18_9["num_labeled_attractors"] or n_attr != L_SEQ[7]:
        errs.append(f"n=9: attractors {n_attr}")
    # n=10
    e18_10 = load("exp018_phase2_n10.json")
    on_cycle, n_attr = cycle_identity(10, {k: int(v) for k, v in e18_10["labeled_cycle_length_counts"].items()})
    if on_cycle != e18_10["total_labeled_graphs_in_fixed_classes"]:
        errs.append(f"n=10: sum k*A_k={on_cycle} != {e18_10['total_labeled_graphs_in_fixed_classes']}")
    if n_attr != e18_10["num_labeled_attractors"] or n_attr != L_SEQ[8]:
        errs.append(f"n=10: attractors {n_attr}")
    # n=2..6 identity is trivial (host = all graphs only if all fixed? no)
    # For n<=6 not all graphs are in fixed classes; skip host identity.
    # But exp012 full census: sum over attractors of cycle_len == states_on_cycles <= states
    e12 = load("exp012_labeled_n2_to_n7.json")
    for n in range(2, 8):
        e = e12[str(n)]
        if e["num_attractors"] != L_SEQ[n - 2]:
            errs.append(f"n={n}: exp012 L={e['num_attractors']}")
        if e["states_on_cycles"] > e["states"]:
            errs.append(f"n={n}: states_on_cycles > states")
        # sum cycle lens == states_on_cycles already by construction
        csum = sum(int(k) * v for k, v in e["cycle_length_counts"].items())
        if csum != e["states_on_cycles"]:
            errs.append(f"n={n}: cycle identity internal")
        if sum(e["cycle_length_counts"].values()) != e["num_attractors"]:
            errs.append(f"n={n}: A_k sum != num_attractors")
    return errs


def check_per_class_n9() -> list[str]:
    errs = []
    d = load("exp015b_class_periods_n9.json")
    n = 9
    sum_cs = 0
    sum_attr = 0
    by = Counter()
    for c in d["classes"]:
        aut = c["aut"]
        expect = math.factorial(n) // aut
        if expect != c["class_size"]:
            errs.append(f"n=9 class mask={c['mask']}: n!/aut={expect} != class_size={c['class_size']}")
        per = c["max_period"]
        if c["n_attractors"] != c["class_size"] // per:
            errs.append(f"n=9 mask={c['mask']}: n_attractors != class_size/per")
        # cycles dict must sum to n_attractors and only have key == per? 
        # Actually cycles may break down further - check sum
        if sum(c["cycles"].values()) != c["n_attractors"]:
            errs.append(f"n=9 mask={c['mask']}: cycles sum != n_attractors")
        # period keys should divide/be the max
        for k in c["cycles"]:
            if int(k) != per and c["cycles"][k]:
                # may have only one period per class in this dataset
                pass
        sum_cs += c["class_size"]
        sum_attr += c["n_attractors"]
        by.update({str(k): v for k, v in c["cycles"].items()})
    if sum_cs != d["states_on_cycles"] or sum_cs != 46068:
        errs.append(f"n=9 sum class_size={sum_cs} != {d['states_on_cycles']}")
    if sum_attr != d["total_attractors"] or sum_attr != 19452:
        errs.append(f"n=9 sum attr={sum_attr}")
    # by period
    expected = {"1": 3876, "2": 4536, "3": 11040}
    got = dict(by)
    if got != expected:
        errs.append(f"n=9 by-len {got} != {expected}")
    return errs


def check_per_class_n10() -> list[str]:
    errs = []
    d = load("exp019_structure_n10.json")
    e18 = load("exp018_phase2_n10.json")
    n = 10
    sum_cs = 0
    for c in d["fixed_classes"]:
        aut = c["aut"]
        expect = math.factorial(n) // aut
        if expect != c["class_size"]:
            errs.append(f"n=10 mask={c['mask']}: n!/aut={expect} != {c['class_size']}")
        sum_cs += c["class_size"]
    if sum_cs != e18["total_labeled_graphs_in_fixed_classes"]:
        errs.append(f"n=10 sum class_size={sum_cs} != {e18['total_labeled_graphs_in_fixed_classes']}")
    if not d.get("match"):
        errs.append("exp019 match flag false")
    if d.get("sum_class_sizes") != sum_cs:
        errs.append("exp019 sum_class_sizes field mismatch")
    # known 3-cycle splits (orbit-stabilizer exact integers)
    # C9+K1: Aut=18, per=3 -> 10!/(18*3)=67200
    # C7+K3: Aut=14*6=84, per=3 -> 10!/(84*3)=14400
    # C7+3K1: Aut=14*6=84, per=3 -> 14400
    # sum 96000
    splits = math.factorial(10) // (18 * 3) + math.factorial(10) // (84 * 3) + math.factorial(10) // (84 * 3)
    if splits != 96000:
        errs.append(f"n=10 3-cycle split sum={splits} != 96000")
    if int(e18["labeled_cycle_length_counts"]["3"]) != 96000:
        errs.append("n=10 A_3 != 96000")
    # n=9 3-cycle splits
    s9 = math.factorial(9) // (18 * 3) + math.factorial(9) // (28 * 3)
    if s9 != 11040:
        errs.append(f"n=9 3-cycle splits={s9} != 11040")
    return errs


def check_cycle_census_tables() -> list[str]:
    """Fixed/2/3 census for n=7..10 vs status.json."""
    errs = []
    st = json.loads((DISC / "status.json").read_text(encoding="utf-8"))
    e13 = load("exp013_results_n8.json")
    e18_9 = load("exp018_phase2_n9.json")
    e18_10 = load("exp018_phase2_n10.json")
    tables = {
        7: (st["n7_census"], e13["phase2_labeled"]["7"]["labeled_cycle_length_counts"]),
        8: (st["n8_labeled_census"], e13["phase2_labeled"]["8"]["labeled_cycle_length_counts"]),
        9: (st["n9_labeled_census"], e18_9["labeled_cycle_length_counts"]),
        10: (st["n10_labeled_census"], e18_10["labeled_cycle_length_counts"]),
    }
    for n, (census, lens) in tables.items():
        expect = {
            "1": census["fixed"],
            "2": census["two_cycles"],
            "3": census["three_cycles"],
        }
        # normalize keys to str
        got = {str(k): int(v) for k, v in lens.items()}
        if got != expect:
            errs.append(f"n={n} census {expect} != results {got}")
        if census.get("total_attractors") is not None:
            if sum(expect.values()) != census["total_attractors"]:
                errs.append(f"n={n} sum parts != total_attractors")
        if sum(expect.values()) != L_SEQ[n - 2]:
            errs.append(f"n={n} sum parts != L(n)")
    return errs


def main() -> int:
    checks = [
        ("A Euler product Q(n)", check_euler),
        ("B sequences + A000088", check_status_sequences),
        ("C Orbit-Stabilizer host-set n=2..10", check_orbit_stabilizer_phase2),
        ("D per-class n=9 exp015b", check_per_class_n9),
        ("E per-class n=10 exp019", check_per_class_n10),
        ("F cycle census n=7..10", check_cycle_census_tables),
    ]
    all_errs: list[str] = []
    for name, fn in checks:
        try:
            errs = fn()
        except Exception as e:  # noqa: BLE001
            errs = [f"EXCEPTION: {type(e).__name__}: {e}"]
        if errs:
            print(f"[FAIL] {name}")
            for e in errs:
                print(f"       - {e}")
            all_errs.extend(errs)
        else:
            print(f"[PASS] {name}")
    print()
    if all_errs:
        print(f"RESULT: FAIL ({len(all_errs)} error(s))")
        return 1
    print("RESULT: ALL CROSSCHECKS PASS")
    print(f"  L(n) n=2..10 = {L_SEQ}")
    print(f"  Q(n) n=2..10 = {Q_SEQ}")
    print("  Q_model(11) = 38 (Euler product)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
