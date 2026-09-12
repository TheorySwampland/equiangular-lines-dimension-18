#!/usr/bin/env python3
"""Audit the 44 candidate characteristic polynomials in arXiv-2206.04267v2.

The input is the version-locked author source archive in ``input/``.  This
module deliberately uses only the Python standard library: it extracts the
five candidates in Theorem ``thm:candpols`` and the 39 entries in
``tab:39polydim18``, expands the integer polynomials, and checks the basic
necessary conditions quoted in the paper.

Run from the research-unit root, for example::

    python3 scripts/audit_candidate_polynomials.py

The checks are not a reimplementation of the paper's infeasibility
certificates.  They audit the candidate list and the elementary constraints
from the candidate-enumeration section.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence


EXPECTED_SHA256 = (
    "13be0006e252e1635b287c291990b315b8ec3d436ceba9ece489285bfe7d03e7"
)
EXPECTED_CANDIDATE_COUNT = 44
EXPECTED_TABLE_COUNT = 39
EXPECTED_THEOREM_COUNT = 5
EXPECTED_DEGREE = 60
EXPECTED_TRACE = 0
EXPECTED_TRACE_SQUARE = 60 * 59
EXPECTED_PHI_DEGREE = 12
EXPECTED_PHI_TOP = (1, -144, 9486)
EXPECTED_SHIFTED_TOP = (1, -156, 11136)


class AuditError(AssertionError):
    """Raised when source extraction or an invariant check fails."""


def fail(message: str) -> None:
    raise AuditError(message)


# Polynomials are represented by integer coefficients in ascending degree:
# [constant, x, x^2, ...].  This keeps all operations exact and dependency
# free.
Poly = tuple[int, ...]


def trim(p: Sequence[int]) -> Poly:
    values = list(p)
    while len(values) > 1 and values[-1] == 0:
        values.pop()
    return tuple(values)


def add_poly(a: Sequence[int], b: Sequence[int]) -> Poly:
    out = [0] * max(len(a), len(b))
    for i, value in enumerate(a):
        out[i] += value
    for i, value in enumerate(b):
        out[i] += value
    return trim(out)


def mul_poly(a: Sequence[int], b: Sequence[int]) -> Poly:
    out = [0] * (len(a) + len(b) - 1)
    for i, av in enumerate(a):
        for j, bv in enumerate(b):
            out[i + j] += av * bv
    return trim(out)


def pow_poly(base: Sequence[int], exponent: int) -> Poly:
    if exponent < 0:
        fail(f"negative polynomial exponent {exponent}")
    result: Poly = (1,)
    factor = trim(base)
    n = exponent
    while n:
        if n & 1:
            result = mul_poly(result, factor)
        factor = mul_poly(factor, factor)
        n >>= 1
    return result


def degree(p: Sequence[int]) -> int:
    return len(trim(p)) - 1


def descending(p: Sequence[int]) -> tuple[int, ...]:
    return tuple(reversed(trim(p)))


def parse_factor_body(body: str) -> Poly:
    """Parse a parenthesized integer polynomial such as ``x^3-39x^2+1``."""

    compact = re.sub(r"\s+", "", body)
    if not compact:
        fail("empty polynomial factor")
    # Splitting immediately before a sign preserves signs in coefficients.
    terms = [term for term in re.split(r"(?=[+-])", compact) if term]
    coefficients: dict[int, int] = {}
    for term in terms:
        match = re.fullmatch(r"([+-]?)(\d*)(?:x(?:\^(\d+))?)?", term)
        if match is None:
            fail(f"cannot parse factor term {term!r} in {body!r}")
        sign_text, digits, exponent_text = match.groups()
        has_x = "x" in term
        if not has_x and not digits:
            fail(f"term has no coefficient or x: {term!r}")
        sign = -1 if sign_text == "-" else 1
        if has_x:
            exponent = int(exponent_text) if exponent_text is not None else 1
            magnitude = int(digits) if digits else 1
        else:
            exponent = 0
            magnitude = int(digits)
        coefficients[exponent] = coefficients.get(exponent, 0) + sign * magnitude
    if not coefficients:
        fail(f"no terms in factor {body!r}")
    max_degree = max(coefficients)
    result = [0] * (max_degree + 1)
    for exponent, coefficient in coefficients.items():
        result[exponent] = coefficient
    return trim(result)


_FACTOR_RE = re.compile(r"\(([^()]*)\)\s*(?:\^(?:\{(\d+)\}|(\d+)))?")


def parse_factor_expression(expression: str) -> Poly:
    """Parse a product of parenthesized factors from the paper's TeX."""

    # Candidate lines contain only a product after extraction.  Permit the
    # harmless TeX spacing commands that can occur between factors.
    text = expression.replace(r"\,", " ").replace(r"\;", " ")
    text = text.replace(r"\!", " ").replace("~", " ")
    factors: list[tuple[Poly, int]] = []
    cursor = 0
    for match in _FACTOR_RE.finditer(text):
        gap = text[cursor : match.start()]
        if gap.strip(" \\,$."):
            fail(f"unexpected text {gap!r} in candidate expression {expression!r}")
        body, braced_exponent, bare_exponent = match.groups()
        exponent_text = braced_exponent or bare_exponent
        exponent = int(exponent_text) if exponent_text is not None else 1
        factors.append((parse_factor_body(body), exponent))
        cursor = match.end()
    tail = text[cursor:]
    if tail.strip(" \\,$."):
        fail(f"unexpected trailing text {tail!r} in {expression!r}")
    if not factors:
        fail(f"no factors found in candidate expression {expression!r}")
    result: Poly = (1,)
    for factor, exponent in factors:
        result = mul_poly(result, pow_poly(factor, exponent))
    return result


