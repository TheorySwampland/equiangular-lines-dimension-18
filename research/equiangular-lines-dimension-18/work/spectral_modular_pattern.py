"""Exact mod-4 completion patterns for the factored general spectrum search.

This module does not enumerate real-rooted polynomials or mutate any existing
checkpoint.  All arithmetic uses only the Python standard library.
"""

import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import time


def full_patterns():
    """All 16384 residue vectors with the fixed top and both Euler bits.

Here h and g are binary integer polynomials in F=h^2+2*t*g^2 (mod 4).
Consequently g7=h7 and g6=h6; they are not the raw odd coefficients F/2.
"""
    result = set()
    for lower_h in range(256):
        h = [(lower_h >> index) & 1 for index in range(8)] + [1]
        square = [sum(h[index] * h[power - index]
                      for index in range(9) if 0 <= power - index < 9)
                  for power in range(18)]
        for lower_g in range(64):
            g = [(lower_g >> index) & 1 for index in range(6)] + [h[6], h[7], 1]
            ascending = [(square[power] + (2 * g[(power - 1) // 2] if power % 2 else 0)) % 4
                         for power in range(18)]
            coefficient = tuple(reversed(ascending))
            assert coefficient[:3] == (2, 1, 0)
            assert coefficient[5] % 2 == (coefficient[3] // 2) % 2
            assert coefficient[7] % 2 == (coefficient[4] // 2 + int(coefficient[3] == 2)) % 2
            result.add(coefficient)
    assert len(result) == 16384
    return result


def divide_linear(coefficient, root):
    """Synthetic division by the monic polynomial t-root over Z/4Z."""
    assert len(coefficient) >= 2
    quotient = [coefficient[0]]
    for value in coefficient[1:-1]:
        quotient.append((value + root * quotient[-1]) % 4)
    return tuple(quotient), (coefficient[-1] + root * quotient[-1]) % 4


def case_key(case):
    return case["zero"], case["plus_one"] + case["minus_one"], case["plus_one"] % 2


def build_patterns(cases):
    """Return every full R mod 4 pattern for each supplied factor case.

Modulo 4, M=t^z*(t+1)^(m-p)*(t-1)^p, where p=u mod 2.  Repeated
division by t+1 therefore covers all cached keys without millions of
separate long divisions.  No assumption about R(0),R(1),R(-1) modulo 4
is made: their integer values are nonzero but may be divisible by four.
"""
    keys = {case_key(case) for case in cases}
    cache = {key: set() for key in keys}
    wanted_zero = sorted({key[0] for key in keys})
    for full in full_patterns():
        zero_order = 0
        while zero_order < 17 and full[-1 - zero_order] == 0:
            zero_order += 1
        for zero in wanted_zero:
            if zero > zero_order:
                break
            quotient = full[:18 - zero]
            unit_order = 0
            while len(quotient) >= 2:
                key = zero, unit_order, 0
                if key in cache:
                    cache[key].add(quotient)
                key = zero, unit_order + 1, 1
                if key in cache and len(quotient) >= 3:
                    other, remainder = divide_linear(quotient, 1)
                    if remainder == 0:
                        cache[key].add(other)
                quotient, remainder = divide_linear(quotient, -1)
                if remainder:
                    break
                unit_order += 1
    patterns = []
    for case in cases:
        expected = tuple(value % 4 for value in case["prefix"])
        length = len(expected)
        candidates = {coefficient for coefficient in cache[case_key(case)]
                      if len(coefficient) == case["degree"] + 1 and coefficient[:length] == expected}
        # Multiplication by a monic M already determines this top uniquely.
        assert len(candidates) == len(cache[case_key(case)])
        patterns.append(candidates)
    return patterns


def prefix_sets(patterns, degree):
    """Position k stores the allowable first k+1 descending coefficients."""
    return [{coefficient[:index + 1] for coefficient in patterns}
            for index in range(degree + 1)]


def multiply(left, right):
    answer = [0] * (len(left) + len(right) - 1)
    for first_index, first in enumerate(left):
        for second_index, second in enumerate(right):
            answer[first_index + second_index] += first * second
    return answer


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("artifact", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    raw = args.artifact.read_bytes()
    artifact = json.loads(raw)
    cases = artifact["case"]
    started = time.monotonic()
    patterns = build_patterns(cases)
    allowed = [prefix_sets(items, case["degree"]) for items, case in zip(patterns, cases)]
    # Baseline predicate only: importing the enumerator would start Sage.
    source = ast.parse(Path(__file__).with_name("spectral_general_factor_enum.py").read_text())
    function = next(item for item in source.body
                    if isinstance(item, ast.FunctionDef) and item.name == "modular_prefix")
    namespace = {}
    exec(compile(ast.Module(body=[function], type_ignores=[]), "<baseline-modular-prefix>", "exec"), namespace)
    baseline = namespace["modular_prefix"]
    from spectral_moment_bound import moment_test
    counts = Counter()
    moment_comparison = Counter()
    extra_rejection = []
    for case_index, prefix in artifact["frontier"]:
        case = cases[case_index]
        multiplier = [1]
        for _ in range(case["plus_one"]):
            multiplier = multiply(multiplier, [1, -1])
        for _ in range(case["minus_one"]):
            multiplier = multiply(multiplier, [1, 1])
        multiplier += [0] * case["zero"]
        length = len(prefix) - 1
        known = {
            index: sum(prefix[item] * multiplier[index - item]
                       for item in range(min(index, length) + 1)
                       if 0 <= index - item < len(multiplier))
            for index in range(18 if length == case["degree"] else length + 1)
        }
        known.update({index: 0 for index in range(18 - case["zero"], 18)})
        old_pass = baseline(known)
        new_pass = tuple(value % 4 for value in prefix) in allowed[case_index][length]
        assert not new_pass or old_pass
        if old_pass:
            moment_pass = all(moment_test(prefix, case["degree"]))
            moment_comparison["old_modular_pass"] += 1
            if not moment_pass:
                moment_comparison["moment_reject"] += 1
            if not new_pass:
                moment_comparison["pattern_reject"] += 1
                moment_comparison["both_reject" if not moment_pass else "pattern_only_reject"] += 1
            if moment_pass and new_pass:
                moment_comparison["survives_both"] += 1
        if not old_pass:
            counts["old_modular_reject"] += 1
        elif not new_pass:
            counts["additional_pattern_reject"] += 1
            extra_rejection.append({"case_index": case_index, "prefix": prefix,
                                    "case": case, "full_pattern_count": len(patterns[case_index])})
        else:
            counts["survives"] += 1
    case_lookup = {(case["zero"], case["plus_one"], case["minus_one"]): index
                   for index, case in enumerate(cases)}
    for entry in artifact["polynomial"]:
        case_index = case_lookup[entry["zero_multiplicity"], entry["plus_one_multiplicity"], entry["minus_one_multiplicity"]]
        assert tuple(value % 4 for value in entry["residual_coefficient"]) in patterns[case_index]
    empty = [index for index, items in enumerate(patterns) if not items]
    result = {
        "scope": "Exact complete mod-4-and-Euler completion patterns; read-only assessment of a saved real-root enumeration frontier",
        "artifact_sha256": hashlib.sha256(raw).hexdigest(),
        "artifact_declares_complete": artifact["complete"],
        "artifact_elapsed_seconds": artifact["elapsed_seconds"],
        "full_F_pattern_count": 16384,
        "case_count": len(cases),
        "cached_multiplier_count": len({case_key(case) for case in cases}),
        "empty_case_count": len(empty),
        "empty_case_index": empty,
        "case_pattern_count": [len(items) for items in patterns],
        "total_case_pattern_count": sum(len(items) for items in patterns),
        "maximum_case_pattern_count": max(map(len, patterns)),
        "frontier_count": len(artifact["frontier"]),
        "frontier_count_by_status": dict(counts),
        "comparison_with_moment": dict(moment_comparison),
        "additional_rejection": extra_rejection,
        "emitted_polynomial_checked": len(artifact["polynomial"]),
        "elapsed_seconds": time.monotonic() - started,
        "limitation": "Pattern compatibility does not establish a real-rooted completion or a Seidel realization",
    }
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("case_pattern_count", "additional_rejection", "empty_case_index")}, indent=2))


if __name__ == "__main__":
    main()
