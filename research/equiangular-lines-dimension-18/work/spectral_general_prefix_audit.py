"""Replay the bounded, read-only audit of the strengthened spectral enumerator.

This preserves the checks previously executed during the code review; it does
not run Sage or resume an enumeration. All dependencies are standard-library.

The weak artifact must be the checkpoint used for strengthening, or an earlier
checkpoint whose completed output is covered by the supplied strong artifact.
The checks compare completed outputs, not the completeness of the partial run.

From the research-unit directory:
    UV_CACHE_DIR=/private/tmp/lacia-uv-cache uv run python work/spectral_general_prefix_audit.py

Use --weak and --strong to select another compatible pair of saved artifacts.
The original review checked 16,735 full predicates, 7,397 retained prefixes,
13,160 synthetic convolution prefixes, and all 143 pattern parameter cases.
The independent pattern audit counted 622,594 prefix iterations; each iteration
also checked both possible next bits whenever an extension was possible.

This file was saved after those checks passed, without rerunning them.
"""

import argparse
import ast
import json
from pathlib import Path
from random import Random


BASE = Path(__file__).resolve().parent


def read_functions(path, names, namespace=None):
    """Read selected pure functions without importing or running the module."""
    if namespace is None:
        namespace = {}
    tree = ast.parse(path.read_text())
    selected = [
        node for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name in names
    ]
    exec(
        compile(ast.Module(body=selected, type_ignores=[]), str(path), "exec"),
        namespace,
    )
    return namespace


