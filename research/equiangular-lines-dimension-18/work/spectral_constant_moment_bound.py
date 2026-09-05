"""Exact six-moment constant-term bound and read-only frozen-frontier audit.

The cubic Hermite majorant of log(x) at x=1,4 gives a necessary lower
threshold for |R(0)|. All per-prefix comparisons use integer arithmetic.
No enumeration module is imported or checkpoint modified.
"""

import argparse
import ast
from collections import Counter
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import time

from spectral_evaluation_pattern import filter_patterns, logarithm_interval
from spectral_modular_pattern import build_patterns
from spectral_moment_bound import moment_test, multiply, power_sum


_LOG_LOWER, _LOG_UPPER = logarithm_interval(2)
_LOG_BOUND = {
    False: (_LOG_LOWER.numerator, _LOG_LOWER.denominator),
    True: (_LOG_UPPER.numerator, _LOG_UPPER.denominator),
}


def constant_minimum_prefixes(patterns, degree):
    """Minimum nonzero |R(0)| over all compatible complete mod-4 patterns."""
    result = [{} for _ in range(degree + 1)]
    for pattern in patterns:
        residue = pattern[-1] % 4
        minimum = min(residue, 4 - residue) if residue else 4
        for length in range(1, degree + 2):
            key = pattern[:length]
            result[length - 1][key] = min(
                minimum, result[length - 1].get(key, minimum)
            )
    return result


def constant_comparison(moment, minimum):
    """Return A,B for the necessary inequality A+B*log(2) >= 0.

moment[j] is sum((2*r)**j), including moment[0] = degree.
minimum belongs to {1,2,4} and is a proved lower bound on nonzero |R(0)|.
"""
    assert minimum in (1, 2, 4)
    n, n2, n4, n6 = (moment[index] for index in (0, 2, 4, 6))
    x = 5 * n6 - 168 * n4 + 1680 * n2 - 4352 * n
    y = -n6 + 30 * n4 - 192 * n2 + 352 * n
    k = minimum.bit_length() - 1
    return 3 * x, 16 * y + 13824 * (1 - k)


@lru_cache(maxsize=4096)
def _constant_parameters(prefix, degree):
    """A bounded cache shares the six moments across deeper sibling prefixes."""
    return constant_comparison(power_sum(prefix, degree), 1)


def constant_moment_test(prefix, degree, minimum):
    """Keep unresolved logarithm intervals; reject only a certified violation."""
    assert minimum in (1, 2, 4)
    if len(prefix) < 7:
        return True
    rational, logarithmic = _constant_parameters(tuple(prefix[:7]), degree)
    logarithmic -= 13824 * (minimum.bit_length() - 1)
    numerator, denominator = _LOG_BOUND[logarithmic >= 0]
    return rational * denominator + logarithmic * numerator >= 0


def audit(artifact_path):
    raw = artifact_path.read_bytes()
    artifact = json.loads(raw)
    cases = artifact["case"]
    started = time.monotonic()
    patterns = filter_patterns(cases, build_patterns(cases))
    minimum = [
        constant_minimum_prefixes(items, case["degree"])
        for items, case in zip(patterns, cases)
    ]
    source = Path(__file__).with_name("spectral_general_factor_enum.py")
    tree = ast.parse(source.read_text())
    function = next(
        item for item in tree.body
        if isinstance(item, ast.FunctionDef) and item.name == "modular_prefix"
    )
    namespace = {}
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(source), "exec"), namespace)
    modular = namespace["modular_prefix"]

    def multiple(case):
        result = [1]
        for _ in range(case["plus_one"]):
            result = multiply(result, [1, -1])
        for _ in range(case["minus_one"]):
            result = multiply(result, [1, 1])
        return result + [0] * case["zero"]

    multipliers = [multiple(case) for case in cases]
    count = Counter()
    by_degree = {}
    rejected = []
    for index, prefix in artifact["frontier"]:
        case = cases[index]
        degree = len(prefix) - 1
        stats = by_degree.setdefault(degree, Counter())
        key = tuple(value % 4 for value in prefix)
        lower = minimum[index][degree].get(key)
        stats["frontier"] += 1
        if lower is None:
            count["prior_pattern_rejected"] += 1
            continue
        multiplier = multipliers[index]
        width = 18 if degree == case["degree"] else len(prefix)
        known = {
            j: sum(
                prefix[k] * multiplier[j - k]
                for k in range(min(j, degree) + 1)
                if 0 <= j - k < len(multiplier)
            )
            for j in range(width)
        }
        known.update({j: 0 for j in range(18 - case["zero"], 18)})
        if not modular(known):
            count["prior_modular_rejected"] += 1
            continue
        if not all(moment_test(prefix, case["degree"])):
            count["prior_moment_rejected"] += 1
            continue
        stats["baseline_retained"] += 1
        count["baseline_retained"] += 1
        if constant_moment_test(prefix, case["degree"], lower):
            stats["new_retained"] += 1
            count["new_retained"] += 1
        else:
            stats["additional_rejected"] += 1
            count["additional_rejected"] += 1
            moment = power_sum(prefix[:7], case["degree"])
            rational, logarithmic = constant_comparison(moment, lower)
            upper = rational + logarithmic * (
                _LOG_UPPER if logarithmic >= 0 else _LOG_LOWER
            )
            rejected.append({
                "case": index, "prefix": prefix, "constant_minimum": lower,
                "comparison_rational": rational,
                "comparison_logarithmic": logarithmic,
                "certified_upper_numerator": upper.numerator,
                "certified_upper_denominator": upper.denominator,
            })

    lookup = {
        (case["zero"], case["plus_one"], case["minus_one"]): index
        for index, case in enumerate(cases)
    }
    prefix_checked = active_prefix_checked = 0
    for entry in artifact["polynomial"]:
        index = lookup[entry["zero_multiplicity"],
                       entry["plus_one_multiplicity"],
                       entry["minus_one_multiplicity"]]
        residual = entry["residual_coefficient"]
        assert residual[-1]
        for length in range(3, len(residual) + 1):
            prefix = residual[:length]
            key = tuple(value % 4 for value in prefix)
            lower = minimum[index][length - 1][key]
            assert lower <= abs(residual[-1])
            assert constant_moment_test(prefix, len(residual) - 1, lower)
            prefix_checked += 1
            active_prefix_checked += length >= 7

    return {
        "scope": "Read-only fixed-node cubic logarithm majorant assessment; no enumeration or checkpoint mutation",
        "artifact": str(artifact_path),
        "artifact_sha256": hashlib.sha256(raw).hexdigest(),
        "hermite_node": [1, 4],
        "arithmetic": "integer runtime comparison, certified twenty-term rational logarithm interval",
        "frontier_count": len(artifact["frontier"]),
        "frontier_comparison": dict(count),
        "by_prefix_degree": {key: dict(value) for key, value in sorted(by_degree.items())},
        "rejected": rejected,
        "polynomial_checked": len(artifact["polynomial"]),
        "retained_prefix_checked": prefix_checked,
        "active_retained_prefix_checked": active_prefix_checked,
        "elapsed_seconds": round(time.monotonic() - started, 6),
        "status": "passed",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = audit(args.artifact)
    rendered = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered)
    print(rendered, end="")


if __name__ == "__main__":
    main()