def exact_division(dividend: Sequence[int], divisor: Sequence[int]) -> tuple[Poly, Poly]:
    """Return quotient and remainder for integer polynomial long division."""

    numerator = list(trim(dividend))
    denominator = list(trim(divisor))
    if denominator == [0]:
        fail("division by zero polynomial")
    if len(numerator) < len(denominator):
        return (0,), trim(numerator)
    quotient = [0] * (len(numerator) - len(denominator) + 1)
    den_lead = denominator[-1]
    while len(numerator) >= len(denominator) and any(numerator):
        shift = len(numerator) - len(denominator)
        lead = numerator[-1]
        if lead % den_lead:
            # Keep a useful exact remainder rather than silently using a
            # rational quotient; all divisions used by this audit are exact.
            return trim(quotient), trim(numerator)
        multiple = lead // den_lead
        quotient[shift] += multiple
        for i, coefficient in enumerate(denominator):
            numerator[i + shift] -= multiple * coefficient
        numerator = list(trim(numerator))
    return trim(quotient), trim(numerator)


def substitute_minus_one(p: Sequence[int]) -> Poly:
    """Return ``p(x-1)`` exactly, for a polynomial in ascending form."""

    result = [0] * len(p)
    for source_degree, coefficient in enumerate(p):
        if coefficient == 0:
            continue
        for target_degree in range(source_degree + 1):
            result[target_degree] += (
                coefficient
                * math.comb(source_degree, target_degree)
                * (-1) ** (source_degree - target_degree)
            )
    return trim(result)


def p_adic_divisibility(value: int, base: int, exponent: int) -> bool:
    modulus = base**exponent
    return value % modulus == 0


def source_text_and_digest(source_archive: Path) -> tuple[str, str]:
    raw = source_archive.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    with gzip.GzipFile(fileobj=__import__("io").BytesIO(raw)) as stream:
        source = stream.read().decode("utf-8")
    return source, digest


def line_number(source: str, position: int) -> int:
    return source.count("\n", 0, position) + 1


@dataclass(frozen=True)
class Candidate:
    ordinal: int
    origin: str
    line: int
    expression: str
    polynomial: Poly

    @property
    def coefficients_descending(self) -> tuple[int, ...]:
        return descending(self.polynomial)


def candidate_lines(source: str, block_start: int, block_end: int) -> list[tuple[int, str]]:
    """Extract lines beginning at ``(x+5)`` inside a bounded TeX region."""

    block = source[block_start:block_end]
    result: list[tuple[int, str]] = []
    for relative_offset, line in enumerate(block.splitlines(keepends=True)):
        factor_start = line.find("(x+5)")
        if factor_start < 0:
            continue
        expression = line[factor_start:]
        # Table lines terminate inside a math span; theorem lines use either
        # ``\\`` or a closing ``$``.  Remove only line-level TeX punctuation.
        expression = expression.split("$", 1)[0]
        expression = expression.split(r"\\", 1)[0]
        expression = expression.rstrip(" ,.$\\")
        absolute_offset = block_start + sum(
            len(previous) for previous in block.splitlines(keepends=True)[:relative_offset]
        )
        result.append((line_number(source, absolute_offset + factor_start), expression))
    return result


