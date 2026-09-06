"""Independent source-4 audit, prepared statically; execute only after root GO."""

import resource

resource.setrlimit(resource.RLIMIT_CPU, (1, 1))

import time

CPU_CEILING = 0.75


def cpu_guard(stage):
    if time.process_time() >= CPU_CEILING:
        raise RuntimeError("absolute process CPU reached 0.75 seconds: " + stage)


cpu_guard("before remaining imports")

import hashlib
import json
import math
from fractions import Fraction
from pathlib import Path

cpu_guard("imports complete")

BASE = Path(__file__).resolve().parent
KEY = "f5685c5c905e8368dbc532cb83a46ae986e2a25907e72e8a9f3ff6c27a23194c"
ORDINARY = "spectral_deletion_resume_record/" + KEY + ".json"
PRODUCER = "spectral_integer_source4_preflight.py"
PRODUCT = "spectral_integer_source4_preflight.json"
OUTPUT = "spectral_integer_source4_preflight_audit.json"
FROZEN = {
    "spectral_exclusion_summary_pair_capacity.json": "d3228d820264c8370eb5a00bf134b0c448b658e61b4dec25e4490ea9f64578c2",
    "spectral_general_enum.json": "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
    ORDINARY: "092efd3cb07211340fb97788bd5f5d8a9309951940ef2600bd0e66d7146f2613",
    "spectral_rank_one.json": "52fd633d224993a05f651bb711cf25483e8abbcbc9564b9d8cb354ad6376e53a",
    "spectral_rank_one_audit.json": "b5f670a966dd23ca63183c2bda4c0ce5ec1010a19735ce7bde73cb24a605c2ab",
    "spectral_rank_one_general.json": "81e61946830d3d701c0328512bdc55fa0eae8e313a73f820b21d801e394b2eef",
    "spectral_rank_one_general_audit.json": "0784232fbee6a4dad9382ad1fb031a0ec66aa1231573201a2d78fddcf4d7ac22",
    "spectral_projection_support.json": "a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64",
    "spectral_projection_support_audit.json": "030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b",
}
ALLOWED = [3, 4, 13, 20, 28, 43]
CD = [(0, 7), (1, 0), (2, 0), (2, 7), (4, 0), (7, 0)]
FACTORS = [(-5, 41), (9, 2), (11, 13), (13, 2), (18, 1)]
EXPECTED_F = [2, -7, -4, 14, 2, -7] + [0] * 12
EXPECTED_TARGET = [59, -59, -531, 77, 364]


def require(condition, explanation):
    if not condition:
        raise ValueError(explanation)


def row_with(rows, field, value):
    matches = [row for row in rows if row.get(field) == value]
    require(len(matches) == 1, "nonunique identity: " + field + "=" + str(value))
    return matches[0]


def read_frozen(name):
    blob = (BASE / name).read_bytes()
    require(hashlib.sha256(blob).hexdigest() == FROZEN[name], "input hash: " + name)
    cpu_guard("hashed " + name)
    value = json.loads(blob)
    cpu_guard("parsed " + name)
    return value


# All arithmetic below uses ascending integer coefficients.  No producer module,
# linear program, eigensolver, kernel computation, or configuration search is used.
def root_product(root_multiplicity):
    result = [1]
    for root, multiplicity in root_multiplicity:
        for _ in range(multiplicity):
            extended = [0] * (len(result) + 1)
            for degree, coefficient in enumerate(result):
                extended[degree] -= root * coefficient
                extended[degree + 1] += coefficient
            result = extended
    return result


def affine(poly, scale, shift):
    result = [0]
    for coefficient in reversed(poly):
        extended = [0] * (len(result) + 1)
        for degree, value in enumerate(result):
            extended[degree] += shift * value
            extended[degree + 1] += scale * value
        extended[0] += coefficient
        while len(extended) > 1 and extended[-1] == 0:
            extended.pop()
        result = extended
    return result


def evaluate(poly, argument):
    result = 0
    for coefficient in reversed(poly):
        result = result * argument + coefficient
    return result


