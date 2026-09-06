"""Bounded fixed arithmetic certificate for the source-25 hand exclusion."""

import resource
import signal
import time

resource.setrlimit(resource.RLIMIT_CPU, (1, 1))


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired()


signal.signal(signal.SIGPROF, expire)

import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

WORK = Path(__file__).resolve().parent
OUTPUT = Path(__file__).with_suffix('.json')
ORDINARY = 'spectral_deletion_resume_record/c043c4e615e9bc96ec66b5089c61e0e615d045cdc2646cb5117fd2ae0a07195d.json'
OLD_PROJECTION = 'spectral_low_rank_projection_screen_record/source-25.json'
THEORY = {
    'spectral_quadratic_field_no_integer_preflight_source25_theory_audit.md': '324eb8a88bc0328a722c19cfebd0021b457ddb147b7b2ecfec990c4463ddc666',
    'spectral_quadratic_field_no_integer_preflight_source25_root_theory_audit.md': '5123d8ac6e764970c5f393a5f108f0b9160af7084dafe3bfee0b80717350e6cc',
    'spectral_quadratic_field_theory_audit.md': 'ee8d49c2be4d78adb657e451c152cf5fb7cf264a0032804116170804946fb11c',
}
FIXED = {
    **THEORY,
    'spectral_quadratic_field_profile.json': '8b9d54ec4ce517de4e17906bd9e2e545db8510792d2c68fc6da64ed094743ce4',
    'spectral_quadratic_field_frame.json': 'a4ebd099284b8c711ff8c1a39360dfb738f5ee9f4a5a41b366cd9968469f61c0',
    'spectral_quadratic_field_audit.json': '9f4465bbdd6f21a3b14cc1ca485846180f8d5aebbb49e8ecd79f6cf6d2ef4158',
    'spectral_quadratic_field_frame.py': 'd6d6d8c717d4277b404b7ea5c76403595bc680f0c5627d16e1e11aa073181d01',
    'spectral_quadratic_field_profile.py': '776cb4c6daa9b6bf7f3a59c773d1fb360b612b8ce210045bb82ea684079a6554',
    'spectral_quadratic_field.py': '1d7bc916c8f0a4e2f9ed8a6a0a017e969abe2c02ef9fd144adce9379974a462b',
    'spectral_quadratic_field_audit.py': 'a09c9285bfe5e4c80c3b2a9b265361a144e18eaed133ca7308304391f47a78ca',
    'spectral_resultant_squareclass_profile.json': '23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff',
    'spectral_resultant_squareclass_profile_audit.json': '6849ac7fd8edaa4ef09ebc785a50592ce1e0fbf09714ca74f8cd53961c8711d9',
    'spectral_projection_support.json': 'a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64',
    'spectral_projection_support_audit.json': '030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b',
    OLD_PROJECTION: 'ccccd03b0bbbc723f6924d4af475360bd092e60def6a5eb69d522f2d230e2efd',
    ORDINARY: '4b97a189eaf0c94d7e43f0823eaad089d8af0d84429ba74aae5c803febc9f9b1',
}
RESULT = {
    'source_id': 25,
    'scope': 'Source25 only: six complete original columns/rows, 21 fixed quadratic entries, and two fixed weighted root representatives',
    'assessment_complete': False,
    'independent_audit_complete': False,
    'parent_excluded': False,
    'complete_incoming_coverage_verified': False,
    'failure': None,
    'input_sha256': {},
    'theory_dependency_sha256': THEORY,
    'budget_whole_process_cpu_seconds': 1,
    'working_cpu_deadline_seconds_including_import': 0.75,
    'new_square_decisions_run': False,
    'integer_or_polynomial_factorization_run': False,
    'linear_programs_run': False,
    'count_vector_enumeration_run': False,
    'sign_assignment_search_run': False,
    'kernel_support_search_run': False,
    'root_lattice_search_run': False,
    'dual_vector_catalog_run': False,
    'old_classification_or_auditor_replayed': False,
    'other_parent_arithmetic_run': False,
    'certificate': {},
}
C = RESULT['certificate']


