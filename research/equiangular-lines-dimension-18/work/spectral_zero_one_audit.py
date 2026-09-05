"""Independent exact audit of the general spectral stratum z=1, D<=5.

Run with uv; only the Python standard library is required. This program
does not import or read any output from the general spectral enumerator.

For real roots alpha_i with sum of squares s2, Cauchy--Schwarz followed by
Maclaurin's inequality for the nonnegative alpha_i**2 gives

    |r_k|**2 <= 4 * binomial(D,k)**2 * (s2/D)**k.

These bounds give finite integer coefficient boxes containing every
possible leading-coefficient-2 residual. After elementary necessary
filters, rational Sturm chains decide whether all roots are real.
"""

import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import product
import json
from math import comb, isqrt
from pathlib import Path
import time


def trim(poly):
    first = next((i for i, value in enumerate(poly) if value), len(poly) - 1)
    return poly[first:]


def derivative(poly):
    degree = len(poly) - 1
    return [value * (degree - i) for i, value in enumerate(poly[:-1])] or [F(0)]


def divide(first, second):
    first, second = trim(first[:]), trim(second[:])
    if second == [0]:
        raise ZeroDivisionError
    width = len(first) - len(second)
    if width < 0:
        return [F(0)], first
    quotient = [F(0)] * (width + 1)
    while first != [0] and len(first) >= len(second):
        index = width - (len(first) - len(second))
        coefficient = first[0] / second[0]
        quotient[index] = coefficient
        for j, value in enumerate(second):
            first[j] -= coefficient * value
        first = trim(first)
    return trim(quotient), first


def monic_gcd(first, second):
    while second != [0]:
        first, second = second, divide(first, second)[1]
    return [value / first[0] for value in first]


def variation(signs):
    return sum(first != second for first, second in zip(signs, signs[1:]))


def all_roots_real(coefficient):
    poly = list(map(F, coefficient))
    repeated = monic_gcd(poly, derivative(poly))
    squarefree, remainder = divide(poly, repeated)
    assert remainder == [0]
    sequence = [squarefree, derivative(squarefree)]
    while True:
        remainder = divide(sequence[-2], sequence[-1])[1]
        if remainder == [0]:
            break
        sequence.append([-value for value in remainder])
    positive = [1 if item[0] > 0 else -1 for item in sequence]
    negative = [sign * (-1 if (len(item) - 1) % 2 else 1)
                for sign, item in zip(positive, sequence)]
    real_count = variation(negative) - variation(positive)
    return real_count == len(squarefree) - 1


def evaluate(poly, value):
    result = 0
    for coefficient in poly:
        result = result * value + coefficient
    return result


def binary_multiply(first, second):
    result = 0
    while second:
        if second & 1:
            result ^= first
        first <<= 1
        second >>= 1
    return result


def binary_polynomial(coefficient):
    result = 0
    for value in coefficient:
        result = (result << 1) | (value % 2)
    return result


def polynomial_multiply(first, second):
    result = [0] * (len(first) + len(second) - 1)
    for i, a in enumerate(first):
        for j, b in enumerate(second):
            result[i + j] += a * b
    return result


