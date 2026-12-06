# Per-fixed-class labeled period breakdown for n=9 (uses exp013 machinery).
import json, os, sys, itertools
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exp013_unlabeled_con_dynamics import (
    all_labelings, con_mask, labeled_periods, mask_edges, invariants
)

HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, "exp015_results_n9.json")))
n = 9
fixed = [a["states"][0]["canonical_mask"]
         for a in d["n"]["9"]["cycle_artifacts"] if a["cycle_len"] == 1]

rows = []
for m in fixed:
    L = all_labelings(n, m)
    per = labeled_periods(n, L)
    inv = invariants(n, m)
    rows.append({
        "mask": m, "class_size": len(L),
        "E": inv["num_edges"], "deg": inv["degree_sequence"],
        "comps": inv["component_sizes"], "aut": inv["aut_size"],
        "cycles": per["cycle_length_counts"],
        "n_attractors": per["num_labeled_attractors"],
        "max_period": per["max_labeled_period"],
        "transients": per["transient_graphs"],
    })
    print(f"E={inv['num_edges']:2d} size={len(L):6d} comps={inv['component_sizes']} "
          f"cycles={per['cycle_length_counts']} maxp={per['max_labeled_period']} "
          f"trans={per['transient_graphs']}", flush=True)

# totals
tot = Counter()
for r in rows:
    for k, v in r["cycles"].items():
        tot[int(k)] += v
print("TOTAL cycles by len:", dict(sorted(tot.items())), "sum", sum(tot.values()))
print("states on cycles:", sum(L*p for L,p in tot.items() for _ in [0]) if False else sum(
    int(k)*v for k,v in tot.items()))
# fix states-on-cycles calc
soc = 0
for r in rows:
    for k, v in r["cycles"].items():
        soc += int(k) * v
print("states on cycles:", soc, "class total:", sum(r["class_size"] for r in rows))

out = {"n": 9, "classes": rows,
       "total_cycles_by_len": {str(k): v for k, v in sorted(tot.items())},
       "total_attractors": sum(tot.values()),
       "states_on_cycles": soc}
json.dump(out, open(os.path.join(HERE, "exp015b_class_periods_n9.json"), "w"), indent=1)
print("saved exp015b_class_periods_n9.json")