def fail_closed(error):
    for flag in ('assessment_complete', 'independent_audit_complete', 'parent_excluded',
                 'complete_incoming_coverage_verified'):
        RESULT[flag] = False
    RESULT['failure'] = {'kind': type(error).__name__, 'message': str(error)}


def encode(value):
    if isinstance(value, F):
        return str(value)
    if isinstance(value, dict):
        return {str(k): encode(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [encode(v) for v in value]
    return value


def trim(poly):
    poly = list(map(F, poly))
    while len(poly) > 1 and not poly[-1]:
        poly.pop()
    return poly


def add(a, b):
    return trim([(a[i] if i < len(a) else F(0)) + (b[i] if i < len(b) else F(0))
                 for i in range(max(len(a), len(b)))])


def mul(a, b):
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return trim(out)


def divide(a, b):
    a, b = trim(a), trim(b)
    quotient = [F(0)] * max(1, len(a) - len(b) + 1)
    while len(a) >= len(b) and any(a):
        k, scale = len(a) - len(b), a[-1] / b[-1]
        quotient[k] = scale
        a = add(a, [F(0)] * k + [-scale * v for v in b])
    return trim(quotient), trim(a)


def derivative(a):
    return [i * a[i] for i in range(1, len(a))]


def evaluate(a, x):
    out = F(0)
    for value in reversed(a):
        out = out * x + value
    return out


def affine(a, shift, slope):
    out = [F(0)]
    for value in reversed(a):
        out = add(mul(out, [F(shift), F(slope)]), [value])
    return out


def reduce_q(a):
    r = divide(a, [86, -21, 1])[1]
    return (r + [F(0), F(0)])[:2]


def fmul(a, b):
    return reduce_q(mul(a, b))


def finv(a):
    u, v = a
    norm = u * u + 21 * u * v + 86 * v * v
    assert norm
    out = [(u + 21 * v) / norm, -v / norm]
    assert fmul(a, out) == [1, 0]
    return out


def trace(a):
    u, v = reduce_q(a)
    return 2 * u + 21 * v


def dot(a, b):
    assert len(a) == len(b)
    return sum((x * y for x, y in zip(a, b)), F(0))


def transpose(a):
    return [list(row) for row in zip(*a)]


def matmul(a, b):
    return [[dot(row, col) for col in transpose(b)] for row in a]


def rref_with_left(matrix):
    a = [list(map(F, row)) for row in matrix]
    n = len(a)
    left = [[F(i == j) for j in range(n)] for i in range(n)]
    pivots = []
    row = 0
    for col in range(len(a[0])):
        pivot = next((k for k in range(row, n) if a[k][col]), None)
        if pivot is None:
            continue
        a[row], a[pivot] = a[pivot], a[row]
        left[row], left[pivot] = left[pivot], left[row]
        divisor = a[row][col]
        a[row] = [v / divisor for v in a[row]]
        left[row] = [v / divisor for v in left[row]]
        for k in range(n):
            if k != row:
                scale = a[k][col]
                a[k] = [x - scale * y for x, y in zip(a[k], a[row])]
                left[k] = [x - scale * y for x, y in zip(left[k], left[row])]
        pivots.append(col)
        row += 1
        if row == n:
            break
    return a, left, pivots


def metric_dot(a, b, metric):
    return dot(a, [m * x for m, x in zip(metric, b)])


def root_case(name, roots, metric, probe, expected_gram, expected_v, expected_probe_eigenvalue):
    roots = [list(map(F, root)) for root in roots]
    metric = list(map(F, metric))
    probe = list(map(F, probe))
    weight = [4, 4, 4, 4, 2]
    gram = [[metric_dot(a, b, metric) for b in roots] for a in roots]
    assert gram == expected_gram
    reduced, left, pivots = rref_with_left(gram)
    assert len(pivots) == 5
    assert matmul(left, gram) == reduced
    v = [sum(weight[i] * roots[i][j] for i in range(5)) for j in range(len(metric))]
    assert v == expected_v and sum(weight) == 18
    norm_v = metric_dot(v, v, metric)
    heights = [metric_dot(root, v, metric) for root in roots]
    assert norm_v == 72 and heights == [4] * 5
    pair = [metric_dot(root, probe, metric) for root in roots]
    m_probe = [sum(weight[i] * roots[i][j] * pair[i] for i in range(5)) for j in range(len(metric))]
    assert m_probe == [expected_probe_eigenvalue * t for t in probe]
    norm_probe = metric_dot(probe, probe, metric)
    v_probe = metric_dot(v, probe, metric)
    first_moment = 2 * v_probe
    second_moment = 18 * norm_probe - dot(weight, [x * x for x in pair]) / 4 - v_probe * v_probe / 8
    return {
        'name': name, 'root_ambient_coordinate': roots, 'ambient_metric_diagonal': metric,
        'multiplicity': weight, 'gram': gram, 'rank': len(pivots),
        'V': v, 'V_squared_norm': norm_v, 'root_height': heights,
        'probe': probe, 'probe_squared_norm': norm_probe, 'V_dot_probe': v_probe,
        'M_B_probe': m_probe, 'probe_eigenvalue': expected_probe_eigenvalue,
        'A_first_moment_on_probe': first_moment, 'A_second_moment_on_probe': second_moment,
    }


def main():
    files = {}
    for name, expected in FIXED.items():
        content = (WORK / name).read_bytes()
        digest = hashlib.sha256(content).hexdigest()
        assert digest == expected, name
        RESULT['input_sha256'][name] = digest
        if name.endswith('.json'):
            files[name] = json.loads(content)
    frame = files['spectral_quadratic_field_frame.json']
    profile = files['spectral_quadratic_field_profile.json']
    audit = files['spectral_quadratic_field_audit.json']
    assert frame['assessment_complete'] and profile['assessment_complete']
    assert audit['audit'] == 'pass' and audit['audit_complete']
    assert audit['frame_audit_complete'] and audit['profile_audit_complete']
    assert audit['complete_frozen_incoming_scope_verified'] and audit['all_selected_parents_audited']
    assert not audit['pending_source_id'] and audit['failure'] is None
    for name in ['spectral_quadratic_field_profile.json', 'spectral_quadratic_field_frame.json']:
        assert audit['artifact_sha256'][name] == FIXED[name]
    candidate = next(c for c in frame['candidate'] if c['source_id'] == 25)
    audited = next(c for c in audit['candidate'] if c['source_id'] == 25)
    profiled = next(c for c in profile['candidate'] if c['source_id'] == 25)
    metadata = next(c for c in files['spectral_resultant_squareclass_profile.json']['candidate'] if c['source_id'] == 25)
    allowed = [0, 3, 26, 35, 78, 80]
    identity = {
        'inherited_branch_index': 0, 'support_case_index': 1, 'family': 'rank_two',
        'source_file': OLD_PROJECTION, 'source_sha256': FIXED[OLD_PROJECTION],
        'projection_joint_class_index': 2,
    }
    assert candidate['complete'] and profiled['complete'] and not candidate['excluded']
    assert len(candidate['branch']) == len(profiled['branch']) == 1
    assert audited['frame_audit'] == audited['profile_audit'] == 'pass'
    assert audited['verified_joint_leaf_count'] == audited['joint_leaf_count_before_lp'] == 1
    assert audited['inherited_support_rejected_branch'] == profiled['support_rejected_branch'] == []
    branch = candidate['branch'][0]
    assert branch['inherited_projection_identity'] == identity
    assert branch['before_field_allowed_deletion_index'] == allowed
    assert branch['omitted_all_zero_joint_class'] == [] and len(branch['leaf']) == 1
    leaf = branch['leaf'][0]
    assert leaf['joint_leaf_index'] == 0 and leaf['field_class_index_by_factor'] == [0]
    assert leaf['allowed_deletion_index'] == allowed and leaf['configuration']['status'] == 'rationally feasible'
    leaf_identity = {
        'inherited_projection_identity': identity, 'joint_leaf_index': 0,
        'field_class_index_by_factor': [0], 'allowed_deletion_index': allowed,
        'configuration_status': 'rationally feasible',
    }
    assert audited['verified_leaf_identity'] == [leaf_identity]
    assert candidate['retained_union_deletion_index'] == audited['retained_union_deletion_index'] == allowed
    assert candidate['ordinary_record_file'] == profiled['ordinary_record_file'] == metadata['ordinary_record_file'] == ORDINARY
    assert candidate['ordinary_record_sha256'] == profiled['ordinary_record_sha256'] == metadata['ordinary_record_sha256'] == FIXED[ORDINARY]
    ordinary = files[ORDINARY]
    assert ordinary['complete'] and ordinary['deck_size'] == len(ordinary['deck']) == 81
    assert ordinary['eleven_multiplicity'] == 12 and ordinary['distinct_eigenvalue_count'] == 5
    old = files[OLD_PROJECTION]
    assert old['complete'] and old['source_id'] == 25 and old['candidate']['complete']
    assert old['candidate']['joint_class'][2]['allowed_deletion_index'] == allowed
    RESULT['inherited_projection_identity'] = identity
    RESULT['inherited_leaf_identity'] = [leaf_identity]
    RESULT['allowed_deletion_index'] = allowed
    RESULT['ordinary_record_file'] = ORDINARY
    RESULT['complete_incoming_coverage_verified'] = True

    factors = [([5, 1], 41)] + [(list(reversed(f['polynomial_descending'])), f['multiplicity']) for f in metadata['factor']]
    assert factors == [([5, 1], 41), ([-13, 1], 4), ([-11, 1], 12), ([86, -21, 1], 1)]
    assert metadata['factor'][2]['simple'] and metadata['factor'][2]['degree'] == 2
    minimum = [F(1)]
    for factor, multiplicity in factors:
        minimum = mul(minimum, factor)
    assert minimum[::-1] == candidate['minimal_polynomial_descending']
    numerator = [F(0)]
    for factor, multiplicity in factors:
        quotient, remainder = divide(minimum, factor)
        assert remainder == [0]
        numerator = add(numerator, [multiplicity * v for v in mul(quotient, derivative(factor))])
    ordinary_target = [v / 16 for v in affine(numerator, 11, 2)][::-1]
    assert ordinary_target == list(map(F, candidate['rebuilt_full_ordinary_target_descending'])) == list(map(F, ordinary['target']))
    mprime = derivative(minimum)
    dm11, dm13 = evaluate(mprime, 11), evaluate(mprime, 13)
    tminimum = mul(mul([5, 1], [-3, 1]), mul([-11, 1], [-13, 1]))
    dt11 = evaluate(derivative(tminimum), 11)
    assert (dm11, dm13, dt11) == (768, -648, -256)
    C['spectrum'] = {
        'factor': [{'polynomial_descending': f[::-1], 'multiplicity': mu} for f, mu in factors],
        'minimal_polynomial_descending': minimum[::-1],
        'ordinary_target': ordinary_target,
        'm_S_prime_at_11': dm11, 'm_S_prime_at_13': dm13,
        'm_T_prime_at_11': dt11, 'T_minimal_polynomial_descending': tminimum[::-1],
    }

    field = leaf['factor_frame'][0]
    assert len(leaf['factor_frame']) == 1 and field['factor_index_in_metadata'] == 2
    assert field['factor_polynomial_descending'] == [1, -21, 86]
    beta = [list(map(F, field['beta_ascending'][str(i)])) for i in allowed]
    expected_beta = [[1, 0], [F(-7, 3), F(1, 3)], [F(13, 3), F(-1, 3)],
                     [F(-17, 3), F(2, 3)], [-9, 1], [F(5, 3), F(1, 3)]]
    assert beta == expected_beta
    q_polynomial = [ordinary['deck'][i] for i in allowed]
    expected_q = [[1, 2, -7, -9, 9], [1, 2, -7, -9, 12], [1, 2, -7, -5, 0],
                  [1, 2, -7, -5, 9], [1, 2, -7, 3, 0], [1, 2, -7, 4, 0]]
    assert q_polynomial == expected_q
    h = [[16 * v for v in affine(list(reversed(row)), F(-11, 2), F(1, 2))] for row in q_polynomial]
    hmod = [reduce_q(poly) for poly in h]
    derivative_mod = reduce_q(mprime)
    assert derivative_mod == [-7791, 645]
    omega = fmul(hmod[0], finv(derivative_mod))
    assert omega == [F(4018, 188568), F(-221, 188568)]
    square_certificate = []
    norm = []
    for i, amplitude in enumerate(beta):
        square = fmul(amplitude, amplitude)
        assert fmul(hmod[0], square) == hmod[i]
        square_certificate.append(square)
        norm.append(amplitude[0] ** 2 + 21 * amplitude[0] * amplitude[1] + 86 * amplitude[1] ** 2)
    assert [3 * v for v in norm] == field['scaled_norm_by_allowed_index'] == [3, -4, -6, -27, -66, 72]
    weighted = fmul([5, 1], omega)
    assert weighted == [F(181, 873), F(-8, 873)]
    metric = [[trace(weighted), trace(fmul(weighted, [0, 1]))],
              [trace(fmul(weighted, [0, 1])), trace(fmul(weighted, [86 * -1, 21]))]]
    assert metric == [[F(2, 9), F(17, 9)], [F(17, 9), F(185, 9)]]
    kernel = [[F(0)] * 6 for _ in range(6)]
    checked = 0
    for i in range(6):
        for j in range(i, 6):
            value = trace(fmul(weighted, fmul(beta[i], beta[j])))
            assert value == dot(beta[i], [dot(row, beta[j]) for row in metric])
            kernel[i][j] = kernel[j][i] = value
            checked += 1
    assert checked == 21
    C['field'] = {
        'original_Q_descending': q_polynomial, 'h_descending': [p[::-1] for p in h],
        'h_mod_q_ascending': hmod, 'm_prime_mod_q_ascending': derivative_mod,
        'beta_ascending': beta, 'beta_square_ascending': square_certificate,
        'norm': norm, 'reference_trace_weight_ascending': omega,
        'weighted_trace_weight_ascending': weighted, 'weighted_trace_metric': metric,
        'weighted_kernel': kernel, 'fixed_upper_triangle_entry_count': checked,
    }

    columns = [row + [int(3 * v)] for row, v in zip(q_polynomial, norm)]
    target = list(ordinary_target) + [F(0)]
    assert columns == leaf['full_column_by_allowed_index']
    assert target == list(map(F, leaf['full_target']))
    rows = transpose(columns)
    multiplier = [F(261, 873), F(0), F(0), F(45, 873), F(14, 873), F(6, 873)]
    assert [dot(multiplier, col) for col in columns] == [0, 0, 0, 0, 0, 1]
    assert dot(multiplier, target) == 1
    origin, direction_d, direction_e = [24, 30, 4, 0, 0, 1], [3, -3, -1, 1, 0, 0], [8, -6, -3, 0, 1, 0]
    assert [dot(row, origin) for row in rows] == target
    assert [dot(row, direction_d) for row in rows] == [0] * 6
    assert [dot(row, direction_e) for row in rows] == [0] * 6
    reduced, left, pivots = rref_with_left(rows)
    assert len(pivots) == 4 and matmul(left, rows) == reduced
    assert direction_d[3] == direction_e[4] == 1 and direction_d[4] == direction_e[3] == 0
    C['count'] = {
        'full_column': columns, 'full_target': target, 'original_row_multiplier_n80': multiplier,
        'affine_origin': origin, 'affine_direction_d': direction_d, 'affine_direction_e': direction_e,
        'rref': reduced, 'left_transform': left, 'pivot_column': pivots, 'rank': len(pivots),
        'integer_parameter_domain': 'e in {0,1}; 0 <= d <= 4-3e',
    }

    p11 = [evaluate(poly, 11) / dm11 for poly in h]
    p13 = [evaluate(poly, 13) / dm13 for poly in h]
    zdiag, rdiag = [16 * v for v in p11], [18 * v for v in p13]
    assert zdiag == [3, 4, 0, 3, 0, 0]
    assert rdiag == [F(16, 9), F(4, 9), 4, 0, F(4, 9), 0]
    assert [zdiag[i] + rdiag[i] + kernel[i][i] for i in range(6)] == [5] * 6
    assert kernel[1][1] == F(5, 9)
    C['projector'] = {'P11_diagonal': p11, 'P13_diagonal': p13, 'Z_diagonal': zdiag,
                      'R_diagonal': rdiag, 'Q_diagonal': [kernel[i][i] for i in range(6)]}
    h80factor = mul(mul([-11, 1], mul([-13, 1], [-13, 1])), [-3, 1])
    assert h[5] == h80factor
    g = [a + 10 * b for a, b in beta]
    gg = [15 * a + 174 * b for a, b in beta]
    assert g == [1, 1, 1, 1, 1, 5] and gg[5] == 83
    assert dot(origin, [v * v for v in g]) == 83
    assert dot(direction_d, [v * v for v in g]) == dot(direction_e, [v * v for v in g]) == 0
    w = [3 * b - 1 for a, b in beta[:5]]
    assert w == [-1, 0, -2, 1, 2]
    assert dot(origin[:5], w) == -32 and dot(origin[:5], [v * v for v in w]) == 40
    for direction in [direction_d[:5], direction_e[:5]]:
        assert dot(direction, w) == dot(direction, [v * v for v in w]) == 0
    e1_degree = 22 - 4 * w[4]
    e1_required = -16 - 2 * w[4]
    e1_lower = -e1_degree - 1
    assert (e1_degree, e1_required, e1_lower) == (14, -20, -15)
    assert e1_required < e1_lower
    C['deletion80'] = {
        'h_factor_descending': [[1, -11], [1, -13], [1, -13], [1, -3]],
        'T_spectrum': [[-5, 40], [3, 1], [11, 12], [13, 5]],
        'g_type_value': g, 'Gg_type_value': gg, 'g_squared_norm': F(83),
        'w_type_value': w, 'w_squared_norm': F(40), 'w_sum': F(-32),
        'T_row_sum_type_value': [13 + 8 * v for v in w],
        'e1_degree': e1_degree, 'e1_required_neighbor_weight': e1_required,
        'e1_lower_neighbor_weight': e1_lower,
    }
    mixed = F(-2, 3) / 3
    forbidden = [F(sign) - F(5, 9) - mixed for sign in [1, -1]]
    assert mixed == F(-2, 9) and forbidden == [F(2, 3), F(-4, 3)]
    assert all(value.denominator == 3 for value in forbidden)
    assert F(1, 4) / F(1, 36) == 9 and F(1, 4) / F(1, 16) == 4
    root_lower, root_upper = 4 * F(-4, 9) + F(2, 9), 4 * F(4, 9) + F(2, 9)
    assert root_lower == F(-14, 9) and root_upper == 2
    assert 18 - 2 * 3 > 0 and 30 - 21 == 9
    C['mixed_B'] = {
        'C_B_nonedge_R': F(4, 3), 'C_B_edge_R': F(-2, 3), 'mixed_B_R': mixed,
        'forbidden_Z': forbidden, 'Z_T_polynomial_denominator': 16,
        'C_B_degree_lower_affine_d': [18, -2], 'C_B_degree_upper_affine_d': [21, -3],
        'B_count_affine_d': [30, -3], 'R_polynomial_denominator': 36,
        'Q_denominator_bound': 9, 'Z_common_denominator_bound': 4,
        'root_off_diagonal_interval': [root_lower, root_upper],
        'root_integer_off_diagonal_value': [-1, 0, 1, 2],
    }

    roots_a2 = [[1, -1, 0, 0, 0, 0, 0], [0, 1, -1, 0, 0, 0, 0],
                [0, 0, 0, 1, -1, 0, 0], [0, 0, 0, 0, 1, -1, 0],
                [0, 0, 0, 0, 0, 0, 1]]
    gram_a2 = [[2, -1, 0, 0, 0], [-1, 2, 0, 0, 0], [0, 0, 2, -1, 0],
               [0, 0, -1, 2, 0], [0, 0, 0, 0, 2]]
    a2 = root_case('A2+A2+A1', roots_a2, [1] * 6 + [2], [0] * 6 + [1],
                   gram_a2, [4, 0, -4, 4, 0, -4, 2], 4)
    assert a2['A_first_moment_on_probe'] == 8 and a2['A_second_moment_on_probe'] == 32
    a2['allowed_A1_coordinate'] = [-1, 0, 2]
    a2['integer_count_equation'] = {'coefficient': 6, 'target': 40, 'target_mod_coefficient': 40 % 6}
    assert 40 % 6 != 0
    roots_a4 = [[1, 0, 0, 0, -1, 0], [0, 1, 0, 0, -1, 0],
                [0, 0, -1, 0, 1, 0], [0, 0, 0, -1, 1, 0], [0, 0, 0, 0, 0, 1]]
    gram_a4 = [[2, 1, -1, -1, 0], [1, 2, -1, -1, 0], [-1, -1, 2, 1, 0],
               [-1, -1, 1, 2, 0], [0, 0, 0, 0, 2]]
    a4 = root_case('A4+A1', roots_a4, [1] * 5 + [2], [F(-1, 5)] * 4 + [F(4, 5), 0],
                   gram_a4, [4, 4, -4, -4, 0, 2], 20)
    assert a4['probe_squared_norm'] == F(4, 5) and a4['V_dot_probe'] == 0
    assert a4['A_second_moment_on_probe'] == F(52, 5)
    a4['forced_integer_square_sum'] = 4 * a4['A_second_moment_on_probe']
    assert a4['forced_integer_square_sum'] == F(208, 5) and a4['forced_integer_square_sum'].denominator != 1
    C['root_case'] = [a2, a4]
    C['ADE_classification_proof_dependency'] = 'spectral_quadratic_field_no_integer_preflight_source25_root_theory_audit.md'
    C['dual_integrality_proof_dependency'] = C['ADE_classification_proof_dependency']
    RESULT['assessment_complete'] = True
    RESULT['parent_excluded'] = True


def write_result(stream):
    RESULT['producer_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    RESULT['elapsed_cpu_seconds_including_import_before_output'] = time.process_time()
    payload = json.dumps(encode(RESULT), indent=2, sort_keys=True) + '\n'
    stream.seek(0)
    stream.truncate()
    stream.write(payload)
    stream.flush()
    return time.process_time()


def log_result(after_output):
    print(json.dumps({
        'assessment_complete': RESULT['assessment_complete'], 'parent_excluded': RESULT['parent_excluded'],
        'failure': RESULT['failure'],
        'cpu_seconds_including_import_before_output': RESULT['elapsed_cpu_seconds_including_import_before_output'],
        'cpu_seconds_including_import_and_output': after_output,
    }), flush=True)


if OUTPUT.exists():
    raise SystemExit('Refusing an existing source25 output; no replay or overwrite authorized')

with OUTPUT.open('x') as stream:
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 0.75 - time.process_time()))
    try:
        main()
        if time.process_time() >= 0.75:
            raise BudgetExpired('Working CPU deadline reached before serialization')
        after_output = write_result(stream)
        if after_output >= 0.75:
            raise BudgetExpired('Working CPU deadline reached during serialization or output')
        log_result(after_output)
        if time.process_time() >= 0.75:
            raise BudgetExpired('Working CPU deadline reached during completion log')
        signal.setitimer(signal.ITIMER_PROF, 0)
    except BaseException as error:
        fail_closed(error)
        signal.setitimer(signal.ITIMER_PROF, 0)
        # Only this run's exclusively created handle is rewritten on late failure.
        # The hard whole-process RLIMIT_CPU remains active through failure output.
        after_output = write_result(stream)
        log_result(after_output)

if RESULT['failure'] is not None:
    raise SystemExit(1)
