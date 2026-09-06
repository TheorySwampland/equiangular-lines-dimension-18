"""Exact rational quadratic arithmetic for the bounded B22 rank-two pilot.

This helper never factors integers or polynomials, imports an LP solver, or
executes a screen at import. Its independent auditor must not import it.
"""

from fractions import Fraction as F
from math import isqrt


def record(values):
    return [str(v) for v in values]


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def multiply(a, b, t, p):
    return (a[0] * b[0] - p * a[1] * b[1],
            a[0] * b[1] + a[1] * b[0] + t * a[1] * b[1])


def norm(a, t, p):
    return a[0] ** 2 + t * a[0] * a[1] + p * a[1] ** 2


def trace(a, t):
    return 2 * a[0] + t * a[1]


def divide(a, b, t, p):
    n = norm(b, t, p)
    assert n
    c = multiply(a, (b[0] + t * b[1], -b[1]), t, p)
    return (c[0] / n, c[1] / n)


def remainder(descending, t, p):
    value = (F(0), F(0))
    for c in descending:
        value = add(multiply(value, (F(0), F(1)), t, p), (F(c), F(0)))
    return value


def rational_square(value):
    value = F(value)
    n, d = value.numerator, value.denominator
    a, b = (None if n < 0 else isqrt(n)), isqrt(d)
    square = a is not None and a * a == n and b * b == d
    return {"value": str(value), "numerator_floor_sqrt": a,
            "denominator_floor_sqrt": b, "is_square": square,
            "nonnegative_root": str(F(a, b)) if square else None}


def certify_rational_square(test, expected):
    value = F(test["value"])
    assert value == expected
    n, d = value.numerator, value.denominator
    a, b = test["numerator_floor_sqrt"], test["denominator_floor_sqrt"]
    assert type(b) is int and b >= 1 and b * b <= d < (b + 1) ** 2
    if n < 0:
        assert a is None
    else:
        assert type(a) is int and a >= 0 and a * a <= n < (a + 1) ** 2
    square = n >= 0 and a * a == n and b * b == d
    assert test["is_square"] is square
    if square:
        assert F(test["nonnegative_root"]) == F(a, b)
    else:
        assert test["nonnegative_root"] is None
    return square


def square_decision(value, t, p):
    """Decide all cases; a negative result records an exhaustive obstruction."""
    u, v = value
    D = t * t - 4 * p
    A, B = u + t * v / 2, v / 2
    result = {"ratio_ascending": record(value), "discriminant": D,
              "A": str(A), "B": str(B), "is_square_in_field": False,
              "root_ascending": None}
    if not B:
        result["case"] = "rational"
        first, second = rational_square(A), rational_square(A / D)
        result["rational_case_test"] = [first, second]
        if first["is_square"]:
            root = (F(first["nonnegative_root"]), F(0))
        elif second["is_square"]:
            b = F(second["nonnegative_root"])
            root = (-t * b, 2 * b)
        else:
            root = None
    else:
        result["case"] = "nonrational"
        N = A * A - D * B * B
        assert N != 0  # Supplied irreducible q makes this a field.
        result["norm_square_test"] = rational_square(N)
        result["half_sum_test"] = []
        root = None
        if result["norm_square_test"]["is_square"]:
            eta = F(result["norm_square_test"]["nonnegative_root"])
            assert eta > 0
            for signed in (eta, -eta):
                test = rational_square((A + signed) / 2)
                result["half_sum_test"].append({"signed_norm_root": str(signed), "test": test})
                if test["is_square"]:
                    a = F(test["nonnegative_root"])
                    assert a != 0
                    b = B / (2 * a)
                    root = (a - t * b, 2 * b)
                    break
    if root is not None:
        result["is_square_in_field"] = True
        result["root_ascending"] = record(root)
    certify_square_decision(result, value, t, p)
    return result


def certify_square_decision(result, value, t, p):
    """Verify saved floor bounds and exhaustive branches, without a root search."""
    D = t * t - 4 * p
    u, v = value
    A, B = u + t * v / 2, v / 2
    assert result["discriminant"] == D
    assert tuple(map(F, result["ratio_ascending"])) == value
    assert (F(result["A"]), F(result["B"])) == (A, B)
    if not B:
        assert result["case"] == "rational"
        tests = result["rational_case_test"]
        assert len(tests) == 2
        outcomes = [certify_rational_square(tests[0], A),
                    certify_rational_square(tests[1], A / D)]
        square = any(outcomes)
    else:
        assert result["case"] == "nonrational"
        n_square = certify_rational_square(result["norm_square_test"], A * A - D * B * B)
        tests = result["half_sum_test"]
        if not n_square:
            assert not tests
            square = False
        else:
            eta = F(result["norm_square_test"]["nonnegative_root"])
            assert eta > 0 and 1 <= len(tests) <= 2
            outcomes = []
            for branch, signed in zip(tests, (eta, -eta)):
                assert F(branch["signed_norm_root"]) == signed
                outcome = certify_rational_square(branch["test"], (A + signed) / 2)
                assert not outcome or F(branch["test"]["nonnegative_root"]) != 0
                outcomes.append(outcome)
            square = any(outcomes)
            assert square or len(tests) == 2
            assert len(tests) != 2 or not outcomes[0]
    assert result["is_square_in_field"] is square
    if square:
        root = tuple(map(F, result["root_ascending"]))
        assert multiply(root, root, t, p) == value
    else:
        assert result["root_ascending"] is None


def poly_multiply(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def monic_quotient(a, b):
    assert b[-1] == 1 and len(a) >= len(b)
    work = list(a)
    out = [0] * (len(a) - len(b) + 1)
    for j in range(len(out) - 1, -1, -1):
        out[j] = work[j + len(b) - 1]
        for k, c in enumerate(b):
            work[j + k] -= out[j] * c
    assert not any(work)
    return out


def integer_horner(descending):
    poly = [descending[0]]
    for j, coefficient in enumerate(descending[1:], 1):
        poly = poly_multiply(poly, [-11, 1])
        poly[0] += 2 ** j * coefficient
    return poly


def full_target(metadata):
    factors = metadata["factor"]
    m = [5, 1]
    for factor in factors:
        m = poly_multiply(m, factor["polynomial_descending"][::-1])
    assert m[::-1] == metadata["minimal_polynomial_descending"]
    assert 41 + sum(f["multiplicity"] * f["degree"] for f in factors) == 59
    e = len(m) - 1
    assert e == metadata["distinct_eigenvalue_count"]
    target_x = [41 * a for a in monic_quotient(m, [5, 1])]
    for f in factors:
        q = f["polynomial_descending"][::-1]
        derivative = [j * q[j] for j in range(1, len(q))]
        term = poly_multiply(derivative, monic_quotient(m, q))
        for j, a in enumerate(term):
            target_x[j] += f["multiplicity"] * a
    shifted = [0]
    for a in target_x[::-1]:
        shifted = poly_multiply(shifted, [11, 2])
        shifted[0] += a
    assert shifted[-1] == 0
    shifted.pop()
    assert len(shifted) == e
    return m, [F(a, 2 ** (e - 1)) for a in shifted[::-1]]
