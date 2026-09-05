"""Certified fixed-point interval bounds for the existing deletion enumerator.

The original module and production checkpoint are never modified. This file
provides an opt-in replacement and a bounded comparison against frozen decks.
"""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import signal
import time

from sage.all import AA, QQ, PolynomialRing, RealIntervalField, binomial

from sixty_deck_second import coefficient_vector, enumerate_children, serialize_vector
from upper_spectrum import phase_one


SEED_SHA256 = "296bdcbe9678699d2599064d289c87aee9eb9909a013649af825ff5c3f72fff8"
MATHEMATICAL_FIELDS = (
    "complete", "squarefree", "initial", "node_count", "deck_size", "deck", "target", "configuration"
)


def ceil_div(numerator, denominator):
    return -((-numerator) // denominator)


def algebraic_bounds(rows, prefix):
    """Exactly the original algebraic-real bound computation."""
    lower = upper = None
    for sign, row in rows:
        bound = -sum(value * coefficient for value, coefficient in zip(row, prefix))
        if sign > 0:
            lower = bound if lower is None else max(lower, bound)
        else:
            upper = bound if upper is None else min(upper, bound)
    return int(lower.ceil()), int(upper.floor())


class FixedIntervalLevel:
    """A rigorously enclosed fixed-point copy of one immutable AA row system."""

    def __init__(self, rows, roots, precision, scale_bits):
        interval_field = RealIntervalField(precision)
        self.algebraic_rows = rows
        self.denominator = 1 << scale_bits
        self.rows = []
        root_intervals = [interval_field(root) for root in roots]
        self.root_order_certified = all(
            root_intervals[i].upper() < root_intervals[i + 1].lower()
            for i in range(len(root_intervals) - 1)
        )
        if not self.root_order_certified:
            return
        for sign, row in rows:
            endpoints = []
            for value in row:
                interval = interval_field(value)
                # exact_rational is essential: no approximate rational
                # reconstruction or binary floating-point division is used.
                lower = interval.lower().exact_rational()
                upper = interval.upper().exact_rational()
                endpoints.append((int((lower * self.denominator).floor()),
                                  int((upper * self.denominator).ceil())))
            self.rows.append((sign, endpoints))

    def exact_fallback(self, prefix, statistics, boxes, lower_lo, upper_hi):
        """Discard only rows certified strictly dominated, then use AA.

        A lower-bound maximizer has upper endpoint >= max(lower endpoints).
        An upper-bound minimizer has lower endpoint <= min(upper endpoints).
        Consequently every genuine extremizer is retained, including ties.
        """
        retained = [row for row, (sign, lo, hi) in zip(self.algebraic_rows, boxes)
                    if (hi >= lower_lo if sign > 0 else lo <= upper_hi)]
        statistics["fallback_original_row_count"] += len(self.algebraic_rows)
        statistics["fallback_evaluated_row_count"] += len(retained)
        statistics["fallback_dominated_row_count"] += len(self.algebraic_rows) - len(retained)
        return algebraic_bounds(retained, prefix)

    def bounds(self, prefix, statistics):
        statistics["bound_queries"] += 1
        if not self.root_order_certified:
            statistics["fallback_root_order"] += 1
            return algebraic_bounds(self.algebraic_rows, prefix)
        lower_lo = lower_hi = upper_lo = upper_hi = None
        boxes = []
        for sign, row in self.rows:
            sum_lo = sum_hi = 0
            for (lo, hi), coefficient in zip(row, prefix):
                if coefficient >= 0:
                    sum_lo += lo * coefficient
                    sum_hi += hi * coefficient
                else:
                    sum_lo += hi * coefficient
                    sum_hi += lo * coefficient
            bound_lo, bound_hi = -sum_hi, -sum_lo
            boxes.append((sign, bound_lo, bound_hi))
            if sign > 0:
                lower_lo = bound_lo if lower_lo is None else max(lower_lo, bound_lo)
                lower_hi = bound_hi if lower_hi is None else max(lower_hi, bound_hi)
            else:
                upper_lo = bound_lo if upper_lo is None else min(upper_lo, bound_lo)
                upper_hi = bound_hi if upper_hi is None else min(upper_hi, bound_hi)
        denominator = self.denominator
        # Conservatively retain the original AA route at an exact integer
        # endpoint as well as at a genuinely ambiguous integer boundary.
        if any(endpoint % denominator == 0
               for endpoint in (lower_lo, lower_hi, upper_lo, upper_hi)):
            statistics["fallback_integer_endpoint"] += 1
            return self.exact_fallback(prefix, statistics, boxes, lower_lo, upper_hi)
        lo_left, lo_right = ceil_div(lower_lo, denominator), ceil_div(lower_hi, denominator)
        hi_left, hi_right = upper_lo // denominator, upper_hi // denominator
        if lo_left == lo_right and hi_left == hi_right:
            statistics["interval_certified"] += 1
            return lo_left, hi_left
        statistics["fallback_ambiguous_rounding"] += 1
        return self.exact_fallback(prefix, statistics, boxes, lower_lo, upper_hi)


def enumerate_children_interval(parent, started, seconds, *, precision=128, scale_bits=96,
                                statistics=None, configuration_solver=phase_one):
    """Opt-in equivalent of sixty_deck_second.enumerate_children.

The output schema, traversal order, node accounting, initial test, and target
are unchanged. The optional configuration callback defaults to the original
exact solver; the production driver verifies its evidence independently.
Optional statistics are written separately.
"""
    assert precision >= scale_bits + 16 and scale_bits >= 32
    statistics = statistics if statistics is not None else Counter()
    for key in ("bound_queries", "fallback_root_order", "fallback_integer_endpoint",
                "interval_certified", "fallback_ambiguous_rounding",
                "fallback_original_row_count", "fallback_evaluated_row_count",
                "fallback_dominated_row_count"):
        statistics.setdefault(key, 0)
    setup_started = time.monotonic()
    squarefree = parent.radical()
    forced = parent // squarefree
    assert parent == forced * squarefree
    assert forced.is_monic()
    assert all(value.denominator() == 1 for value in forced)
    degree = squarefree.degree() - 1
    initial = [QQ(1), squarefree[degree] - QQ(11) / 2,
               squarefree[degree - 1] - QQ(11) * squarefree[degree] / 2 + QQ(179) / 4]
    assert all(value.denominator() == 1 for value in initial)
    initial = list(map(int, initial))
    levels = {}
    algebraic_levels = {}
    for level in range(2, degree + 1):
        reference = squarefree.derivative(degree - level)
        roots_with_multiplicity = sorted(reference.roots(AA, multiplicities=True))
        roots = [root for root, _ in roots_with_multiplicity]
        # This is the original enumerator's domain check. A repeated root
        # cannot arise for these derivatives of a real squarefree parent.
        assert len(roots) == level + 1
        rows = []
        for index, root in enumerate(roots):
            row = [AA(binomial(level, j) * binomial(degree, level)
                      / binomial(degree, j)) * root ** (level - j)
                   for j in range(level)]
            rows.append(((-1) ** (level - index), row))
        algebraic_levels[level] = rows
        interval_level = FixedIntervalLevel(rows, roots, precision, scale_bits)
        if any(multiplicity != 1 for _, multiplicity in roots_with_multiplicity):
            interval_level.root_order_certified = False
        levels[level] = interval_level
    statistics["setup_seconds"] = time.monotonic() - setup_started
    deck = []
    counts = Counter()

    def visit(prefix):
        if time.monotonic() - started > seconds:
            raise TimeoutError
        level = len(prefix)
        counts[level - 1] += 1
        if level > degree:
            deck.append(prefix)
            return
        lo, hi = levels[level].bounds(prefix, statistics)
        for value in range(lo, hi + 1):
            visit(prefix + [value])

    traversal_started = time.monotonic()
    valid_initial = all(sign * (sum(value * coefficient for value, coefficient
                                    in zip(row, initial[:2])) + initial[2]) >= 0
                        for sign, row in algebraic_levels[2])
    complete = True
    try:
        if valid_initial:
            visit(initial)
    except TimeoutError:
        complete = False
    statistics["traversal_seconds"] = time.monotonic() - traversal_started
    target = coefficient_vector(parent.derivative() // forced, degree)
    result = {"complete": complete,
              "parent": serialize_vector(coefficient_vector(parent)),
              "squarefree": serialize_vector(coefficient_vector(squarefree)),
              "forced": serialize_vector(coefficient_vector(forced)),
              "initial": initial, "node_count": dict(sorted(counts.items())),
              "deck_size": len(deck), "deck": deck,
              "target": serialize_vector(target)}
    configuration_started = time.monotonic()
    if complete:
        result["configuration"] = (configuration_solver(deck, target) if deck
                                   else {"status": "empty deck"})
    statistics["configuration_seconds"] = time.monotonic() - configuration_started
    return result


class BenchmarkTimeout(BaseException):
    pass


def canonical(value):
    return json.loads(json.dumps(value))


def assert_matching(result, expected):
    if result["complete"] is not True:
        raise BenchmarkTimeout
    for field in MATHEMATICAL_FIELDS:
        assert canonical(result[field]) == expected[field], field


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ids", default="30,1,197,1633,219,93")
    parser.add_argument("--seconds", type=float, default=60)
    parser.add_argument("--precision", type=int, default=128)
    parser.add_argument("--scale-bits", type=int, default=96)
    parser.add_argument("--output", default="spectral_deletion_interval.json")
    args = parser.parse_args()
    assert 0 < args.seconds <= 60
    assert Path(args.output).name == args.output and args.output.startswith("spectral_deletion_interval")
    directory = Path(__file__).resolve().parent
    seed_path = directory / "spectral_general_deletion_result.json"
    seed_raw = seed_path.read_bytes()
    assert sha256(seed_raw).hexdigest() == SEED_SHA256
    seed = json.loads(seed_raw)
    expected = {record["source_id"]: record for record in seed["candidate"]}
    identifiers = [int(value) for value in args.ids.split(",")]
    assert len(identifiers) == len(set(identifiers)) and all(i in expected for i in identifiers)
    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    records = []
    started = time.monotonic()

    def expire(signum, frame):
        raise BenchmarkTimeout

    previous_handler = signal.signal(signal.SIGALRM, expire)
    signal.setitimer(signal.ITIMER_REAL, args.seconds)
    complete = True
    interrupted_id = None
    warmup_seconds = None
    try:
        # Exclude Sage's one-time algebraic setup from both compared methods.
        warmup_started = time.monotonic()
        warmup_record = expected[30]
        warmup_parent = (t + 8) ** 41 * t * ring(list(reversed(warmup_record["F_coefficient"]))) / 2
        assert_matching(enumerate_children(warmup_parent, started, args.seconds), warmup_record)
        assert_matching(enumerate_children_interval(warmup_parent, started, args.seconds,
                        precision=args.precision, scale_bits=args.scale_bits), warmup_record)
        warmup_seconds = time.monotonic() - warmup_started
        for position, identifier in enumerate(identifiers):
            interrupted_id = identifier
            stored = expected[identifier]
            parent = (t + 8) ** 41 * t * ring(list(reversed(stored["F_coefficient"]))) / 2
            methods = ["original_AA", "certified_interval"]
            if position % 2:
                methods.reverse()
            timings = {}
            profiling = Counter()
            results = {}
            for method in methods:
                method_started = time.monotonic()
                if method == "original_AA":
                    result = enumerate_children(parent, started, args.seconds)
                else:
                    result = enumerate_children_interval(parent, started, args.seconds,
                                precision=args.precision, scale_bits=args.scale_bits,
                                statistics=profiling)
                timings[method] = time.monotonic() - method_started
                assert_matching(result, stored)
                results[method] = result
            assert canonical(results["original_AA"]) == canonical(results["certified_interval"])
            record = {
                "source_id": identifier,
                "F_coefficient": stored["F_coefficient"],
                "distinct_eigenvalue_count": stored["distinct_eigenvalue_count"],
                "execution_order": methods,
                "deck_size": stored["deck_size"],
                "node_count": stored["node_count"],
                "configuration_status": stored["configuration"]["status"],
                "all_mathematical_fields_match_frozen_and_original": True,
                "deck_and_target_sha256": sha256(json.dumps([stored["deck"], stored["target"]], separators=(",", ":")).encode()).hexdigest(),
                "seconds": timings,
                "speedup": timings["original_AA"] / timings["certified_interval"],
                "interval_statistics": dict(profiling),
            }
            records.append(record)
            print(identifier, "match", record["deck_size"], "speedup", round(record["speedup"], 3),
                  "interval", profiling["interval_certified"], "of", profiling["bound_queries"], flush=True)
        interrupted_id = None
    except BenchmarkTimeout:
        complete = False
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous_handler)
    original_total = sum(record["seconds"]["original_AA"] for record in records)
    interval_total = sum(record["seconds"]["certified_interval"] for record in records)
    report = {
        "scope": "Opt-in performance prototype; no production enumerator/checkpoint modified",
        "complete": complete,
        "frozen_seed_file": seed_path.name,
        "frozen_seed_sha256": SEED_SHA256,
        "requested_ids": identifiers,
        "completed_comparison_count": len(records),
        "interrupted_id": interrupted_id,
        "interval_precision_bits": args.precision,
        "fixed_denominator_bits": args.scale_bits,
        "integer_endpoint_policy": "fallback to original AA even at exact integer endpoints; discard only interval-certified strictly dominated rows",
        "unmeasured_warmup_seconds": warmup_seconds,
        "record": records,
        "summed_original_seconds": original_total,
        "summed_interval_seconds": interval_total,
        "summed_speedup": original_total / interval_total if interval_total else None,
        "elapsed_seconds": time.monotonic() - started,
    }
    (directory / args.output).write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "record"}, indent=2), flush=True)


if __name__ == "__main__":
    main()
