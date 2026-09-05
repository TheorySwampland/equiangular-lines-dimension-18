"""Certified integer interlacing bounds, with the original AA fallback.

Real-root isolation and interval evaluation give rigorous outer enclosures.
They are accepted only when both possible integer roundings agree; otherwise
the algebraic-real calculation determines the exact boundary as before.
"""

from sage.all import AA, binomial
from sage.rings.polynomial.complex_roots import complex_roots


def algebraic_bounds(current, primitive, scale):
    """The original exact AA interlacing calculation."""
    degree = current.degree()
    roots = current.roots(AA, multiplicities=True)
    critical = sorted(root for root, multiplicity in roots
                      for _ in range(multiplicity))
    assert len(critical) == degree
    lower = []
    upper = []
    for index, root in enumerate(critical, 1):
        endpoint = -primitive(root) * scale
        (lower if (degree + 1 - index) % 2 == 0 else upper).append(endpoint)
    return int(max(lower).ceil()), int(min(upper).floor())


def integer_bounds(current, order):
    """Return (lower, upper, certified_by_intervals) for the next coefficient.

The polynomial is the normalized derivative of an order-degree target.
    Certified complex root rectangles are projected to the real axis only
    when those projections are pairwise disjoint. A nonreal conjugate pair
    would have overlapping real projections, so this also certifies reality.
    Repeated roots retain their multiplicities in the alternating inequalities.
"""
    degree = current.degree()
    assert 2 <= degree < order
    primitive = current.integral() * (degree + 1)
    scale = binomial(order, degree + 1)
    boxes = complex_roots(current, retval="interval", skip_squarefree=False)
    assert sum(multiplicity for _, multiplicity in boxes) == degree
    roots = sorted(((box.real(), multiplicity) for box, multiplicity in boxes),
                   key=lambda item: item[0].lower())
    if (not all(box.imag().contains_zero() for box, _ in boxes)
            or not all(roots[index][0].upper() < roots[index + 1][0].lower()
                       for index in range(len(roots) - 1))):
        lower_bound, upper_bound = algebraic_bounds(current, primitive, scale)
        return lower_bound, upper_bound, False
    lower = []
    upper = []
    index = 0
    for interval, multiplicity in roots:
        endpoint = -primitive(interval) * scale
        for _ in range(multiplicity):
            index += 1
            (lower if (degree + 1 - index) % 2 == 0 else upper).append(endpoint)
    lower_left = int(max(interval.lower() for interval in lower).ceil())
    lower_right = int(max(interval.upper() for interval in lower).ceil())
    upper_left = int(min(interval.lower() for interval in upper).floor())
    upper_right = int(min(interval.upper() for interval in upper).floor())
    if lower_left == lower_right and upper_left == upper_right:
        return lower_left, upper_left, True
    lower_bound, upper_bound = algebraic_bounds(current, primitive, scale)
    return lower_bound, upper_bound, False
