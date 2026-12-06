# exp015: quotient con-dynamics n=9 (extends exp013).
# Gate: A000088(9)=274668. Then quotient census + phase-2 on fixed classes.
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exp013_unlabeled_con_dynamics import (
    generate_classes, quotient_dynamics, analyze_n, phase2_labeled, OEIS_A000088
)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exp015_results_n9.json")
OEIS_A000088[9] = 274668

def main():
    t0 = time.time()
    # reuse n<=8 classes from exp013 cache path: regenerate fully for self-containment
    classes, counts = generate_classes(9)
    print("counts:", counts, flush=True)
    ok = all(counts[n] == OEIS_A000088[n] for n in range(1, 10))
    print("A000088 validation:", "PASS" if ok else "FAIL " + str(counts), flush=True)
    if not ok:
        json.dump({"counts": counts, "a000088_ok": False}, open(OUT, "w"), indent=1)
        return

    results = {"counts": {str(k): v for k, v in counts.items()},
               "a000088_ok": ok, "n": {}}
    # full quotient census n=2..9 (cheap); focus detail on n=9
    for n in range(2, 10):
        r = analyze_n(n, classes[n])
        results["n"][str(n)] = r
        print("n =", n, "attr =", r["num_attractors"],
              "lens =", r["cycle_length_counts"],
              "maxt =", r["max_transient"],
              "gt3 =", len(r["cycles_gt3"]), flush=True)

    # phase-2 labeled on fixed classes of n=9
    fixed_masks = [a["states"][0]["canonical_mask"]
                   for a in results["n"]["9"]["cycle_artifacts"]
                   if a["cycle_len"] == 1]
    print("n9 fixed classes for phase2:", len(fixed_masks), flush=True)
    p2 = phase2_labeled(9, fixed_masks)
    # drop heavy per-state kind/nxt/cycles from persisted payload
    p2_light = {k: v for k, v in p2.items() if k not in ("kind", "nxt", "cycles")}
    results["phase2_labeled"] = {"9": p2_light}
    print("phase2 n=9 graphs =", p2["total_labeled_graphs_in_fixed_classes"],
          "attractors =", p2["labeled_cycle_length_counts"],
          "max period =", p2["max_labeled_period"],
          "sumcheck =", p2["sum_class_sizes_check"],
          "gt3 =", len(p2["labeled_cycles_gt3"]), flush=True)
    if "orbit_size_of_first_triple_under_Sn" in p2:
        print("  3-cycles:", p2.get("three_cycles"),
              "single S9 orbit:", p2.get("all_3cycle_triples_single_Sn_orbit"),
              "orbit size:", p2.get("orbit_size_of_first_triple_under_Sn"),
              "all ham:", p2.get("all_3cycle_states_hamiltonian"), flush=True)

    results["conjecture_cycles_le3"] = all(
        all(int(L) <= 3 for L in nres["cycle_length_counts"])
        for nres in results["n"].values()
    ) and p2["max_labeled_period"] <= 3
    results["labeled_cycles_gt3_found"] = bool(p2["labeled_cycles_gt3"])
    results["wall_seconds"] = round(time.time() - t0, 1)
    with open(OUT, "w") as f:
        json.dump(results, f, indent=1)
    print("saved", OUT, "in", results["wall_seconds"], "s", flush=True)
    print("cycles<=3 (quotient n=2..9 + labeled phase2 n=9):",
          results["conjecture_cycles_le3"], flush=True)
    print("labeled cycles >3 found:", results["labeled_cycles_gt3_found"], flush=True)

if __name__ == "__main__":
    main()