def exact_divide(poly, denominator):
    require(all(value % denominator == 0 for value in poly), "nonintegral normalization")
    return [value // denominator for value in poly]


def deletion_x(q_descending):
    degree = len(q_descending) - 1
    scaled = [
        coefficient * 2 ** (degree - power)
        for power, coefficient in enumerate(reversed(q_descending))
    ]
    return affine(scaled, 1, -11)


def rational_string(value):
    value = Fraction(value)
    return value.numerator if value.denominator == 1 else str(value)


def main():
    frozen = {name: read_frozen(name) for name in FROZEN}
    summary = frozen["spectral_exclusion_summary_pair_capacity.json"]
    raw = frozen["spectral_general_enum.json"]
    ordinary = frozen[ORDINARY]
    rank_one = frozen["spectral_rank_one.json"]
    general_file = frozen["spectral_rank_one_general.json"]
    support_file = frozen["spectral_projection_support.json"]

    require(summary["frozen_batch"] == "B24" and summary["summary_complete"], "B24 completeness")
    require(summary["source_sha256"] == FROZEN["spectral_general_enum.json"], "B24 source binding")
    require(4 in summary["remaining_source_id"], "source 4 is not a B24 survivor")
    parent = row_with(summary["candidate"], "source_id", 4)
    require(parent["remain"] and parent["exclusion_method"] == [], "B24 parent status")
    require(parent["ordinary_deletion_complete"], "ordinary completion at B24")
    require(parent["ordinary_record_file"] == ORDINARY, "B24 ordinary path")
    require(parent["ordinary_record_sha256"] == FROZEN[ORDINARY], "B24 ordinary hash")
    require(parent["spectrum_key"] == KEY, "B24 spectrum key")

    require(raw["complete"] and raw["polynomial_count"] == 1718, "raw enumeration completeness")
    raw_row = raw["polynomial"][3]
    raw_f = raw_row["coefficient"]
    require(raw_f == EXPECTED_F == parent["F_coefficient_descending"], "raw F coefficients")
    require(raw_row["zero_multiplicity"] == 12, "raw zero multiplicity")
    require(raw_row["plus_one_multiplicity"] == raw_row["minus_one_multiplicity"] == 2,
            "raw plus/minus-one multiplicity")
    require(raw_row["residual_coefficient"] == [2, -7], "raw residual factor")
    encoded_f = json.dumps(raw_f, separators=(",", ":")).encode()
    require(hashlib.sha256(encoded_f).hexdigest() == KEY, "coefficient-key identity")
    require(ordinary["complete"] and ordinary["deck_size"] == len(ordinary["deck"]) == 49,
            "ordinary deck completeness")
    require(ordinary["spectrum_key"] == KEY and ordinary["F_coefficient"] == raw_f,
            "ordinary coefficient binding")
    require(ordinary["origin"]["original_source_id"] == 4, "ordinary source identity")
    require(ordinary["initial"] == [1, -1, -9], "ordinary initial coefficients")
    require(ordinary["distinct_eigenvalue_count"] == 5 and ordinary["eleven_multiplicity"] == 13,
            "ordinary multiplicity identity")

    integer = row_with(rank_one["candidate"], "integer_spectrum_id", 28)
    general = row_with(general_file["candidate"], "source_id", 4)
    support = row_with(support_file["candidate"], "source_id", 4)
    require(rank_one["assessment_complete"] and general_file["assessment_complete"],
            "rank-one assessment completeness")
    require(integer["general_source_id"] == 4 and not integer["excluded"],
            "integer/general source correspondence")
    require(integer["spectrum"] == {str(root): count for root, count in FACTORS},
            "integer spectrum and multiplicity")
    require(integer["simple_eigenvalue"] == general["simple_integer_eigenvalue"] == [18],
            "simple eigenvalue identity")
    require(general["entire_spectrum_integral"] and not general["excluded"], "general status")
    require(integer["joint_class_count"] == len(general["joint_class"]) == 3,
            "complete three-branch domain")
    require(integer["joint_class"] == general["joint_class"], "rank-one branch correspondence")
    require(integer["rationally_feasible_joint_class_index"]
            == general["rationally_feasible_joint_class_index"] == [0, 1],
            "inherited surviving general branches")
    require(general["record_file"] == support["ordinary_record_file"] == ORDINARY,
            "general/support ordinary path")
    require(general["record_sha256"] == support["ordinary_record_sha256"] == FROZEN[ORDINARY],
            "general/support ordinary hash")
    require(general_file["input_record_sha256"][ORDINARY] == FROZEN[ORDINARY],
            "general input-record binding")
    require(support["complete"] and support["projection_branch_count"] == 2
            and not support["parent_excluded"], "support parent scope")

    for stem, field, value in [
        ("spectral_rank_one", "integer_spectrum_id", 28),
        ("spectral_rank_one_general", "source_id", 4),
    ]:
        previous_audit = frozen[stem + "_audit.json"]
        require(previous_audit["audit_complete"], stem + " audit incomplete")
        require(previous_audit["artifact_sha256"][stem + ".json"] == FROZEN[stem + ".json"],
                stem + " audit artifact hash")
        require(previous_audit["input_sha256"]["spectral_general_enum.json"]
                == FROZEN["spectral_general_enum.json"], stem + " audit raw-source binding")
        checked = row_with(previous_audit["candidate"], field, value)
        require(not checked["excluded"] and checked["joint_branch_count"] == 3,
                stem + " audited branch coverage")
        require(checked["reconstructed_diagonal_count"] == 49
                and checked["verified_farkas_count"] == 1
                and checked["verified_farkas_column_count"] == 2,
                stem + " audited source-specific certificate scope")
    general_audit = frozen["spectral_rank_one_general_audit.json"]
    require(general_audit["input_record_sha256"][ORDINARY] == FROZEN[ORDINARY],
            "general-audit record binding")
    support_audit = frozen["spectral_projection_support_audit.json"]
    require(support_audit["audit_complete"]
            and support_audit["source_sha256"] == FROZEN["spectral_projection_support.json"],
            "support-audit artifact binding")
    require(support_audit["branch_source_coverage_and_ordinary_index_binding_checked"],
            "support-audit branch coverage")
    support_checked = row_with(support_audit["candidate"], "source_id", 4)
    require(support_checked["audit"] == "pass" and not support_checked["parent_excluded"]
            and support_checked["projection_branch_count"] == 2
            and support_checked["excluded_projection_branch_count"] == 1,
            "support-audit source-4 scope")
    for name in ("spectral_general_enum.json", "spectral_rank_one_general.json", ORDINARY):
        require(support_audit["verified_input_sha256"][name] == FROZEN[name],
                "support-audit input binding: " + name)

    cases = support["case"]
    require(len(cases) == 3 and cases[0]["family"] == "ordinary", "support case domain")
    branches = general["joint_class"]
    expected_branch_indices = [ALLOWED, [0, 12, 22, 45], [5, 30]]
    for branch, square_class, indices in zip(branches, [7, 15, 23], expected_branch_indices):
        require(branch["squarefree_class_by_simple_eigenvalue"] == [square_class]
                and branch["allowed_deletion_index"] == indices, "frozen branch identity")
    for case_number, branch_number in [(1, 0), (2, 1)]:
        case = cases[case_number]
        require(case["family"] == "rank_one"
                and case["source_file"] == "spectral_rank_one_general.json"
                and case["joint_class_index"] == branch_number,
                "support/general branch identity")
        require(case["allowed_deletion_index"]
                == branches[branch_number]["allowed_deletion_index"], "support branch type coverage")
    require(cases[1]["excluded"] is False and cases[2]["excluded"] is True,
            "support retained/rejected branch status")
    cpu_guard("provenance and branch identity")

    # Reconstruct in x first, then recover F and Q-target by the opposite affine
    # substitution from the producer's direct rational-coefficient construction.
    roots = [(root, 1) for root, _ in FACTORS]
    minimal = root_product(roots)
    chi = root_product(FACTORS)
    require(sum(count for _, count in FACTORS) == 59, "spectral order")
    require(sum(root * count for root, count in FACTORS) == 0, "spectral first moment")
    require(sum(root * root * count for root, count in FACTORS) == 59 * 58,
            "spectral second moment")
    require(list(reversed(minimal)) == general["minimal_polynomial_descending"],
            "original-variable minimal polynomial")
    nontrivial = root_product([(9, 2), (11, 12), (13, 2), (18, 1)])
    recovered_f = exact_divide(affine(nontrivial, 2, 11), 2 ** 16)
    require(list(reversed(recovered_f)) == raw_f, "complete F factor/affine identity")
    # This identity implies chi=2^16 (x+5)^41 (x-11) F((x-11)/2).
    require(chi == root_product([(-5, 41), (11, 1), (9, 2), (11, 12), (13, 2), (18, 1)]),
            "full characteristic-polynomial identity")
    squarefree_t = [Fraction(value, 32) for value in affine(minimal, 2, 11)]
    require(list(reversed(squarefree_t)) == list(map(Fraction, ordinary["squarefree"])),
            "ordinary squarefree-variable normalization")

    target_x = [0] * 5
    cofactors = {}
    for eigenvalue, multiplicity in FACTORS:
        cofactor = root_product([(other, 1) for other, _ in FACTORS if other != eigenvalue])
        cofactors[eigenvalue] = cofactor
        for degree, coefficient in enumerate(cofactor):
            target_x[degree] += multiplicity * coefficient
    target = list(reversed(exact_divide(affine(target_x, 2, 11), 16)))
    require(target == ordinary["target"] == EXPECTED_TARGET, "derivative/deletion target identity")
    p11 = cofactors[11]
    p18 = cofactors[18]
    require(evaluate(p11, 11) == 448 and evaluate(p18, 18) == 7245,
            "spectral projector denominators")
    for eigenvalue, _ in FACTORS:
        require(evaluate(p11, eigenvalue) == (448 if eigenvalue == 11 else 0),
                "E11 spectral idempotent values")
    require(general["root"][0]["eigenvalue"] == integer["root"][0]["eigenvalue"] == 18,
            "rank-one root binding")
    require(general["root"][0]["diagonal"] == integer["root"][0]["diagonal"],
            "rank-one diagonal inheritance")
    require(general["root"][0]["positive_rank_one_trace"] == 7245,
            "rank-one normalization")

    deletion_rows = []
    for index, (c, d) in zip(ALLOWED, CD):
        q = ordinary["deck"][index]
        require(q == [1, -1, -9, c, d], "allowed Q at ordinary index " + str(index))
        h = deletion_x(q)
        diagonal18 = evaluate(h, 18)
        require(diagonal18 == general["root"][0]["diagonal"][index], "rank-one diagonal formula")
        require(diagonal18 % 7 == 0, "rank-one square-class divisibility")
        weight = math.isqrt(diagonal18 // 7)
        require(diagonal18 == 7 * weight * weight, "rank-one integer weight")
        diagonal11 = Fraction(evaluate(h, 11), evaluate(p11, 11))
        require(diagonal11 == Fraction(d, 28) and diagonal11 in (0, Fraction(1, 4)),
                "E11 diagonal formula")
        deletion_rows.append({
            "deletion_index": index,
            "Q_coefficient_descending": q,
            "h_x_coefficient_descending": list(reversed(h)),
            "rank_one18_diagonal": diagonal18,
            "weight18": weight,
            "projector11_diagonal": rational_string(diagonal11),
        })
    require([row["weight18"] for row in deletion_rows] == [3, 1, 3, 5, 5, 7],
            "all six simple-eigenvector weights")
    factor11 = row_with(support["factor"], "factor_x_descending", [1, -11])
    require(factor11["rank"] == factor11["multiplicity"] == 13
            and factor11["projection_diagonal_denominator"] == 28
            and factor11["projection_diagonal_functional"] == [0, 0, 0, 0, 1],
            "inherited E11 functional")
    factor11_index = support["factor"].index(factor11)
    retained11 = row_with(cases[1]["factor_support"], "factor_index", factor11_index)
    require(retained11["support_count_linear_functional"] == [0, 0, 0, 0, "1/7"]
            and retained11["forced_support_count"] == 52
            and retained11["remaining_integer_support"] == [52]
            and retained11["excluded"] is False, "retained E11 support identity")

    # The two rejected branches are inherited through complete frozen audits.
    # Their other six deletion columns are not arithmetically reevaluated.
    factor13 = row_with(support["factor"], "factor_x_descending", [1, -13])
    require(factor13["rank"] == factor13["multiplicity"] == 2, "E13 rank")
    require(support["factor"].index(factor13) == 1, "class-15 support factor identity")
    rejected13 = row_with(cases[2]["factor_support"], "factor_index", 1)
    require(rejected13["excluded"] and rejected13["remaining_integer_support"] == []
            and rejected13["trace_support_interval"] == [18, 18], "class-15 prior support identity")
    class23 = branches[2]["configuration"]
    certificate = [2, 0, 0, 1, -3]
    require(class23["status"] == "infeasible" and class23["certificate"] == certificate
            and class23["margin"] == -897, "class-23 inherited certificate")
    cpu_guard("six-column verification and inherited branch identity")

    support_count = Fraction(target[-1], 7)
    require(support_count == Fraction(13, 1) / Fraction(1, 4) == 52, "E11 support count")
    zero_count = target[0] - support_count
    remaining_rank = sum(count for root, count in FACTORS if root not in (-5, 11))
    gram_trace = 5 * zero_count
    gram_square_trace = 25 * zero_count + zero_count * (zero_count - 1)
    gap = gram_trace ** 2 - remaining_rank * gram_square_trace
    rank_lower_bound = gram_trace ** 2 / gram_square_trace
    require(zero_count == 7 and remaining_rank == 5, "zero support and Gram rank")
    require(gram_trace == 35 and gram_square_trace == 217, "seven-point Gram moments")
    require(rank_lower_bound == Fraction(175, 31) > remaining_rank and gap == 140,
            "strict Gram rank obstruction")
    obstruction = {
        "projector11_rank": 13,
        "projector11_denominator": 448,
        "projector11_polynomial_descending": list(reversed(p11)),
        "positive_diagonal": "1/4",
        "support_count": 52,
        "zero_count": 7,
        "remaining_gram_rank_bound": 5,
        "gram_trace": 35,
        "gram_squared_trace": 217,
        "rank_bound": "175/31",
        "integer_gap": 140,
    }
    identity = {
        "spectrum_key": KEY,
        "ordinary_record_file": ORDINARY,
        "ordinary_record_sha256": FROZEN[ORDINARY],
        "integer_spectrum_id": 28,
        "general_joint_class_count": 3,
        "general_retained_joint_class_index": [0, 1],
        "support_retained_case_index": [1],
        "support_retained_joint_class_index": [0],
        "allowed_deletion_index": ALLOWED,
    }
    prior = [
        {"joint_class_index": 1, "support_case_index": 2, "squarefree_class": 15,
         "allowed_deletion_index": [0, 12, 22, 45], "eigenvalue": 13,
         "forced_support": 18, "square_trace_gap": 32},
        {"joint_class_index": 2, "squarefree_class": 23, "allowed_deletion_index": [5, 30],
         "certificate": certificate, "margin": -897},
    ]

    product_blob = (BASE / PRODUCT).read_bytes()
    product = json.loads(product_blob)
    producer_digest = hashlib.sha256((BASE / PRODUCER).read_bytes()).hexdigest()
    require(product["format_version"] == 1 and product["source_id"] == 4
            and product["scope"] == "source4-only"
            and product["complete"] and product["parent_excluded"], "producer scope and status")
    require(product["producer_sha256"] == producer_digest, "producer self-binding")
    require(product["input_sha256"] == FROZEN, "producer input domain and hashes")
    require(product["identity"] == identity, "producer identity certificate")
    require(product["spectrum"] == {
        "factor_x": [list(item) for item in FACTORS],
        "F_coefficient_descending": raw_f,
        "chi_x_coefficient_descending": list(reversed(chi)),
        "minimal_x_coefficient_descending": list(reversed(minimal)),
    }, "producer spectrum certificate")
    require(product["deletion"] == {"Q_target": target, "type": deletion_rows},
            "producer complete six-deletion certificate")
    require(product["obstruction"] == obstruction, "producer rank obstruction certificate")
    require(product["prior_rejected_branch"] == prior, "producer prior branch certificate")
    require(product["audit_status"] == "pending-independent"
            and product["no_solver_kernel_or_sign_search"], "producer method declaration")
    require(product["budget"]["hard_cpu_seconds"] == 1
            and product["budget"]["work_cpu_seconds"] == CPU_CEILING
            and product["budget"]["cumulative_cpu_includes_imports"]
            and product["budget"]["work_guard_after_output"], "producer budget declaration")
    require(0 <= product["cumulative_cpu_before_output"] < CPU_CEILING,
            "producer reported absolute CPU time")
    cpu_guard("producer comparison")

    result = {
        "format_version": 1,
        "source_id": 4,
        "scope": "source4-only",
        "audit_complete": True,
        "audit": "pass",
        "parent_excluded": True,
        "independent_standard_library_verifier": True,
        "imports_producer_or_old_verifiers": False,
        "linear_programs_kernel_eigensolver_or_configuration_search_run": False,
        "input_sha256": FROZEN,
        "artifact_sha256": {
            PRODUCT: hashlib.sha256(product_blob).hexdigest(),
            PRODUCER: producer_digest,
            Path(__file__).name: hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        },
        "identity": identity,
        "all_three_inherited_joint_classes_accounted_for": True,
        "support_case1_exactly_general_joint_class0": True,
        "raw_F_characteristic_and_minimal_polynomial_identity_verified": True,
        "deletion_target_reconstructed_from_x_variable_cofactors": target,
        "all_six_allowed_deletion_types_verified": deletion_rows,
        "prior_rejected_branch": prior,
        "prior_rejected_branch_status_and_identity_verified": True,
        "prior_rejected_branch_mathematics_recomputed": False,
        "obstruction": obstruction,
        "budget": {
            "hard_cpu_seconds": 1,
            "work_cpu_seconds": CPU_CEILING,
            "cumulative_cpu_includes_imports": True,
            "work_guard_after_output": True,
        },
        "cumulative_cpu_before_output": time.process_time(),
        "limitation": "Source 4 only; prior exhaustive deck and branch coverage are inherited from the bound audited records.",
    }
    payload = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    cpu_guard("before audit output")
    with (BASE / OUTPUT).open("x") as stream:
        stream.write(payload)
    cpu_guard("audit output complete")
    print(json.dumps({"source_id": 4, "audit": "pass",
                      "cumulative_cpu_after_output": time.process_time()}))
    cpu_guard("stdout complete")


if __name__ == "__main__":
    main()
