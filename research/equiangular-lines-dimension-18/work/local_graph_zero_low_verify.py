"""Exact small framework table and factor scan of the frozen 1718 source."""

import time

STARTED_CPU = time.process_time()

from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import signal


def expire(signum, frame):
    raise TimeoutError("The a=0 task's eight-second active CPU limit was reached")


def divide(coefficient):
    """Descending rational long division by 2t^2+5t-2."""
    remainder = [Q(value) for value in coefficient]
    quotient = []
    for i in range(len(remainder) - 2):
        value = remainder[i] / 2
        quotient.append(value)
        for j, c in enumerate([2, 5, -2]):
            remainder[i + j] -= value * c
    return quotient, remainder[-2:]


def main():
    work = Path(__file__).resolve().parent
    expected = {
        "spectral_general_enum.json": "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
        "spectral_exclusion_summary_tail.json": "fd8b6a573b041e18546d1d7cd1de9f413d3dc4ef1b1e3e73c5a14f2dc47b1293",
        "spectral_exclusion_summary_tail_audit.json": "2c588867a3e9b25b74bdbfe3edaea6d4c1210e29002990aab7e761287a6dbb63",
    }
    raw = {name: (work / name).read_bytes() for name in expected}
    assert all(sha256(raw[name]).hexdigest() == value for name, value in expected.items())
    source = json.loads(raw["spectral_general_enum.json"])
    summary = json.loads(raw["spectral_exclusion_summary_tail.json"])
    audit = json.loads(raw["spectral_exclusion_summary_tail_audit.json"])
    assert source["complete"] and source["polynomial_count"] == len(source["polynomial"]) == 1718
    assert summary["summary_complete"] and summary["source_enumeration_complete"] and summary["source_full_spectrum_coverage"]
    assert summary["source_count"] == len(summary["candidate"]) == 1718
    assert summary["source_sha256"] == audit["source_sha256"] == expected["spectral_general_enum.json"]
    assert audit["audit_complete"]
    assert audit["artifact_sha256"]["spectral_exclusion_summary_tail.json"] == expected["spectral_exclusion_summary_tail.json"]
    table = [{"delta": d, "sum_centered_squared_norm": 23 - 10 * d,
              "centered_determinant": (140 - 8 * d) * (63 - 2 * d) - 90 ** 2}
             for d in range(11)]
    assert [row["delta"] for row in table if row["sum_centered_squared_norm"] >= 0
            and row["centered_determinant"] >= 0] == [0]
    # K has trace 27 and determinant 172. Substitution F=S+5I gives
    # x^2-17x+62; substitution x=2t+11 gives 2(2t^2+5t-2).
    assert 11 * 16 - (-2) ** 2 == 172
    assert [4, 4 * 11 - 34, 11 ** 2 - 17 * 11 + 62] == [4, 10, -4]
    indexed = {row["source_id"]: row for row in summary["candidate"]}
    assert sorted(indexed) == list(range(1, 1719))
    matched = []
    for source_id, row in enumerate(source["polynomial"], 1):
        coefficient = row["coefficient"]
        meta = indexed[source_id]
        key = sha256(json.dumps(coefficient, separators=(",", ":")).encode()).hexdigest()
        assert coefficient == meta["F_coefficient_descending"] and key == meta["spectrum_key"]
        quotient, remainder = divide(coefficient)
        if any(remainder):
            continue
        assert all(value.denominator == 1 for value in quotient)
        quotient = [int(value) for value in quotient]
        assert len(quotient) == 16 and quotient[:3] == [1, -6, 14]
        multiplicity_zero = 0
        for value in reversed(quotient):
            if value:
                break
            multiplicity_zero += 1
        assert multiplicity_zero >= 7
        entry = {
            "source_id": source_id, "F_coefficient_descending": coefficient,
            "quotient_descending": quotient, "source_factor_text": row["factor"],
            "forced_quotient_zero_multiplicity": multiplicity_zero,
            "status": meta["status"], "exclusion_method": meta["exclusion_method"],
            "ordinary_record_file": meta.get("ordinary_record_file"),
            "ordinary_record_sha256": meta.get("ordinary_record_sha256"),
        }
        if entry["ordinary_record_file"]:
            record_raw = (work / entry["ordinary_record_file"]).read_bytes()
            assert sha256(record_raw).hexdigest() == entry["ordinary_record_sha256"]
            record = json.loads(record_raw)
            assert record["complete"] and record["F_coefficient"] == coefficient
            entry["ordinary_configuration"] = record["configuration"]
            entry["ordinary_deck_size"] = len(record["deck"])
            configuration = record["configuration"]
            if configuration["status"] == "infeasible":
                dual = [Q(value) for value in configuration["certificate"]]
                target = [Q(value) for value in record["target"]]
                assert len(dual) == len(target)
                assert all(sum(a * b for a, b in zip(dual, column)) >= 0
                           for column in record["deck"])
                margin = sum(a * b for a, b in zip(dual, target))
                assert margin < 0 and margin == Q(configuration["margin"])
                entry["ordinary_farkas_reverified"] = True
        matched.append(entry)
    result = {
        "scope": "The conditional 730-edge a=0 branch only: exact scalar framework table and exact division of every polynomial in the frozen complete 1718-source list",
        "input_sha256": expected, "framework_scalar_table": table,
        "source_count": 1718, "factor_scan_complete": True,
        "forced_seidel_factor_descending": [1, -17, 62],
        "forced_normalized_primitive_factor_descending": [2, 5, -2],
        "matched_source_id": [row["source_id"] for row in matched],
        "remaining_matched_source_id": [row["source_id"] for row in matched if row["status"] != "excluded"],
        "all_matches_previously_excluded": all(row["status"] == "excluded" for row in matched),
        "candidate": matched, "elapsed_cpu_seconds": time.process_time() - STARTED_CPU,
        "budget_cpu_seconds": 10, "active_timer_cpu_seconds": 8,
        "limitation": "No graph search or spectrum re-enumeration. Source coverage and inherited exclusions rely on the explicitly bound existing enumeration and audit; only displayed ordinary Farkas certificates are arithmetically reverified here. This does not force a 730-edge base in a general candidate.",
    }
    with (work / "local_graph_zero_low_verify.json").open("x") as stream:
        stream.write(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, 8)
    try:
        main()
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
