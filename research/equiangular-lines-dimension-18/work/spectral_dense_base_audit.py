"""Read-only matching of the complete low-a3 subclass to saved deletion certificates."""

from fractions import Fraction
import hashlib
import json
from pathlib import Path


def main():
    base = Path(__file__).resolve().parent
    enumeration_raw = (base / "spectral_dense_base_enum.json").read_bytes()
    deletion_raw = (base / "spectral_general_deletion_result.json").read_bytes()
    enumeration = json.loads(enumeration_raw)
    deletion = json.loads(deletion_raw)
    assert enumeration["complete"] and not enumeration["frontier"]
    assert enumeration["case_count"] == 377
    assert enumeration["polynomial_count"] == len(enumeration["polynomial"]) == 4
    assert {row["a3"] for row in enumeration["polynomial"]} == {0, 1, 4, 5}
    records = {tuple(row["F_coefficient"]): row for row in deletion["candidate"]}
    matched = []
    for row in enumeration["polynomial"]:
        coefficient = row["coefficient"]
        assert coefficient == [2, -7, -4, row["a3"]] + [0] * 14
        record = records[tuple(coefficient)]
        assert record["complete"] is True
        configuration = record["configuration"]
        assert configuration["status"] == "infeasible"
        certificate = configuration["certificate"]
        assert all(type(value) is int for value in certificate)
        assert all(sum(a * b for a, b in zip(poly, certificate)) >= 0
                   for poly in record["deck"])
        margin = sum(Fraction(a) * b for a, b in zip(record["target"], certificate))
        assert margin == Fraction(configuration["margin"]) < 0
        matched.append({
            "a3": row["a3"], "deletion_source_id_1_based": record["source_id"],
            "deck_size": record["deck_size"], "certificate": certificate,
            "target_margin": str(margin),
        })
    assert {row["deletion_source_id_1_based"] for row in matched} == {28, 30, 121, 122}
    assert (171535 - (511 - 12 * 7)) // 4 == 42777 > 59 * 725
    result = {
        "complete": True,
        "enumeration_sha256": hashlib.sha256(enumeration_raw).hexdigest(),
        "deletion_result_sha256": hashlib.sha256(deletion_raw).hexdigest(),
        "matched_exclusion": matched,
        "result": "No Seidel candidate has a3 <= 6; some switched base has at least 726 graph edges",
        "minimum_edge_count_sum": 42777,
        "scope": "Exact matching and static Farkas verification; all four complete decks are independently reenumerated in spectral_dense_base_deck_audit.json",
    }
    (base / "spectral_dense_base_audit.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
