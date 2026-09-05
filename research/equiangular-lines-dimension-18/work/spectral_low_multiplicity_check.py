"""Exact 59-to-58 deletion checks for three specified multiplicity-three spectra.

Run with uv and Sage Python, passing --seconds 60 for a shared one-core budget.
This is a finite check of the three named spectra; global coverage of every
multiplicity-three spectrum is a separate assertion.
"""

import argparse
import json
from pathlib import Path
import time

from sage.all import QQ, PolynomialRing

from sixty_deck_second import enumerate_children


def spectra(ring):
    x = ring.gen()
    return {
        "A": (x + 5) ** 41 * (x - 9) ** 4 * (x - 11) ** 3 * (x - 13) ** 9
             * (x * x - 19 * x + 86),
        "B": (x + 5) ** 41 * (x - 9) ** 4 * (x - 10) * (x - 11) ** 3 * (x - 13) ** 6
             * (x * x - 24 * x + 139) ** 2,
        "C": (x + 5) ** 41 * (x - 9) ** 2 * (x - 10) * (x - 11) ** 3 * (x - 13) ** 8
             * (x * x - 20 * x + 95) ** 2,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=60)
    args = parser.parse_args()
    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    started = time.monotonic()
    records = []
    for label, characteristic in spectra(ring).items():
        assert characteristic.is_monic() and characteristic.degree() == 59
        assert characteristic[58] == 0 and -2 * characteristic[57] == 59 * 58
        assert characteristic.valuation(t - 11) == 3
        parent = ring(characteristic(2 * t + 11) / 2 ** 59)
        assert parent.is_monic() and parent[58] == QQ(649) / 2
        assert parent[58] ** 2 - 2 * parent[57] == QQ(59 * 179) / 4
        record = enumerate_children(parent, started, args.seconds)
        record["label"] = label
        record["characteristic_factor"] = str(characteristic.factor())
        if record["complete"]:
            assert record["deck"] and all(poly[-1] == 0 for poly in record["deck"])
            assert record["target"][-1] == 12
            record["constant_term_certificate"] = [0] * (len(record["target"]) - 1) + [-1]
            record["constant_term_margin"] = -12
        records.append(record)
        print(label, "complete", record["complete"], "deck", record["deck_size"],
              record.get("configuration", {}).get("status", "LP skipped"),
              "nodes", record["node_count"], flush=True)
        if not record["complete"]:
            break
    result = {
        "complete": len(records) == 3 and all(record["complete"] for record in records),
        "scope": "The three specified 59-order spectra A/B/C; no global multiplicity coverage inferred",
        "elapsed_seconds": time.monotonic() - started,
        "candidate": records,
    }
    Path(__file__).with_name("spectral_low_multiplicity_result.json").write_text(
        json.dumps(result, indent=2) + "\n")
    print("Elapsed seconds", result["elapsed_seconds"])


if __name__ == "__main__":
    main()
