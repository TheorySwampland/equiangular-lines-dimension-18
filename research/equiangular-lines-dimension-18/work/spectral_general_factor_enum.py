"""Exact general spectral enumeration after removing roots 0, 1, and -1.

The independent factor bound reduces the residual degree from 17 to at most 13.
This program includes nonintegral spectra and is equivalent to the unfactored
necessary-polynomial search. Checkpoints are saved every 60 seconds.
"""

import argparse
from collections import Counter
import json
from pathlib import Path
import time

from sage.all import AA, QQ, PolynomialRing, binomial
from spectral_evaluation_pattern import filter_patterns
from spectral_moment_bound import moment_test
from spectral_modular_pattern import build_patterns, prefix_sets


SCOPE = (
    "All degree-17 integer polynomials F with leading coefficients [2,-7,-4], "
    "all roots real, and F modulo 2 a square; necessary general 59-line spectra"
)
STRONG_SCOPE = (
    "All degree-17 integer polynomials F with leading coefficients [2,-7,-4], "
    "all roots real, F=h^2+2*t*g^2 modulo 4, and both 59-order Euler coefficient "
    "congruences; necessary general 59-line spectra"
)
STRATEGY = "exact derivative interlacing after removing all roots 0,1,-1"


def modular_prefix(known):
    """Necessary mod-4 and Euler conditions, only when every input is known.

    Keys are descending coefficient indices of the full degree-17 F. The
    omitted coefficients are unknown, not zero.
    """
    for index, value in known.items():
        if index % 2 == 0 and value % 2:
            return False
    for index in range(1, 18, 2):
        if index not in known:
            continue
        power = 17 - index
        pairs = [
            (17 - 2 * first, 17 - 2 * (power - first))
            for first in range(9) if 0 <= power - first <= 8
        ]
        if any(first not in known or second not in known for first, second in pairs):
            continue
        square_coefficient = sum((known[first] % 2) * (known[second] % 2)
                                 for first, second in pairs)
        if (known[index] - square_coefficient) % 4:
            return False
    if all(index in known for index in (3, 5)):
        if (known[5] - known[3] // 2) % 2:
            return False
    if all(index in known for index in (3, 4, 7)):
        if (known[7] - known[4] // 2 - int(known[3] % 4 == 2)) % 2:
            return False
    return True


def square_patterns(degree, zero, unit):
    """Integer bit masks for R mod 2, with F=t^zero*(t+1)^unit*R a square."""
    first = zero % 2
    second = unit % 2
    remaining = degree - 1 - first - second
    if remaining < 0 or remaining % 2:
        return []
    half_degree = remaining // 2
    result = []
    for tail in range(2**half_degree):
        half = 2**half_degree + tail
        square = sum(((half >> bit) & 1) << (2 * bit)
                     for bit in range(half_degree + 1))
        square <<= first
        if second:
            square ^= square << 1
        result.append(square)
    return result


def initial_cases():
    result = []
    for zero in range(17):
        maximum = min(17 - zero, (324 * zero + 317) // 118)
        for degree in range(1, maximum + 1):
            unit = 17 - zero - degree
            for plus in range(unit + 1):
                minus = unit - plus
                trace = QQ(7) / 2 - plus + minus
                square = QQ(65) / 4 - unit
                if degree * square < trace * trace:
                    continue
                if degree == 1:
                    if trace * trace != square:
                        continue
                    prefix = [2, int(-2 * trace)]
                else:
                    second = trace * trace - square
                    assert second.denominator() == 1
                    prefix = [2, int(-2 * trace), int(second)]
                patterns = square_patterns(degree, zero, unit)
                bits = 0
                for value in prefix:
                    bits = 2 * bits + value % 2
                if not any(pattern >> (degree - len(prefix) + 1) == bits for pattern in patterns):
                    continue
                result.append({
                    "zero": zero, "plus_one": plus, "minus_one": minus,
                    "degree": degree, "prefix": prefix,
                })
    return sorted(result, key=lambda item: (
        item["degree"], item["zero"], item["plus_one"], item["minus_one"]
    ))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=60)
    parser.add_argument("--resume", type=Path)
    parser.add_argument("--strengthen", action="store_true",
                        help="Migrate an existing frontier to audited mod-4 and Euler necessary conditions")
    parser.add_argument("--compare", type=Path, help="Check any overlap with an independent partial run")
    args = parser.parse_args()
    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    cases = initial_cases()
    assert max(case["degree"] for case in cases) <= 13
    ratios = {
        (order, degree): [QQ(binomial(degree, index)) / binomial(order, index)
                          for index in range(degree + 1)]
        for order in range(2, 14)
        for degree in range(2, order + 1)
    }
    multipliers = [
        t ** case["zero"] * (t - 1) ** case["plus_one"] * (t + 1) ** case["minus_one"]
        for case in cases
    ]
    multiplier_coefficients = [
        [int(value) for value in reversed(poly.list())] for poly in multipliers
    ]
    allowed_prefixes = []
    for case in cases:
        degree = case["degree"]
        patterns = square_patterns(degree, case["zero"], case["plus_one"] + case["minus_one"])
        allowed_prefixes.append([
            {pattern >> (degree - length) for pattern in patterns}
            for length in range(degree + 1)
        ])
    counts = Counter()
    completed = []
    frontier = [[index, case["prefix"]] for index, case in reversed(list(enumerate(cases)))]
    previous_seconds = 0.0
    block_nodes = Counter()
    block_tracking_started = 0.0
    strengthened = args.strengthen
    discarded_on_migration = 0
    modular_pruned = 0
    moment_pruned = Counter()
    moment_tracking_started = 0.0
    pattern_pruned = 0
    pattern_tracking_started = 0.0
    evaluation_pattern_tracking_started = 0.0
    if args.resume:
        saved = json.loads(args.resume.read_text())
        assert saved["scope"] in (SCOPE, STRONG_SCOPE) and saved["strategy"] == STRATEGY and not saved["complete"]
        strengthened = strengthened or saved["scope"] == STRONG_SCOPE
        assert saved["case"] == cases
        counts.update({int(key): value for key, value in saved["node_count"].items()})
        completed = saved["polynomial"]
        frontier = saved["frontier"]
        previous_seconds = saved["elapsed_seconds"]
        block_nodes.update({int(key): value for key, value in saved.get("tracked_block_node_count", {}).items()})
        block_tracking_started = saved.get("block_tracking_started_at_elapsed", previous_seconds)
        discarded_on_migration = saved.get("discarded_polynomials_on_strengthening", 0)
        modular_pruned = saved.get("modular_pruned_nodes", 0)
        moment_pruned.update(saved.get("moment_pruned_nodes", {}))
        moment_tracking_started = saved.get("moment_tracking_started_at_elapsed", previous_seconds)
        pattern_pruned = saved.get("pattern_pruned_nodes", 0)
        pattern_tracking_started = saved.get("pattern_tracking_started_at_elapsed", previous_seconds)
        evaluation_pattern_tracking_started = saved.get(
            "evaluation_pattern_tracking_started_at_elapsed", previous_seconds
        )
    if strengthened:
        modular_patterns = build_patterns(cases)
        modular_patterns = filter_patterns(cases, modular_patterns)
        allowed_modular_prefixes = [
            prefix_sets(patterns, case["degree"])
            for patterns, case in zip(modular_patterns, cases)
        ]
        retained = [
            entry for entry in completed
            if modular_prefix(dict(enumerate(entry["coefficient"])))
        ]
        discarded_on_migration += len(completed) - len(retained)
        completed = retained
    scope = STRONG_SCOPE if strengthened else SCOPE
    seen = {tuple(entry["coefficient"]) for entry in completed}
    started = time.monotonic()
    reported = started
    checkpointed = started
    partial_path = Path(__file__).with_name(
        "spectral_general_strong.partial.json" if strengthened else "spectral_general_factor.partial.json"
    )

    def save(complete):
        result = {
            "complete": complete,
            "scope": scope,
            "strategy": STRATEGY,
            "factor_bound": "spectral_factor_bound.md, independently reviewed in spectral-factor-audit.md",
            "arithmetic": "Sage AA exact algebraic real roots and exact integer bounds",
            "node_count": dict(sorted(counts.items())),
            "polynomial_count": len(completed),
            "elapsed_seconds": previous_seconds + time.monotonic() - started,
            "case_count": len(cases),
            "case": cases,
            "tracked_block_node_count": dict(sorted(block_nodes.items())),
            "block_tracking_started_at_elapsed": block_tracking_started,
            "discarded_polynomials_on_strengthening": discarded_on_migration,
            "modular_pruned_nodes": modular_pruned,
            "moment_pruned_nodes": dict(moment_pruned),
            "moment_tracking_started_at_elapsed": moment_tracking_started,
            "moment_pruning": "exact integer Newton sums, Hankel PSD, and root-interval-localized PSD",
            "pattern_pruned_nodes": pattern_pruned,
            "pattern_tracking_started_at_elapsed": pattern_tracking_started,
            "pattern_pruning": "complete mod-4 and Euler residual patterns filtered by two integer-evaluation bounds; enabled only in strong scope",
            "evaluation_pattern_count": sum(map(len, modular_patterns)) if strengthened else 0,
            "evaluation_pattern_tracking_started_at_elapsed": evaluation_pattern_tracking_started,
            "polynomial": completed,
        }
        if not complete:
            result["frontier"] = frontier
        path = Path(__file__).with_name("spectral_general_enum.json") if complete else partial_path
        temporary = path.with_suffix(path.suffix + ".tmp")
        temporary.write_text(json.dumps(result, indent=2) + "\n")
        temporary.replace(path)
        return result, path

    save(False)
    try:
        while frontier and time.monotonic() - started < args.seconds:
            case_index, coefficients = frontier.pop()
            case = cases[case_index]
            order = case["degree"]
            degree = len(coefficients) - 1
            counts[degree] += 1
            block_nodes[case_index] += 1
            if strengthened:
                residue = tuple(value % 4 for value in coefficients)
                if residue not in allowed_modular_prefixes[case_index][degree]:
                    pattern_pruned += 1
                    continue
                multiplier = multiplier_coefficients[case_index]
                width = 18 if degree == order else len(coefficients)
                known = {
                    index: sum(
                        coefficients[item] * multiplier[index - item]
                        for item in range(min(index, degree) + 1)
                        if 0 <= index - item < len(multiplier)
                    )
                    for index in range(width)
                }
                known.update({index: 0 for index in range(18 - case["zero"], 18)})
                if not modular_prefix(known):
                    modular_pruned += 1
                    continue
            hankel, localized = moment_test(coefficients, order)
            if not (hankel and localized):
                moment_pruned["hankel" if not hankel else "localized"] += 1
                continue
            if degree == 1:
                current = ring(list(reversed(coefficients)))
                critical = [-QQ(coefficients[1]) / 2]
            else:
                current = ring(list(reversed([
                    QQ(value) * ratios[order, degree][index]
                    for index, value in enumerate(coefficients)
                ])))
                roots = current.roots(AA, multiplicities=True)
                critical = sorted(root for root, multiplicity in roots for _ in range(multiplicity))
                assert len(critical) == degree
            if degree == order:
                if current(0) and current(1) and current(-1):
                    full = multipliers[case_index] * current
                    full_coefficient = [int(value) for value in reversed(full.list())]
                    assert full.degree() == 17 and full_coefficient[:3] == [2, -7, -4]
                    assert all(full_coefficient[index] % 2 == 0 for index in range(0, 18, 2))
                    key = tuple(full_coefficient)
                    assert key not in seen
                    seen.add(key)
                    completed.append({
                        "coefficient": full_coefficient,
                        "factor": str(full.factor()),
                        "zero_multiplicity": case["zero"],
                        "plus_one_multiplicity": case["plus_one"],
                        "minus_one_multiplicity": case["minus_one"],
                        "residual_coefficient": coefficients,
                    })
            else:
                next_degree = degree + 1
                primitive = current.integral() * next_degree
                scale = binomial(order, next_degree)
                lower = []
                upper = []
                for index, root in enumerate(critical, 1):
                    endpoint = -primitive(root) * scale
                    if (next_degree - index) % 2 == 0:
                        lower.append(endpoint)
                    else:
                        upper.append(endpoint)
                lower_bound = int(max(lower).ceil())
                upper_bound = int(min(upper).floor())
                bits = 0
                for value in coefficients:
                    bits = 2 * bits + value % 2
                parities = [
                    bit for bit in (0, 1)
                    if 2 * bits + bit in allowed_prefixes[case_index][next_degree]
                ]
                if parities:
                    step = 1 if len(parities) == 2 else 2
                    if step == 2:
                        lower_bound += (parities[0] - lower_bound) % 2
                    values = range(lower_bound, upper_bound + 1, step)
                    frontier.extend([case_index, coefficients + [value]] for value in reversed(values))
            now = time.monotonic()
            if now - reported >= 10:
                print(json.dumps({
                    "elapsed_seconds": round(previous_seconds + now - started, 3),
                    "node_count": dict(sorted(counts.items())),
                    "polynomial_count": len(completed),
                    "frontier_count": len(frontier),
                    "active_case": case,
                    "active_case_index": case_index,
                    "active_case_tracked_nodes": block_nodes[case_index],
                }), flush=True)
                reported = now
            if now - checkpointed >= 60:
                save(False)
                checkpointed = time.monotonic()
    except KeyboardInterrupt:
        # The last checkpoint is a complete frontier boundary. Do not overwrite
        # it using a state interrupted partway through processing one node.
        print("Interrupted: resume the last complete checkpoint.", flush=True)
        return
    complete = not frontier
    result, path = save(complete)
    if args.compare:
        other = json.loads(args.compare.read_text())
        assert other["scope"] in (SCOPE, STRONG_SCOPE)
        other_set = {
            tuple(entry["coefficient"]) for entry in other["polynomial"]
            if not strengthened or modular_prefix(dict(enumerate(entry["coefficient"])))
        }
        if complete:
            assert other_set <= seen
            print("Independent partial-run inclusion:", len(other_set), "polynomials", flush=True)
        else:
            print("Independent partial-run overlap:", len(other_set & seen), "polynomials", flush=True)
    print(json.dumps({
        key: value for key, value in result.items() if key not in ("polynomial", "frontier", "case")
    }, indent=2), flush=True)
    print("Result:", path.name, flush=True)


if __name__ == "__main__":
    main()