def extract_candidates(source: str) -> tuple[list[Candidate], list[Candidate], list[Candidate]]:
    theorem_label = r"\label{thm:candpols}"
    theorem_start = source.index(theorem_label)
    theorem_end = source.index(r"\end{thm}", theorem_start)
    theorem_raw = candidate_lines(source, theorem_start, theorem_end)
    if len(theorem_raw) != EXPECTED_THEOREM_COUNT:
        fail(
            f"expected {EXPECTED_THEOREM_COUNT} theorem candidates, found {len(theorem_raw)}"
        )

    table_begin = source.index(r"\begin{longtable}{l}", theorem_end)
    table_caption = r"\caption{Candidate characteristic polynomials of Theorem~\ref{thm:candpols}"
    table_end = source.index(table_caption, table_begin)
    table_raw = candidate_lines(source, table_begin, table_end)
    if len(table_raw) != EXPECTED_TABLE_COUNT:
        fail(f"expected {EXPECTED_TABLE_COUNT} table candidates, found {len(table_raw)}")

    theorem_candidates = [
        Candidate(i, "theorem", line, expression, parse_factor_expression(expression))
        for i, (line, expression) in enumerate(theorem_raw, 1)
    ]
    table_candidates = [
        Candidate(i, "table", line, expression, parse_factor_expression(expression))
        for i, (line, expression) in enumerate(table_raw, 1)
    ]
    all_candidates = theorem_candidates + [
        Candidate(EXPECTED_THEOREM_COUNT + candidate.ordinal, candidate.origin, candidate.line,
                  candidate.expression, candidate.polynomial)
        for candidate in table_candidates
    ]
    return theorem_candidates, table_candidates, all_candidates


def multiplicity_at_least(p: Sequence[int], factor: Sequence[int], minimum: int) -> int:
    quotient = trim(p)
    multiplicity = 0
    while multiplicity < minimum:
        quotient, remainder = exact_division(quotient, factor)
        if remainder != (0,):
            break
        multiplicity += 1
    return multiplicity


def audit_candidate(candidate: Candidate) -> dict[str, object]:
    coefficients = candidate.coefficients_descending
    if len(coefficients) != EXPECTED_DEGREE + 1:
        fail(
            f"{candidate.origin}#{candidate.ordinal}: degree {len(coefficients)-1}, "
            f"expected {EXPECTED_DEGREE}"
        )
    if coefficients[0] != 1:
        fail(f"{candidate.origin}#{candidate.ordinal}: polynomial is not monic")
    trace = -coefficients[1]
    trace_square = coefficients[1] * coefficients[1] - 2 * coefficients[2]
    if trace != EXPECTED_TRACE:
        fail(f"{candidate.origin}#{candidate.ordinal}: trace {trace}")
    if trace_square != EXPECTED_TRACE_SQUARE:
        fail(f"{candidate.origin}#{candidate.ordinal}: trace-square {trace_square}")

    x_plus_5 = (5, 1)
    x_minus_11 = (-11, 1)
    fixed_factor = mul_poly(pow_poly(x_plus_5, 42), pow_poly(x_minus_11, 6))
    quotient, remainder = exact_division(candidate.polynomial, fixed_factor)
    if remainder != (0,):
        fail(f"{candidate.origin}#{candidate.ordinal}: fixed factor does not divide")
    phi = quotient
    phi_desc = descending(phi)
    if degree(phi) != EXPECTED_PHI_DEGREE:
        fail(f"{candidate.origin}#{candidate.ordinal}: phi degree {degree(phi)}")
    if tuple(phi_desc[:3]) != EXPECTED_PHI_TOP:
        fail(
            f"{candidate.origin}#{candidate.ordinal}: phi top {phi_desc[:3]}, "
            f"expected {EXPECTED_PHI_TOP}"
        )
    shifted = substitute_minus_one(phi)
    shifted_desc = descending(shifted)
    if tuple(shifted_desc[:3]) != EXPECTED_SHIFTED_TOP:
        fail(
            f"{candidate.origin}#{candidate.ordinal}: shifted top {shifted_desc[:3]}, "
            f"expected {EXPECTED_SHIFTED_TOP}"
        )
    violations = [
        (index, value, 2**index)
        for index, value in enumerate(shifted_desc)
        if not p_adic_divisibility(value, 2, index)
    ]
    if violations:
        fail(f"{candidate.origin}#{candidate.ordinal}: type-2 violations {violations}")

    # Count the actual multiplicities of the two fixed roots as an additional
    # sanity check.  The first is exactly 42 for every candidate; the second
    # can be larger because the candidate's degree-12 factor may contain
    # another (x-11) factor.
    plus_mult = multiplicity_at_least(candidate.polynomial, x_plus_5, 60)
    minus_mult = multiplicity_at_least(candidate.polynomial, x_minus_11, 60)
    return {
        "degree": degree(candidate.polynomial),
        "trace": trace,
        "trace_square": trace_square,
        "phi": phi_desc,
        "shifted": shifted_desc,
        "plus5_multiplicity_lower_bound": plus_mult,
        "minus11_multiplicity_lower_bound": minus_mult,
    }


