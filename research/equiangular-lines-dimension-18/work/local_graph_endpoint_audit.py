"""Independent audit of the conditional 730-edge, four-degree-24 endpoint.

Run from the repository root with Sage through uv:
    DOT_SAGE=/private/tmp/lacia-endpoint-audit-sage UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/local_graph_endpoint_audit.py

Only local_graph_endpoint_audit.json is written. All production artifacts are
read-only, and no production enumerator or modular-filter module is imported.

The polynomial enumeration uses independent global integer coefficient boxes
and a rational Sturm chain. The mod-4 check generates all raw norm patterns
independently. Two quintic deletion decks are regenerated directly at explicit
parent roots. Five-dimensional core matrices, all core deletion targets, and
all saved Farkas certificates are verified exactly. The 705 deck is checked
coefficientwise but not regenerated here; its independent analytic exclusion
was also reviewed. This script does not settle the general 59-line problem.
"""

from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import time

from sage.all import QQ, PolynomialRing, binomial, diagonal_matrix, vector

def run_enum_audit(root):
    """Read the endpoint spectrum JSON in root and return a serializable audit."""
    root = Path(root)
    started = time.monotonic()
    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    counts = Counter()
    trials = Counter()
    leaves = []

    def variation(signs):
        return sum(a != b for a, b in zip(signs, signs[1:]))

    def totally_real_by_sturm(poly):
        poly = (poly // poly.gcd(poly.derivative())).monic()
        if poly.degree() < 2:
            return True
        sequence = [poly, poly.derivative()]
        while True:
            following = -(sequence[-2] % sequence[-1])
            if not following:
                break
            sequence.append(following)
        plus = [int(item.leading_coefficient().sign()) for item in sequence]
        minus = [sign * (-1) ** item.degree()
                 for sign, item in zip(plus, sequence)]
        return variation(minus) - variation(plus) == poly.degree()

    def walk(prefix):
        depth = len(prefix) - 1
        counts[depth] += 1
        if depth == 8:
            leaves.append(prefix)
            return
        index = depth + 1
        bound = int(binomial(8, index))
        for value in range(-bound, bound + 1):
            following = prefix + [value]
            poly = ring(sum(QQ(coefficient) * t ** (8 - power)
                            for power, coefficient in enumerate(following)))
            for _ in range(8 - index):
                poly = poly.derivative()
            trials[index] += 1
            if totally_real_by_sturm(poly):
                walk(following)

    # For roots alpha_i with sum alpha_i^2 = 8, Cauchy-Schwarz and
    # Maclaurin give |e_k(alpha)|^2 <= C(8,k)e_k(alpha_i^2) <= C(8,k)^2.
    # Thus every genuine degree-eight completion lies in these integer boxes.
    walk([1, -4, 4])
    artifact_path = root / "local_graph_endpoint_spectrum.json"
    artifact_raw = artifact_path.read_bytes()
    saved = json.loads(artifact_raw)
    assert saved["complete"] is True
    expected = [row["P_coefficient"] for row in saved["polynomial"]]
    assert sorted(leaves) == sorted(expected)
    assert dict(counts) == {int(key): value
                            for key, value in saved["node_count"].items()}
    assert len(leaves) == saved["P_count"]
    checked = []
    for row in saved["polynomial"]:
        poly = ring(list(reversed(row["P_coefficient"])))
        full = t ** 4 * (t + 1) ** 3 * (2 * t * t - 5 * t + 1) * poly
        coefficient = [int(full[index]) for index in range(17, -1, -1)]
        assert coefficient == row["F_coefficient"]
        assert totally_real_by_sturm(full)
        checked.append({"P_coefficient": row["P_coefficient"],
                        "P_factor": str(poly.factor()),
                        "F_coefficient": coefficient})
    return {
        "method": "Independent exhaustive coefficient boxes and exact rational Sturm chains; no author imports",
        "coefficient_bound": "|c_k| <= binomial(8,k), from sum(alpha_i^2)=8 by Cauchy-Schwarz and Maclaurin",
        "complete": True,
        "artifact_sha256": hashlib.sha256(artifact_raw).hexdigest(),
        "accepted_node_count": {str(key): value for key, value in sorted(counts.items())},
        "trial_count": {str(key): value for key, value in sorted(trials.items())},
        "total_trial_count": sum(trials.values()),
        "P_count": len(leaves),
        "all_saved_P_and_F_coefficients_match": True,
        "polynomial": checked,
        "elapsed_seconds": time.monotonic() - started,
    }


def _mod4_convolve(left, right):
    """Integer polynomial multiplication with ascending coefficients."""
    result = [0] * (len(left) + len(right) - 1)
    for i, first in enumerate(left):
        for j, second in enumerate(right):
            result[i + j] += first * second
    return result


def _endpoint_congruence_status(descending):
    """Direct norm and Euler tests, with no pattern-table dependency."""
    ascending = list(reversed(descending))
    assert len(ascending) == 18
    h = [ascending[2 * i] % 2 for i in range(9)]
    square = _mod4_convolve(h, h)
    parity_violation = [k for k in range(1, 18, 2) if ascending[k] % 2]
    even_power_violation = [
        k for k in range(0, 18, 2)
        if (ascending[k] - square[k]) % 4
    ]
    norm = not parity_violation and not even_power_violation
    euler_first = (descending[5] - descending[3] // 2) % 2 == 0
    # The division by two is valid only when the coefficient is even.
    euler_second = descending[4] % 2 == 0 and (
        descending[7] - descending[4] // 2
        - int(descending[3] % 4 == 2)
    ) % 2 == 0
    return {
        "mod2_square": not parity_violation,
        "mod4_norm": norm,
        "Euler_first": euler_first,
        "Euler_second": euler_second,
        "all_pass": norm and euler_first and euler_second,
        "odd_power_parity_violation": parity_violation,
        "even_power_norm_violation": even_power_violation,
    }


def run_mod4_audit(root):
    """Return a JSON-serializable audit; root is repo root or work directory.

    This reads local_graph_endpoint_spectrum.json and never writes files.
    The mode generation uses raw odd-power coefficients, not the production
    h/g parameterization: all eight lower coefficients of h and seven raw
    odd-power coefficient bits are independent before applying Euler.
    """
    root = Path(root)
    artifact = root / "local_graph_endpoint_spectrum.json"
    if not artifact.is_file():
        artifact = (
            root / "research" / "equiangular-lines-dimension-18" / "work"
            / "local_graph_endpoint_spectrum.json"
        )
    raw = artifact.read_bytes()
    saved = json.loads(raw)
    stage = Counter()
    raw_patterns = set()
    retained_patterns = set()

    for h_mask in range(256):
        h = [(h_mask >> i) & 1 for i in range(8)] + [1]
        square = _mod4_convolve(h, h)
        for odd_mask in range(128):
            ascending = [0] * 18
            for power in range(0, 17, 2):
                ascending[power] = square[power] % 4
            for i in range(7):
                ascending[2 * i + 1] = 2 * ((odd_mask >> i) & 1)
            ascending[15] = 0
            ascending[17] = 2
            descending = tuple(reversed(ascending))
            assert descending[:3] == (2, 1, 0)
            status = _endpoint_congruence_status(descending)
            assert status["mod4_norm"]
            raw_patterns.add(descending)
            stage["fixed_top_mod4_norm"] += 1
            if status["Euler_first"]:
                stage["Euler_first_pass"] += 1
            if status["Euler_second"]:
                stage["Euler_second_pass"] += 1
            if status["all_pass"]:
                retained_patterns.add(descending)

    assert len(raw_patterns) == 32768
    assert stage["Euler_first_pass"] == 32768
    assert len(retained_patterns) == 16384

    multiplier = [1]
    for factor in (
        [0, 1], [0, 1], [0, 1], [0, 1],
        [1, 1], [1, 1], [1, 1], [1, -5, 2],
    ):
        multiplier = _mod4_convolve(multiplier, factor)

    rows = []
    for index, row in enumerate(saved["polynomial"]):
        coefficients = row["P_coefficient"]
        assert len(coefficients) == 9 and coefficients[:3] == [1, -4, 4]
        assert all(type(value) is int for value in coefficients)
        rebuilt = list(reversed(_mod4_convolve(
            multiplier, list(reversed(coefficients)),
        )))
        assert rebuilt == row["F_coefficient"], ("F product mismatch", index)
        assert rebuilt[:3] == [2, -7, -4]
        status = _endpoint_congruence_status(rebuilt)
        membership = tuple(value % 4 for value in rebuilt) in retained_patterns
        assert membership == status["all_pass"], ("predicate mismatch", index)
        assert membership == row["mod4_Euler_pass"], ("saved flag mismatch", index)
        rows.append({"index_zero_based": index, **status})

    survivor = [row["index_zero_based"] for row in rows if row["all_pass"]]
    assert saved["P_count"] == len(rows)
    assert saved["mod4_Euler_survivor_count"] == len(survivor)
    return {
        "scope": "Independent full mod-4 norm-and-Euler patterns and endpoint leaf filtering",
        "artifact_sha256": hashlib.sha256(raw).hexdigest(),
        "artifact_declares_complete": saved["complete"],
        "independent_fixed_top_norm_pattern_count": len(raw_patterns),
        "independent_stage_count": dict(stage),
        "independent_mod4_Euler_pattern_count": len(retained_patterns),
        "leaf_count": len(rows),
        "mod2_square_survivor_count": sum(row["mod2_square"] for row in rows),
        "mod4_norm_survivor_count": sum(row["mod4_norm"] for row in rows),
        "mod4_Euler_survivor_count": len(survivor),
        "survivor_index_zero_based": survivor,
        "all_F_products_match": True,
        "all_saved_filter_flags_match": True,
        "row_check": rows,
        "limitation": "This check does not establish leaf enumeration completeness or Seidel realization",
    }


def explicit_quintic_deck(source_id):
    """Enumerate two quintic decks using original parent roots only.

    If the five child roots have square sum Q, Cauchy and Maclaurin give
    |e_k| <= binomial(5, k) * (Q / 5) ** (k / 2). Thus the last three
    integral coefficients have bounds (37,28,8) for Q=12 and (51,45,15)
    for Q=15. These are global boxes, independent of the source deck.
    """
    if source_id == 7:
        prefix, bounds, middle_root = [1, 0, -6], (37, 28, 8), 1
    else:
        assert source_id == 197
        prefix, bounds, middle_root = [1, -1, -7], (51, 45, 15), 2

    def quadratic_nonnegative(u, v):
        # Exact sign of u + v*sqrt(17), using rational arithmetic.
        if v == 0:
            return u >= 0
        if u >= 0 and v >= 0:
            return True
        if u < 0 and v < 0:
            return False
        return u * u >= 17 * v * v if u >= 0 else 17 * v * v >= u * u

    def at_quadratic_root(coefficients, sign):
        u = v = Fraction(0)
        a, b = Fraction(5, 4), Fraction(sign, 4)
        for coefficient in coefficients:
            u, v = u * a + 17 * v * b + coefficient, u * b + v * a
        return quadratic_nonnegative(u, v)

    def at_integer(coefficients, root):
        result = 0
        for coefficient in coefficients:
            result = result * root + coefficient
        return result

    deck = []
    bound_a, bound_b, bound_c = bounds
    for a in range(-bound_a, bound_a + 1):
        for b in range(-bound_b, bound_b + 1):
            # h(0) <= 0 is one of the original-root inequalities.
            for c in range(-bound_c, 1):
                coefficients = prefix + [a, b, c]
                if (at_integer(coefficients, -8) > 0
                        or at_integer(coefficients, -1) < 0
                        or at_integer(coefficients, middle_root) > 0):
                    continue
                if (at_quadratic_root(coefficients, -1)
                        and at_quadratic_root(coefficients, 1)):
                    deck.append(coefficients)
    return deck, list(bounds)


def audit_core_and_deletion(root):
    """Replay the independently checked core matrices and exact certificates."""
    source = json.loads((root / "local_graph_endpoint_deletion.json").read_text())
    assert source["complete"] is True
    assert len(source["candidate"]) == 3
    assert {row["previous_snapshot_id"] for row in source["candidate"]} == {197, 705, 7}
    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    z = vector(QQ, [1, 1, 1, 1, -1])
    base = vector(QQ, [1] * 5)
    core = diagonal_matrix(QQ, [14, 14, 14, 14, 18]) + z.column() * z.row()
    assert ring(core.charpoly()) == (t - 14) ** 3 * (t * t - 37 * t + 338)
    normalized = []
    for index in range(5):
        coordinate = (base if index == 0 else
                      z - vector(QQ, [2 * int(k == index - 1) for k in range(5)]))
        reduced_core = core - coordinate.column() * coordinate.row()
        polynomial = ring(reduced_core.charpoly())
        value = polynomial(2 * t + 16) / 32
        expected = ((t + 1) ** 3 * (t * t - 5) if index == 0 else
                    (t + 1) ** 2 * (t ** 3 + t * t - 5 * t + 1))
        assert value == expected
        normalized.append(value)

    def poly_from_vector(values):
        return ring([QQ(value) for value in reversed(values)])

    reports = []
    for row in source["candidate"]:
        source_id = row["previous_snapshot_id"]
        assert row["complete"] is True
        deck = row["deck"]
        assert len(deck) == row["deck_size"] == len({tuple(h) for h in deck})
        full = poly_from_vector(row["F_coefficient"])
        parent = (t + 8) ** 41 * t * full / 2
        forced = parent.gcd(parent.derivative())
        quotient, remainder = full.quo_rem((t + 1) ** 3 * (2 * t * t - 5 * t + 1))
        assert remainder == 0 and quotient.is_monic() and quotient.degree() == 12
        assert parent == poly_from_vector(row["parent"])
        assert forced == poly_from_vector(row["forced"])
        assert parent // forced == poly_from_vector(row["squarefree"])
        target = parent.derivative() // forced
        assert target == poly_from_vector(row["target"])
        for value, key in [(normalized[0], "base"),
                           (normalized[1], "four_degree24_vertices")]:
            child = (t + 8) ** 40 * t * quotient * value
            reduced, remainder = child.quo_rem(forced)
            assert remainder == 0 and child.is_monic() and child.degree() == 58
            assert reduced == poly_from_vector(row["forced_core_child"][key])
            assert row["forced_core_child"][key] in deck
        h0 = poly_from_vector(row["forced_core_child"]["base"])
        hp = poly_from_vector(row["forced_core_child"]["four_degree24_vertices"])
        assert target - h0 - 4 * hp == poly_from_vector(row["remaining_54_target"])
        report = {"source_id": source_id, "deck_size": len(deck),
                  "core_deletion_and_target_match": True,
                  "independent_deck_reconstruction": source_id in (197, 7)}
        if source_id in (197, 7):
            independent, bounds = explicit_quintic_deck(source_id)
            assert independent == deck
            report["coefficient_box_bound"] = bounds
            report["independent_deck"] = independent
        certificates = []
        for key, target_key in [("configuration", "target"),
                                ("remaining_54_configuration", "remaining_54_target")]:
            result = row[key]
            if result["status"] != "infeasible":
                continue
            certificate = [Fraction(value) for value in result["certificate"]]
            assert len(certificate) == len(row[target_key])
            values = [sum(a * b for a, b in zip(certificate, h)) for h in deck]
            margin = sum(a * Fraction(b) for a, b in zip(certificate, row[target_key]))
            assert min(values) >= 0 and margin == Fraction(result["margin"]) < 0
            assert all(value.denominator == 1 for value in values + [margin])
            certificates.append({"target": target_key,
                                 "certificate": result["certificate"],
                                 "evaluation": [int(value) for value in values],
                                 "margin": int(margin)})
        assert certificates
        report["certificate"] = certificates
        reports.append(report)
    return {"core_matrix": [list(map(int, row)) for row in core.rows()],
            "core_characteristic_polynomial": str(core.charpoly("x").factor()),
            "normalized_core_deletion": [str(value.factor()) for value in normalized],
            "candidate": reports,
            "scope": "The 705 frozen deck is checked coefficientwise but is not independently re-enumerated by this script; its independent analytic exclusion was reviewed separately."}

def main():
    root = Path(__file__).resolve().parent
    started = time.monotonic()
    spectrum = run_enum_audit(root)
    modular = run_mod4_audit(root)
    deletion = audit_core_and_deletion(root)
    source = json.loads((root / "local_graph_endpoint_spectrum.json").read_text())
    deck_source = json.loads((root / "local_graph_endpoint_deletion.json").read_text())
    retained = {tuple(row["F_coefficient"]) for row in source["polynomial"]
                if row["mod4_Euler_pass"]}
    assert retained == {tuple(row["F_coefficient"]) for row in deck_source["candidate"]}
    report = {
        "complete": True,
        "scope": "Independent audit of the conditional 730-edge, four-degree-24 endpoint only",
        "production_artifact_sha256": {
            name: hashlib.sha256((root / name).read_bytes()).hexdigest()
            for name in ["local_graph_endpoint_spectrum.json", "local_graph_endpoint_deletion.json"]
        },
        "spectrum": spectrum,
        "mod4": modular,
        "core_and_deletion": deletion,
        "retained_spectrum_and_deletion_candidate_sets_match": True,
        "manual_proof_review": {
            "status": "Previously independently reviewed and passed; not a machine proof claim",
            "claim": [
                "Frame deficit inequality and original degrees force all five class sums to vanish.",
                "The integral twelve-degree factor has root square sum 8; AM-GM forces at least four zero roots.",
                "The 705 even-lattice integer spectral projection gives an independent analytic exclusion.",
            ],
        },
        "elapsed_seconds": time.monotonic() - started,
    }
    output = root / "local_graph_endpoint_audit.json"
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"complete": True,
                      "P_count": spectrum["P_count"],
                      "Sturm_trial_count": spectrum["total_trial_count"],
                      "mod4_Euler_pattern_count": modular["independent_mod4_Euler_pattern_count"],
                      "survivor_count": modular["mod4_Euler_survivor_count"],
                      "independent_deck_size": {str(row["source_id"]): row["deck_size"]
                                                for row in deletion["candidate"]
                                                if row["independent_deck_reconstruction"]},
                      "all_core_and_certificate_checks": "passed",
                      "elapsed_seconds": report["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