def coefficient_bound(degree, index, square_sum):
    squared = 4 * comb(degree, index) ** 2 * (square_sum / degree) ** index
    return isqrt(squared.numerator // squared.denominator)


def check_mod_four(coefficient):
    """Compare the even part with the integral square of the binary root."""
    ascending = list(reversed(coefficient))
    assert all(value % 2 == 0 for index, value in enumerate(ascending) if index % 2)
    root = [ascending[2 * index] % 2 for index in range((len(ascending) + 1) // 2)]
    square = polynomial_multiply(root, root)
    violations = [{"exponent": exponent, "coefficient": ascending[exponent],
                   "coefficient_mod_four": ascending[exponent] % 4,
                   "binary_root_square_coefficient": square[exponent],
                   "square_mod_four": square[exponent] % 4}
                  for exponent in range(0, len(ascending), 2)
                  if ascending[exponent] % 4 != square[exponent] % 4]
    return {"passes": not violations,
            "binary_square_root_ascending": root, "violation": violations}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=60)
    parser.add_argument("--output", default="spectral_zero_one_audit.json")
    args = parser.parse_args()
    started = time.monotonic()
    blocks = []
    candidates = []
    complete = True
    try:
        for degree in range(1, 6):
            square_sum = F(4 * degree + 1, 4)
            for u in range(17 - degree):
                v = 16 - degree - u
                root_sum = F(7, 2) - u + v
                block = {"degree": degree, "u": u, "v": v,
                         "root_sum": str(root_sum), "square_sum": str(square_sum)}
                blocks.append(block)
                if root_sum ** 2 > degree * square_sum:
                    block["status"] = "Cauchy moment obstruction"
                    continue
                if degree == 1:
                    assert root_sum ** 2 != square_sum
                    block["status"] = "Degree-one moment obstruction"
                    continue
                prefix = [F(2), -2 * root_sum, root_sum ** 2 - square_sum]
                assert all(value.denominator == 1 for value in prefix)
                prefix = list(map(int, prefix))
                bounds = [coefficient_bound(degree, index, square_sum)
                          for index in range(3, degree + 1)]
                block["coefficient_prefix"] = prefix
                block["coefficient_bound"] = bounds
                count = Counter()
                linear_binary = 2  # t
                for _ in range(u + v):
                    linear_binary = binary_multiply(linear_binary, 3)  # t+1
                odd_mask = sum(1 << index for index in range(1, 18, 2))
                for suffix in product(*(range(-bound, bound + 1) for bound in bounds)):
                    if time.monotonic() - started > args.seconds:
                        raise TimeoutError
                    count["coefficient_box"] += 1
                    coefficient = prefix + list(suffix)
                    if any(evaluate(coefficient, root) == 0 for root in (0, 1, -1)):
                        count["excluded_root"] += 1
                        continue
                    binary = binary_multiply(linear_binary, binary_polynomial(coefficient))
                    if binary & odd_mask:
                        count["mod_two_obstruction"] += 1
                        continue
                    count["sturm_checked"] += 1
                    if not all_roots_real(coefficient):
                        count["nonreal_root"] += 1
                        continue
                    count["retained"] += 1
                    full = [1, 0]
                    for _ in range(u):
                        full = polynomial_multiply(full, [1, -1])
                    for _ in range(v):
                        full = polynomial_multiply(full, [1, 1])
                    full = polynomial_multiply(full, coefficient)
                    assert len(full) == 18 and full[:3] == [2, -7, -4]
                    candidates.append({"degree": degree, "u": u, "v": v,
                                       "residual": coefficient, "coefficient": full,
                                       "mod_four": check_mod_four(full)})
                block["status"] = "Complete coefficient box"
                block["count"] = dict(count)
    except TimeoutError:
        complete = False
    if complete:
        assert len(blocks) == 70
        assert [(item["degree"], item["u"], item["v"], item["residual"])
                for item in candidates] == [(2, 9, 5, [2, 1, -2])]
        assert candidates[0]["coefficient"][3] == 41
        assert candidates[0]["coefficient"][5] == -91
        obstruction = next(item for item in candidates[0]["mod_four"]["violation"]
                           if item["exponent"] == 14)
        assert obstruction["coefficient_mod_four"] == 1
        assert obstruction["square_mod_four"] == 3
    result = {"complete": complete,
              "scope": "Independent coefficient-box/Sturm enumeration for z=1 and 1<=D<=5; leading R=2, u+v+D=16, prescribed first two root moments, R(0)R(1)R(-1)!=0, and F modulo 2 square",
              "method": "Exact rational coefficient bounds and Sturm chains; no general enumerator or saved candidate data used",
              "elapsed_seconds": time.monotonic() - started,
              "block_count": len(blocks), "block": blocks,
              "candidate_count": len(candidates), "candidate": candidates,
              "mod_four_survivor_count": sum(item["mod_four"]["passes"] for item in candidates)}
    Path(__file__).with_name(args.output).write_text(json.dumps(result, indent=2) + "\n")
    print("complete", complete, "blocks", len(blocks), "candidates", len(candidates),
          "mod-four survivors", result["mod_four_survivor_count"], flush=True)
    print("Elapsed seconds", result["elapsed_seconds"], flush=True)


if __name__ == "__main__":
    main()
