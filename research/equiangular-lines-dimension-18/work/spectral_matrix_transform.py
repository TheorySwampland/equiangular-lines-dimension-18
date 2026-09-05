"""Exact M/Q characteristic-polynomial checks on the frozen 1718-spectrum list.

One process, standard library only, with a 60-second computation guard. The input
is read only. Output contains exact failures, if any, and reproducibility hashes.
"""

from hashlib import sha256
from math import comb
from pathlib import Path
import json
import time


EXPECTED_INPUT_SHA256 = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"


def multiply(left, right):
    result = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return result


def polynomial_powers(polynomial, largest):
    result = [[1]]
    for _ in range(largest):
        result.append(multiply(result[-1], polynomial))
    return result


def q_from_f(f_descending):
    """q(x)=2^16 (x-11) F((x-11)/2), descending coefficient order."""
    assert len(f_descending) == 18 and f_descending[0] == 2
    result = [0] * 19
    for index, coefficient in enumerate(f_descending):
        degree = 18 - index
        scalar = 1 if index == 0 else coefficient * (1 << (index - 1))
        for shift in range(degree + 1):
            result[index + shift] += scalar * comb(degree, shift) * (-11) ** shift
    assert result[:3] == [1, -205, 19814]
    return result


def power_sums(monic_descending, largest):
    degree = len(monic_descending) - 1
    sums = [degree]
    for exponent in range(1, largest + 1):
        value = sum(monic_descending[j] * sums[exponent - j]
                    for j in range(1, min(exponent, degree + 1)))
        if exponent <= degree:
            value += exponent * monic_descending[exponent]
        sums.append(-value)
    return sums


def transformed_polynomial(sums, numerator_powers):
    transformed_sums = [18]
    for exponent in range(1, 19):
        numerator = sum(coefficient * sums[j]
                        for j, coefficient in enumerate(numerator_powers[exponent]))
        denominator = 1 << exponent
        quotient, remainder = divmod(numerator, denominator)
        if remainder:
            return None, {"kind": "noninteger_power_sum", "exponent": exponent,
                          "numerator": numerator, "denominator": denominator}
        transformed_sums.append(quotient)
    coefficients = [1]
    for degree in range(1, 19):
        numerator = -sum(coefficients[j] * transformed_sums[degree - j]
                         for j in range(degree))
        quotient, remainder = divmod(numerator, degree)
        if remainder:
            return None, {"kind": "noninteger_characteristic_coefficient", "degree": degree,
                          "numerator": numerator, "denominator": degree}
        coefficients.append(quotient)
    return coefficients, None


def parity_mask(descending):
    return sum((coefficient & 1) << power
               for power, coefficient in enumerate(reversed(descending)))


def square_mask(mask):
    return sum(((mask >> power) & 1) << (2 * power) for power in range(mask.bit_length()))


def evaluate(descending, point):
    value = 0
    for coefficient in descending:
        value = value * point + coefficient
    return value