def format_poly_descending(coefficients: Iterable[int]) -> str:
    return "[" + ", ".join(str(value) for value in coefficients) + "]"


def run_audit(source_archive: Path, *, require_digest: bool = True) -> str:
    source, digest = source_text_and_digest(source_archive)
    if require_digest and digest != EXPECTED_SHA256:
        fail(
            f"source SHA-256 mismatch: {digest}; expected locked digest {EXPECTED_SHA256}"
        )
    theorem, table, candidates = extract_candidates(source)
    if len(candidates) != EXPECTED_CANDIDATE_COUNT:
        fail(f"candidate count {len(candidates)}, expected {EXPECTED_CANDIDATE_COUNT}")
    distinct = {candidate.polynomial for candidate in candidates}
    if len(distinct) != EXPECTED_CANDIDATE_COUNT:
        fail(f"only {len(distinct)} distinct expanded polynomials")

    audits = [audit_candidate(candidate) for candidate in candidates]
    lines = [
        "Candidate characteristic-polynomial audit",
        "===========================================",
        f"source: {source_archive}",
        f"source SHA-256: {digest}",
        f"theorem candidates: {len(theorem)}",
        f"table candidates: {len(table)}",
        f"distinct candidates: {len(distinct)}",
        "",
        "Checks (all candidates): PASS",
        f"  degree = {EXPECTED_DEGREE}",
        f"  trace = {EXPECTED_TRACE}",
        f"  trace-square = {EXPECTED_TRACE_SQUARE}",
        "  fixed divisors: (x+5)^42 and (x-11)^6",
        f"  phi degree = {EXPECTED_PHI_DEGREE}, top coefficients = {EXPECTED_PHI_TOP}",
        f"  phi(x-1) top coefficients = {EXPECTED_SHIFTED_TOP}",
        "  phi(x-1) type-2 divisibility: 2^i | a_i for every i",
        "",
        "Extracted source locations:",
    ]
    for candidate, audit in zip(candidates, audits):
        lines.append(
            f"  {candidate.origin}#{candidate.ordinal} (source line {candidate.line}): "
            f"degree {audit['degree']}, tr^2 {audit['trace_square']}"
        )
    lines.extend(
        [
            "",
            "Result: PASS — 44 distinct candidates were parsed and all elementary "
            "enumeration constraints hold.",
            "",
            "This audit does not independently reproduce the paper's 39 "
            "infeasibility certificates or the Jacobi argument.",
        ]
    )
    return "\n".join(lines) + "\n"


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source",
        type=Path,
        default=Path(__file__).resolve().parents[1]
        / "input/arxiv-2206.04267v2/source.tex.gz",
        help="version-locked source.tex.gz (default: this unit's input archive)",
    )
    parser.add_argument(
        "--allow-different-source",
        action="store_true",
        help="skip the locked SHA-256 check (useful only for parser development)",
    )
    args = parser.parse_args(argv)
    try:
        report = run_audit(args.source, require_digest=not args.allow_different_source)
    except (AuditError, OSError, UnicodeError, ValueError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print(report, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
