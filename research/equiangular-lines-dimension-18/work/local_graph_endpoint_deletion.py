"""Recompute the three complete endpoint decks and impose five core deletions.

Run through Sage Python with uv; --seconds limits new exact deck enumeration.
Only local_graph_endpoint_deletion.json is written. Frozen spectra are read-only.
"""

import argparse
from fractions import Fraction as Q
import json
from pathlib import Path
import time

from sage.all import QQ, PolynomialRing
from sixty_deck_second import enumerate_children
from upper_spectrum import phase_one, rational_text


ROOT = Path(__file__).resolve().parent


def vector(poly):
    return [Q(str(poly[index])) for index in range(poly.degree(), -1, -1)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=40)
    args = parser.parse_args()
    started = time.monotonic()
    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    endpoint = json.loads((ROOT / "local_graph_endpoint_spectrum.json").read_text())
    assert endpoint["complete"] is True
    old = json.loads((ROOT / "spectral_general_deletion_result.json").read_text())
    lookup = {tuple(row["F_coefficient"]): row for row in old["candidate"]}
    multiplier = (t + 1) ** 3 * (2 * t ** 2 - 5 * t + 1)
    core_base = (t + 1) ** 3 * (t ** 2 - 5)
    core_P = (t + 1) ** 2 * (t ** 3 + t ** 2 - 5 * t + 1)
    records = []
    for row in endpoint["polynomial"]:
        if not row["mod4_Euler_pass"]:
            continue
        full = ring(list(reversed(row["F_coefficient"])))
        M, remainder = full.quo_rem(multiplier)
        assert remainder == 0 and M.is_monic() and M.degree() == 12
        parent = (t + 8) ** 41 * t * full / 2
        parent_forced = parent // parent.radical()
        record = enumerate_children(parent, started, args.seconds)
        record["F_coefficient"] = row["F_coefficient"]
        record["P_factor"] = row["P_factor"]
        previous = lookup.get(tuple(row["F_coefficient"]))
        if previous is not None:
            record["previous_snapshot_id"] = previous["source_id"]
        else:
            record["previous_snapshot_id"] = 705
        if record["complete"]:
            if previous is not None:
                assert record["deck"] == previous["deck"]
                assert record["target"] == previous["target"]
            children = []
            for core in (core_base, core_P):
                child = (t + 8) ** 40 * t * M * core
                assert child.is_monic() and child.degree() == 58
                reduced, remainder = child.quo_rem(parent_forced)
                assert remainder == 0
                coefficients = vector(reduced)
                assert all(x.denominator == 1 for x in coefficients)
                children.append([int(x) for x in coefficients])
            h0, hP = children
            record["forced_core_child"] = {"base": h0, "four_degree24_vertices": hP}
            record["forced_core_child_in_deck"] = [child in record["deck"] for child in children]
            if all(record["forced_core_child_in_deck"]):
                target = [Q(a) - b - 4 * c for a, b, c in zip(record["target"], h0, hP)]
                assert target[0] == 54
                record["remaining_54_target"] = [rational_text(x) for x in target]
                record["remaining_54_configuration"] = phase_one(record["deck"], target)
            else:
                record["remaining_54_configuration"] = {"status": "required core child absent"}
        records.append(record)
        print(json.dumps({key: value for key, value in record.items()
                          if key in ("complete", "previous_snapshot_id", "deck_size", "configuration",
                                     "forced_core_child", "forced_core_child_in_deck",
                                     "remaining_54_target", "remaining_54_configuration")}), flush=True)
        if not record["complete"]:
            break
    result = {"complete": len(records) == 3 and all(row["complete"] for row in records),
              "scope": "The three complete endpoint spectra only; core base deleted once and degree24 core vertex deleted four times",
              "elapsed_seconds": time.monotonic() - started, "candidate": records}
    (ROOT / "local_graph_endpoint_deletion.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "candidate"}, indent=2))


if __name__ == "__main__":
    main()
