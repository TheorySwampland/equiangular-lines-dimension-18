"""Exact number-field refinement of only the three frozen norm profiles.

No LP, count-feasibility search, new parent exclusion, or numerical square root.
Positive comparisons carry rational-polynomial square-root certificates;
negative comparisons seek an independent odd-prime residue obstruction.
"""

import time

STARTED_CPU = time.process_time()

import hashlib
import json
from math import isqrt
from pathlib import Path
import signal

CPU_LIMIT = 7.5


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired


def fraction_vector(element, degree):
    return [[int(element[i].numerator()), int(element[i].denominator())]
            for i in range(degree)]


def evaluate_mod(coefficients, point, prime):
    value = 0
    for coefficient in reversed(coefficients):
        value = (value * point + int(coefficient)) % prime
    return value


def residue_obstruction(q, numerator, denominator):
    """A certificate suffices; absence within this finite search says nothing."""
    discriminant = int(q.discriminant())
    for prime in range(3, 258, 2):
        if any(prime % divisor == 0 for divisor in range(3, isqrt(prime) + 1, 2)):
            continue
        if discriminant % prime == 0:
            continue
        for point in range(prime):
            if evaluate_mod(q.list(), point, prime):
                continue
            top = evaluate_mod(numerator.list(), point, prime)
            bottom = evaluate_mod(denominator.list(), point, prime)
            if not top or not bottom:
                continue
            ratio = top * pow(bottom, -1, prime) % prime
            if pow(ratio, (prime - 1) // 2, prime) == prime - 1:
                return {"prime": prime, "root": point,
                        "numerator_residue": top, "denominator_residue": bottom,
                        "ratio_residue": ratio,
                        "euler_power_residue": prime - 1}
    return None


def run(result):
    from sage.all import AA, NumberField, PolynomialRing, QQ, version

    work = Path(__file__).parent
    expected = {
        "spectral_resultant_squareclass.md": "e5816caeebf6072fd0507c6f42edab1330ff4a1b20a25d840b0cd7802109b21a",
        "spectral_resultant_squareclass_profile.py": "71cba36b28709ecf1a891c3e07ba2ae45faea346c62fb99cd8f25dcc64372703",
        "spectral_resultant_squareclass_profile.json": "23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff",
        "spectral_resultant_squareclass_profile_audit.py": "fbb95b370340380479148ae62b27b65762adf4e787edb9da943d3a16e97976c4",
        "spectral_resultant_squareclass_profile_audit.json": "6849ac7fd8edaa4ef09ebc785a50592ce1e0fbf09714ca74f8cd53961c8711d9",
    }
    raw = {name: (work / name).read_bytes() for name in expected}
    assert {name: hashlib.sha256(data).hexdigest() for name, data in raw.items()} == expected
    result["input_sha256"] = expected
    result["producer_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result["sage_version"] = version()
    profile = json.loads(raw["spectral_resultant_squareclass_profile.json"])
    audit = json.loads(raw["spectral_resultant_squareclass_profile_audit.json"])
    assert profile["factor_profile_complete"]
    assert audit["audit_complete"] and audit["illustrative_example_audit_complete"]
    assert audit["artifact_sha256"]["spectral_resultant_squareclass_profile.json"] == expected["spectral_resultant_squareclass_profile.json"]
    assert [row["source_id"] for row in profile["illustrative_example"]] == [41, 61, 60]
    metadata = {row["source_id"]: row for row in profile["candidate"]}
    ring = PolynomialRing(QQ, "x")
    x = ring.gen()
    for example in profile["illustrative_example"]:
        example_started = time.process_time()
        source_id = example["source_id"]
        result["active_source_id"] = source_id
        meta = metadata[source_id]
        assert meta["high_degree_only"] and meta["simple_factor_degree"] == [3]
        record_raw = (work / example["ordinary_record_file"]).read_bytes()
        assert hashlib.sha256(record_raw).hexdigest() == example["ordinary_record_sha256"]
        result["input_sha256"][example["ordinary_record_file"]] = example["ordinary_record_sha256"]
        record = json.loads(record_raw)
        assert record["complete"] and len(record["deck"]) == example["deletion_deck_size"]
        degree = meta["distinct_eigenvalue_count"] - 1
        minimal = ring(list(reversed(meta["minimal_polynomial_descending"])))
        assert minimal.degree() == degree + 1 and minimal.is_squarefree()
        diagonal = [2 ** degree * ring(list(reversed(poly)))((x - 11) / 2)
                    for poly in record["deck"]]
        assert all(h.is_monic() and all(c.denominator() == 1 for c in h) for h in diagonal)
        assert len(example["factor_profile"]) == 1
        part = example["factor_profile"][0]
        factor = part["factor"]
        q = ring(list(reversed(factor["polynomial_descending"])))
        assert factor["simple"] and factor["multiplicity"] == 1 and q.is_irreducible()
        assert any(f == factor for f in meta["factor"])
        assert minimal % q == 0 and q.resultant(minimal.derivative()) == factor["derivative_resultant"]
        field = NumberField(q, "theta")
        theta = field.gen()
        quadratic_ring = PolynomialRing(field, "z")
        z = quadratic_ring.gen()
        values = [h(theta) for h in diagonal]
        assert [int(value.norm()) for value in values] == [row["resultant"] for row in part["diagonal"]]
        zero = [i for i, value in enumerate(values) if not value]
        assert zero == part["zero_deletion_index"] == []
        embeddings = q.roots(AA, multiplicities=False)
        assert len(embeddings) == q.degree()
        allowed = sorted(index for group in part["compatible_class"]
                         for index in group["positive_deletion_index"])
        signs = [{"deletion_index": index,
                  "projection_sign_at_increasing_real_roots":
                  [int((diagonal[index](root) / minimal.derivative()(root)).sign())
                   for root in embeddings]}
                 for index in allowed]
        assert all(row["projection_sign_at_increasing_real_roots"] == [1, 1, 1] for row in signs)
        refined = []
        comparisons = []
        for norm_index, norm_group in enumerate(part["compatible_class"]):
            classes = []
            for index in norm_group["positive_deletion_index"]:
                chosen = None
                for class_index, group in enumerate(classes):
                    representative = group["representative_deletion_index"]
                    ratio = values[index] / values[representative]
                    assert values[representative] and ratio * values[representative] == values[index]
                    polynomial = z ** 2 - ratio
                    factorization = list(polynomial.factor())
                    product = quadratic_ring.one()
                    for factor_polynomial, exponent in factorization:
                        product *= factor_polynomial ** exponent
                    assert product == polynomial
                    linear = [poly for poly, exponent in factorization if poly.degree() == 1]
                    square = bool(linear)
                    comparison = {
                        "norm_class_index": norm_index,
                        "deletion_index": index,
                        "representative_deletion_index": representative,
                        "ratio_ascending_rational_coefficient": fraction_vector(ratio, int(q.degree())),
                        "quadratic_factor_degree_and_multiplicity": [[int(poly.degree()), int(exponent)]
                                                                     for poly, exponent in factorization],
                        "is_square_in_number_field": square,
                    }
                    if square:
                        root = -linear[0][0] / linear[0][1]
                        assert root ** 2 == ratio
                        comparison["square_root_ascending_rational_coefficient"] = fraction_vector(root, int(q.degree()))
                        chosen = class_index
                    else:
                        assert len(factorization) == 1 and factorization[0][0] == polynomial
                        comparison["odd_prime_nonsquare_certificate"] = residue_obstruction(
                            q, diagonal[index], diagonal[representative])
                    comparisons.append(comparison)
                    if square:
                        break
                if chosen is None:
                    chosen = len(classes)
                    classes.append({"representative_deletion_index": index, "positive_deletion_index": []})
                classes[chosen]["positive_deletion_index"].append(index)
            for group in classes:
                group["allowed_deletion_index_with_zero"] = sorted(group["positive_deletion_index"] + zero)
            refined.append({"norm_class_index": norm_index,
                            "norm_representative_absolute_resultant": norm_group["representative_absolute_resultant"],
                            "original_positive_deletion_index": norm_group["positive_deletion_index"],
                            "number_field_class": classes,
                            "class_count": len(classes)})
        result["example"].append({
            "source_id": source_id, "complete": True,
            "deletion_deck_size": example["deletion_deck_size"],
            "ordinary_record_file": example["ordinary_record_file"],
            "ordinary_record_sha256": example["ordinary_record_sha256"],
            "factor_polynomial_descending": factor["polynomial_descending"],
            "factor_discriminant": int(q.discriminant()),
            "zero_deletion_index": zero,
            "locally_allowed_deletion_count": len(allowed),
            "exact_real_projection_sign": signs,
            "norm_class_count": len(refined),
            "number_field_class_count": sum(row["class_count"] for row in refined),
            "norm_class": refined,
            "comparison": comparisons,
            "negative_comparison_without_residue_certificate_count": sum(
                not row["is_square_in_number_field"] and row["odd_prime_nonsquare_certificate"] is None
                for row in comparisons),
            "elapsed_cpu_seconds": time.process_time() - example_started,
        })
    result["active_source_id"] = None
    result["complete"] = True


def main():
    result = {"scope": "Only frozen examples 41, 61, 60 and their 34 norm-local nonzero deletion types",
              "complete": False, "example": [], "active_source_id": None,
              "cpu_limit_seconds_including_import": CPU_LIMIT,
              "exact_algorithm": "Factor z^2-h_i(theta)/h_j(theta) over the exact Sage number field",
              "numerical_square_root_used": False,
              "linear_programs_run": False, "count_feasibility_tested": False,
              "parent_exclusions_decided": False,
              "independent_positive_certificate": "Rational polynomial square modulo q",
              "independent_negative_certificate": "Optional nonsquare residue at an odd unramified degree-one prime"}
    old_handler = signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(CPU_LIMIT - (time.process_time() - STARTED_CPU), 0.001))
    try:
        run(result)
    except BudgetExpired:
        result["interrupted_by_cpu_limit"] = True
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, old_handler)
    result["elapsed_cpu_seconds_including_import"] = time.process_time() - STARTED_CPU
    destination = Path(__file__).with_suffix(".json")
    destination.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in ("input_sha256", "example")}, indent=2))
    for example in result["example"]:
        print("EXAMPLE", example["source_id"], "norm classes", example["norm_class_count"],
              "K classes", example["number_field_class_count"], "sizes",
              [[len(group["positive_deletion_index"]) for group in norm["number_field_class"]]
               for norm in example["norm_class"]], "CPU", example["elapsed_cpu_seconds"])


if __name__ == "__main__":
    main()