def audit_predicate_and_convolution(weak, strong, check, multiply, mod4):
    accepted = 0
    for row in weak["polynomial"] + strong["polynomial"]:
        a = row["coefficient"]
        expected = (
            mod4(a[::-1]) == ([], [])
            and (a[5] - a[3] // 2) % 2 == 0
            and (a[7] - a[4] // 2 - int(a[3] % 4 == 2)) % 2 == 0
        )
        assert check(dict(enumerate(a))) == expected
        accepted += expected

    def multiplier(case):
        # Convolution has the same implementation for ascending or descending
        # arrays; here all arrays are descending coefficient arrays.
        p = [1]
        for _ in range(case["plus_one"]):
            p = multiply(p, [1, -1])
        for _ in range(case["minus_one"]):
            p = multiply(p, [1, 1])
        return p + [0] * case["zero"]

    def known_prefix(coefficient, multiple, degree, order, zero):
        width = 18 if degree == order else len(coefficient)
        known = {
            index: sum(
                coefficient[item] * multiple[index - item]
                for item in range(min(index, degree) + 1)
                if 0 <= index - item < len(multiple)
            )
            for index in range(width)
        }
        known.update({index: 0 for index in range(18 - zero, 18)})
        return known

    prefix_checked = 0
    for row in strong["polynomial"]:
        coefficient = row["coefficient"]
        residual = row["residual_coefficient"]
        order = len(residual) - 1
        case = {
            "zero": row["zero_multiplicity"],
            "plus_one": row["plus_one_multiplicity"],
            "minus_one": row["minus_one_multiplicity"],
        }
        multiple = multiplier(case)
        assert multiply(multiple, residual) == coefficient
        for width in range(min(3, len(residual)), len(residual) + 1):
            known = known_prefix(
                residual[:width], multiple, width - 1, order, case["zero"]
            )
            assert all(coefficient[index] == value for index, value in known.items())
            assert check(known)
            prefix_checked += 1

    convolution_checked = 0
    random = Random(5901704)
    for case in strong["case"]:
        order = case["degree"]
        multiple = multiplier(case)
        for _ in range(8):
            residual = case["prefix"] + [
                random.randint(-9, 9)
                for _ in range(order + 1 - len(case["prefix"]))
            ]
            coefficient = multiply(multiple, residual)
            assert len(coefficient) == 18
            for width in range(len(case["prefix"]), len(residual) + 1):
                known = known_prefix(
                    residual[:width], multiple, width - 1, order, case["zero"]
                )
                assert all(coefficient[index] == value for index, value in known.items())
                convolution_checked += 1

    return {
        "full_predicate_checked": len(weak["polynomial"]) + len(strong["polynomial"]),
        "accepted_full_predicate": accepted,
        "strong_polynomial_count": len(strong["polynomial"]),
        "retained_prefix_checked": prefix_checked,
        "synthetic_convolution_prefix_checked": convolution_checked,
        "case_count": len(strong["case"]),
        "status": "passed",
    }


def audit_migration(weak, strong, check):
    weak_retained = {
        tuple(entry["coefficient"])
        for entry in weak["polynomial"]
        if check(dict(enumerate(entry["coefficient"])))
    }
    strong_retained = {tuple(entry["coefficient"]) for entry in strong["polynomial"]}
    assert weak_retained <= strong_retained
    return {
        "weak_count": len(weak["polynomial"]),
        "weak_retained_by_strong": len(weak_retained),
        "strong_count": len(strong_retained),
        "missing_weak_retained": len(weak_retained - strong_retained),
        "discarded_on_migration": strong["discarded_polynomials_on_strengthening"],
        "weak_elapsed": weak["elapsed_seconds"],
        "strong_elapsed": strong["elapsed_seconds"],
        "case_arrays_equal": weak["case"] == strong["case"],
        "status": "passed",
    }


def audit_square_patterns(square_patterns):
    """Independent exhaustive GF(2) check of the residual parity patterns."""
    def multiply(a, b):
        result = 0
        while b:
            if b & 1:
                result ^= a
            a <<= 1
            b >>= 1
        return result

    odd_powers = sum(1 << power for power in range(1, 18, 2))
    cases = patterns = prefix_checks = 0
    for degree in range(1, 14):
        for zero in range(18 - degree):
            unit = 17 - zero - degree
            multiplier = 1
            for _ in range(unit):
                multiplier = multiply(multiplier, 3)
            multiplier <<= zero
            independent = {
                mask for mask in range(1 << (degree - 1), 1 << degree)
                if not (multiply(multiplier, mask) & odd_powers)
            }
            generated = square_patterns(degree, zero, unit)
            assert len(generated) == len(set(generated)), (degree, zero, unit, "duplicate")
            assert set(generated) == independent, (degree, zero, unit, "patterns")
            allowed = [
                {pattern >> (degree - length) for pattern in generated}
                for length in range(degree + 1)
            ]
            for mask in range(1 << (degree - 1), 1 << degree):
                for length in range(1, degree + 2):
                    coefficient = [
                        (mask >> bit) & 1
                        for bit in range(degree, degree - length, -1)
                    ]
                    bits = 0
                    for value in coefficient:
                        bits = 2 * bits + value
                    assert bits == mask >> (degree - length + 1)
                    direct = any(
                        candidate >> (degree - length + 1) == bits
                        for candidate in independent
                    )
                    assert (bits in allowed[length - 1]) == direct
                    if length <= degree:
                        for bit in (0, 1):
                            direct_extension = any(
                                candidate >> (degree - length) == 2 * bits + bit
                                for candidate in independent
                            )
                            assert (2 * bits + bit in allowed[length]) == direct_extension
                    prefix_checks += 1
            cases += 1
            patterns += len(generated)
    return {
        "cases": cases,
        "square_patterns": patterns,
        "prefix_checks": prefix_checks,
        "status": "passed",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weak", type=Path, default=BASE / "spectral_general_factor.partial.json")
    parser.add_argument("--strong", type=Path, default=BASE / "spectral_general_strong.partial.json")
    args = parser.parse_args()
    namespace = read_functions(
        BASE / "spectral_general_factor_enum.py", {"modular_prefix", "square_patterns"}
    )
    read_functions(
        BASE / "spectral_mod4.py", {"multiply_polynomial", "norm_obstruction"}, namespace
    )
    weak = json.loads(args.weak.read_text())
    strong = json.loads(args.strong.read_text())
    result = {
        "weak_source": str(args.weak),
        "strong_source": str(args.strong),
        "predicate_and_convolution": audit_predicate_and_convolution(
            weak, strong, namespace["modular_prefix"],
            namespace["multiply_polynomial"], namespace["norm_obstruction"],
        ),
        "migration": audit_migration(weak, strong, namespace["modular_prefix"]),
        "square_pattern": audit_square_patterns(namespace["square_patterns"]),
        "scope_limit": "No claim of completeness for either partial enumeration",
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