def main():
    started = time.monotonic()
    directory = Path(__file__).resolve().parent
    input_path = directory / "spectral_general_enum.json"
    raw = input_path.read_bytes()
    digest = sha256(raw).hexdigest()
    assert digest == EXPECTED_INPUT_SHA256, ("Input snapshot changed", digest)
    source = json.loads(raw)
    assert source["complete"] is True
    assert source["polynomial_count"] == len(source["polynomial"]) == 1718
    powers_m = polynomial_powers([-60, -7, 1], 18)
    powers_q = polynomial_powers([720, 24, -19, 1], 18)
    allowed_q = {square_mask(mask) << 2 for mask in range(1 << 8, 1 << 9)}
    allowed_m = {(mask >> 1) ^ mask for mask in allowed_q}
    output_digest = sha256()
    failures = []
    histogram = {}
    with_twelve = []
    integer_count = 0
    m_pattern_count = 0
    q_pattern_count = 0
    coupling_count = 0
    direct_f_pattern_count = 0
    q12_residue_count = 0
    sample = None
    for index, record in enumerate(source["polynomial"]):
        if time.monotonic() - started > 60:
            raise RuntimeError("60-second computation guard reached")
        polynomial = q_from_f(record["coefficient"])
        sums = power_sums(polynomial, 54)
        assert sums[1:3] == [205, 2397]
        m_coeff, m_failure = transformed_polynomial(sums, powers_m)
        q_coeff, q_failure = transformed_polynomial(sums, powers_q)
        if m_failure or q_failure:
            failures.append({"index_zero_based": index,
                             "F_coefficient_descending": record["coefficient"],
                             "M_failure": m_failure, "Q_failure": q_failure})
            continue
        integer_count += 1
        m_mask, q_mask = parity_mask(m_coeff), parity_mask(q_coeff)
        f_mask = parity_mask(record["coefficient"])
        m_pass, q_pass = m_mask in allowed_m, q_mask in allowed_q
        coupled = (m_mask << 1) == ((q_mask << 1) ^ q_mask)
        direct_f_pattern = (m_mask == ((f_mask << 2) ^ (f_mask << 1))
                            and q_mask == (f_mask << 2))
        direct_f_pattern_count += direct_f_pattern
        q12_residue_count += evaluate(polynomial, 12) % 4 == 2
        m_pattern_count += m_pass
        q_pattern_count += q_pass
        coupling_count += coupled
        if not (m_pass and q_pass and coupled):
            failures.append({"index_zero_based": index,
                             "F_coefficient_descending": record["coefficient"],
                             "M_residual_coefficient_descending": m_coeff,
                             "Q_residual_coefficient_descending": q_coeff,
                             "M_pattern_pass": m_pass, "Q_pattern_pass": q_pass,
                             "shared_square_factor_pass": coupled})
        if evaluate(polynomial, 12) == 0:
            with_twelve.append(index)
            derivative = [coefficient * (18 - i) for i, coefficient in enumerate(polynomial[:-1])]
            assert evaluate(derivative, 12) != 0
            assert m_coeff[-1] == q_coeff[-1] == 0
            assert m_coeff[-2] != 0 and q_coeff[-2] != 0
        histogram[str(q_mask)] = histogram.get(str(q_mask), 0) + 1
        line = json.dumps([index, m_coeff, q_coeff], separators=(",", ":")) + "\n"
        output_digest.update(line.encode())
        if sample is None:
            sample = {"index_zero_based": index,
                      "q_coefficient_descending": polynomial,
                      "M_residual_coefficient_descending": m_coeff,
                      "Q_residual_coefficient_descending": q_coeff}
    report = {
        "scope": "Necessary transformed-polynomial conditions only; passing is not realizability",
        "complete": True,
        "input_file": input_path.name,
        "input_sha256": digest,
        "input_count": 1718,
        "integer_transform_pair_count": integer_count,
        "M_mod2_pattern_pass_count": m_pattern_count,
        "Q_mod2_pattern_pass_count": q_pattern_count,
        "shared_square_factor_pass_count": coupling_count,
        "direct_F_mod2_pattern_pass_count": direct_f_pattern_count,
        "q12_congruent_2_mod4_count": q12_residue_count,
        "excluded_count": len(failures),
        "failure": failures,
        "S12_multiplicity_one_indices_zero_based": with_twelve,
        "Q_mod2_bitmask_histogram": histogram,
        "all_transformed_coefficients_sha256": output_digest.hexdigest(),
        "sample": sample,
        "elapsed_seconds": time.monotonic() - started,
    }
    output_path = directory / "spectral_matrix_transform.json"
    output_path.write_text(json.dumps(report, indent=2) + "\n")
    summary = {key: value for key, value in report.items()
               if key not in {"sample", "failure", "Q_mod2_bitmask_histogram", "S12_multiplicity_one_indices_zero_based"}}
    summary["S12_multiplicity_one_count"] = len(with_twelve)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
