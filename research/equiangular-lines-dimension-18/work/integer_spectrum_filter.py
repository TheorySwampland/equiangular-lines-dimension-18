"""Apply independently derived parent congruences to all 28 integral spectra."""

from fractions import Fraction as Q
import json
from pathlib import Path


def shifted_parent(spectrum):
    coefficient = [Q(2)]
    for eigenvalue, multiplicity in spectrum.items():
        root = Q(int(eigenvalue) + 1, 2)
        for _ in range(multiplicity):
            updated = [Q(0)] * (len(coefficient) + 1)
            for i, value in enumerate(coefficient):
                updated[i] += value
                updated[i + 1] -= root * value
            coefficient = updated
    assert len(coefficient) == 60
    assert all(x.denominator == 1 for x in coefficient)
    return [int(x) for x in coefficient]


def main():
    here = Path(__file__).parent
    data = json.loads((here / "upper_integer_spectrum.json").read_text())
    result = []
    for row in data["candidate"]:
        p = shifted_parent(row["spectrum"])
        assert p[:3] == [2, -59, 0]
        assert all(p[i] % 2 == 0 for i in range(0, 60, 2))
        conditions = [p[5] % 2 == (p[3] // 2) % 2,
                      p[7] % 2 == (p[4] // 2 + int(p[3] % 4 == 2)) % 2]
        config = row["rational_configuration"]
        deletion_excluded = config["status"] == "infeasible"
        if deletion_excluded:
            certificate = config["certificate"]
            assert all(sum(Q(a) * b for a, b in zip(poly, certificate)) >= 0
                       for poly in row["deletion_deck"])
            assert sum(Q(a) * b for a, b in zip(row["derivative_target"], certificate)) < 0
        result.append({"id": row["id"], "spectrum": row["spectrum"],
                       "parent_coefficient_residue": {str(i): p[i] % modulus
                                                      for i, modulus in ((3, 32), (4, 16), (5, 8), (7, 2))},
                       "Euler_condition": conditions,
                       "excluded_by_parent_congruence": not all(conditions),
                       "excluded_by_deletion_certificate": deletion_excluded,
                       "survives_both_necessary_filters": all(conditions) and not deletion_excluded})
    summary = {"complete_integral_initial_candidate_count": len(result),
               "parent_congruence_excluded_id": [x["id"] for x in result if x["excluded_by_parent_congruence"]],
               "deletion_excluded_id": [x["id"] for x in result if x["excluded_by_deletion_certificate"]],
               "remaining_id": [x["id"] for x in result if x["survives_both_necessary_filters"]],
               "scope": "Integral spectra only. Surviving necessary filters is not an existence certificate."}
    assert len(summary["remaining_id"]) == 12
    (here / "integer_spectrum_filter.json").write_text(json.dumps({**summary, "candidate": result}, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
