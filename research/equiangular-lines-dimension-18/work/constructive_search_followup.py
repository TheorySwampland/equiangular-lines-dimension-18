#!/usr/bin/env python3
"""A fixed follow-up within the original 60-CPU-second experiment budget.

Run after constructive_search.py.  The first run used 31.39219 CPU seconds;
this driver caps its own invocation at 23 seconds.  It preserves the original
result, tests three smaller relaxation parameters, and reuses two saved states.
"""

from argparse import Namespace
from hashlib import sha256
import json
from pathlib import Path
from time import process_time

import constructive_search as search_module
import numpy as np


def main():
    directory = Path(__file__).parent
    source = directory / "constructive_search"
    target = directory / "constructive_search_followup"
    previous = json.loads(source.with_suffix(".json").read_text())
    checkpoint_bytes = source.with_suffix(".npz").read_bytes()
    assert sha256(checkpoint_bytes).hexdigest() == previous["checkpoint_sha256"]
    assert previous["cpu_seconds_including_import"] < 33
    args = Namespace(cpu_seconds=23, output_stem=str(target))
    search = search_module.Search(args)
    with np.load(source.with_suffix(".npz"), allow_pickle=False) as arrays:
        sphere_initial = arrays["best_unit_vectors"].copy()
        projection_initial = arrays["best_iterate"].copy()
    best_record = next(row for row in previous["run"] if row["key"] == previous["best_hard_gram"]["run_key"])
    search.sphere_run(202609060030, 1.0, sphere_initial,
                      {"source": "initial_experiment_best_unit_vectors", "random_draws": 0})
    for offset, beta in enumerate((0.1, 0.2, 0.3)):
        search.projection_run("douglas_rachford", 202609060031 + offset, beta, 5.0)
    search.projection_run("douglas_rachford", best_record["seed"], 0.1, 5.0,
                          projection_initial, best_record["rng_state_after_initialization"])
    search.save()
    report = json.loads(target.with_suffix(".json").read_text())
    report["driver_sha256"] = sha256(Path(__file__).read_bytes()).hexdigest()
    report["input_checkpoint_sha256"] = sha256(checkpoint_bytes).hexdigest()
    report["input_report_sha256"] = sha256(source.with_suffix(".json").read_bytes()).hexdigest()
    report["run"][0]["input_state"] = "constructive_search.npz:best_unit_vectors"
    report["run"][-1]["input_state"] = "constructive_search.npz:best_iterate"
    report["run"][-1]["input_iteration"] = previous["best_hard_gram"]["iteration"]
    report["run"][-1]["changed_relaxation"] = {"from": best_record["parameter"]["beta"], "to": 0.1}
    report["first_invocation_cpu_seconds"] = previous["cpu_seconds_including_import"]
    report["combined_recorded_cpu_seconds"] = (previous["cpu_seconds_including_import"]
                                                  + report["cpu_seconds_including_import"])
    target.with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "followup_finished", "cpu_seconds": process_time() - search_module.PROCESS_START,
                      "combined_recorded_cpu_seconds": report["combined_recorded_cpu_seconds"],
                      "best": search.best, "exact_candidate_count": len(search.exact)}), flush=True)


if __name__ == "__main__":
    main()
