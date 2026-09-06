"""Bounded source13 arithmetic certificate; no search or imported research code."""

import resource
import signal
import time

resource.setrlimit(resource.RLIMIT_CPU, (2, 2))


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired('source13 working CPU deadline')


signal.signal(signal.SIGPROF, expire)
signal.setitimer(signal.ITIMER_PROF, max(0.001, 1.5 - time.process_time()))

import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

WORK = Path(__file__).resolve().parent
OUTPUT = Path(__file__).with_suffix('.json')
ORDINARY = 'spectral_deletion_resume_record/ed64c53c3549d57a29c5fed09eb0e232c2af97a224633a6203002c2d0a11551c.json'
SOURCE = 'spectral_low_rank_projection_screen_record/source-13.json'
THEORY = 'spectral_quadratic_field_no_integer_source13_theory_audit.md'
FIXED = {
    THEORY: 'a507f35961e02469a8858b8b6a17a0e7dfc39df8326efbaf1044137636864193',
    'spectral_quadratic_field_profile.json': '8b9d54ec4ce517de4e17906bd9e2e545db8510792d2c68fc6da64ed094743ce4',
    'spectral_quadratic_field_frame.json': 'a4ebd099284b8c711ff8c1a39360dfb738f5ee9f4a5a41b366cd9968469f61c0',
    'spectral_quadratic_field_audit.json': '9f4465bbdd6f21a3b14cc1ca485846180f8d5aebbb49e8ecd79f6cf6d2ef4158',
    'spectral_quadratic_field_frame.py': 'd6d6d8c717d4277b404b7ea5c76403595bc680f0c5627d16e1e11aa073181d01',
    'spectral_quadratic_field_profile.py': '776cb4c6daa9b6bf7f3a59c773d1fb360b612b8ce210045bb82ea684079a6554',
    'spectral_quadratic_field.py': '1d7bc916c8f0a4e2f9ed8a6a0a017e969abe2c02ef9fd144adce9379974a462b',
    'spectral_quadratic_field_audit.py': 'a09c9285bfe5e4c80c3b2a9b265361a144e18eaed133ca7308304391f47a78ca',
    'spectral_resultant_squareclass_profile.json': '23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff',
    SOURCE: 'd001ef14a2a25a18cb50174494df61e44b37ff8b932455a5ced7febd9fda0cd6',
    ORDINARY: '9ac444d17e1b7a4108b533dabb58b146061f1ed0fccaba2e666e9ff16731ca48',
}
ALLOWED = [1, 2, 7, 11, 13, 19, 27]
CERTIFICATE = {}
RESULT = {
    'source_id': 13,
    'scope': 'Sole complete B22 source13 incoming leaf; seven original columns, seven full rows, 28 unordered quadratic kernels, four prescribed count regimes',
    'assessment_complete': False,
    'independent_audit_complete': False,
    'parent_excluded': False,
    'input_sha256': {},
    'certificate': CERTIFICATE,
    'failure': None,
    'budget_whole_process_cpu_seconds': 2,
    'working_cpu_deadline_seconds_including_import': 1.5,
    'new_square_decisions_run': False,
    'saved_square_identity_verification_only': True,
    'integer_or_polynomial_factorization_run': False,
    'linear_programs_run': False,
    'count_vector_enumeration_run': False,
    'sign_assignment_search_run': False,
    'graph_construction_or_enumeration_run': False,
    'other_parent_arithmetic_run': False,
    'producer_or_helper_or_old_auditor_imported': False,
}


def encode(value):
    if isinstance(value, F):
        return str(value)
    if isinstance(value, dict):
        return {str(k): encode(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [encode(v) for v in value]
    return value


def trim(a):
    a = list(map(F, a))
    while len(a) > 1 and not a[-1]:
        a.pop()
    return a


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
    out = [F(0)] * max(1, len(a) - len(b) + 1)
    while len(a) >= len(b) and any(a):
        k, c = len(a) - len(b), a[-1] / b[-1]
        out[k] = c
        a = add(a, [F(0)] * k + [-c * z for z in b])
    return trim(out), trim(a)


def derivative(a):
    return [i * a[i] for i in range(1, len(a))]


def evaluate(a, x):
    out = F(0)
    for c in reversed(a):
        out = out * x + c
    return out


def affine(a, shift, slope):
    out = [F(0)]
    for c in reversed(a):
        out = add(mul(out, [F(shift), F(slope)]), [c])
    return out


def reduce_q(a):
    rem = divide(a, [206, -29, 1])[1]
    return (rem + [F(0), F(0)])[:2]


def fmul(a, b):
    return reduce_q(mul(a, b))


def finv(a):
    u, v = a
    norm = u * u + 29 * u * v + 206 * v * v
    assert norm
    return [(u + 29 * v) / norm, -v / norm]


def trace(a):
    u, v = reduce_q(a)
    return 2 * u + 29 * v


def dot(a, b):
    assert len(a) == len(b)
    return sum((x * y for x, y in zip(a, b)), F(0))


def matrix_product(a, b):
    return [[dot(row, col) for col in zip(*b)] for row in a]


def fixed_elimination(matrix):
    """Only the five prescribed pivot columns; no feasibility solver."""
    a = [list(map(F, row)) for row in matrix]
    for col in (0, 1, 2, 3, 4):
        pivot = next(k for k in range(col, 7) if a[k][col])
        a[col], a[pivot] = a[pivot], a[col]
        divisor = a[col][col]
        a[col] = [v / divisor for v in a[col]]
        for k in range(7):
            if k != col:
                c = a[k][col]
                a[k] = [x - c * y for x, y in zip(a[k], a[col])]
    return a


def hash_input(name, expected):
    data = (WORK / name).read_bytes()
    actual = hashlib.sha256(data).hexdigest()
    assert actual == expected, name
    if name in RESULT['input_sha256']:
        assert RESULT['input_sha256'][name] == actual
    RESULT['input_sha256'][name] = actual
    return data


def main():
    assert not OUTPUT.exists(), 'Output already exists; no overwrite is authorized'
    files = {}
    for name, expected in FIXED.items():
        data = hash_input(name, expected)
        if name.endswith('.json'):
            files[name] = json.loads(data)
    frame = files['spectral_quadratic_field_frame.json']
    profile = files['spectral_quadratic_field_profile.json']
    audit = files['spectral_quadratic_field_audit.json']
    # Other-parent records are only byte-hashed as frozen provenance inputs.
    input_maps = {
        'frame_input_sha256': frame['input_sha256'],
        'profile_input_sha256': profile['input_sha256'],
        'audit_verified_frame_input_sha256': audit['verified_frame_input_sha256'],
        'audit_verified_profile_input_sha256': audit['verified_profile_input_sha256'],
        'audit_artifact_sha256': audit['artifact_sha256'],
    }
    assert input_maps['frame_input_sha256'] == input_maps['audit_verified_frame_input_sha256']
    assert input_maps['profile_input_sha256'] == input_maps['audit_verified_profile_input_sha256']
    for mapping in input_maps.values():
        for name, expected in mapping.items():
            if name in RESULT['input_sha256']:
                assert RESULT['input_sha256'][name] == expected
            else:
                hash_input(name, expected)
    for saved in (frame, profile):
        assert saved['assessment_complete'] and not saved['pending_source_id']
        assert saved['failure'] is None and 13 in saved['completed_source_id']
    assert frame['producer_sha256'] == FIXED['spectral_quadratic_field_frame.py']
    assert profile['producer_sha256'] == FIXED['spectral_quadratic_field_profile.py']
    assert profile['helper_sha256'] == FIXED['spectral_quadratic_field.py']
    assert audit['audit'] == 'pass' and audit['failure'] is None
    assert audit['audit_complete'] and audit['profile_audit_complete'] and audit['frame_audit_complete']
    assert audit['complete_frozen_incoming_scope_verified'] and audit['all_selected_parents_audited']
    assert audit['full_ordinary_rows_and_signed_norm_rows_checked']
    assert audit['full_two_by_two_frame_reconstruction_checked']
    assert not audit['pending_source_id'] and 13 in audit['completed_source_id']
    assert audit['auditor_sha256'] == FIXED['spectral_quadratic_field_audit.py']
    assert audit['profile_sha256'] == FIXED['spectral_quadratic_field_profile.json']
    assert audit['source_sha256'] == FIXED['spectral_quadratic_field_frame.json']
    candidate = next(c for c in frame['candidate'] if c['source_id'] == 13)
    profiled = next(c for c in profile['candidate'] if c['source_id'] == 13)
    audited = next(c for c in audit['candidate'] if c['source_id'] == 13)
    assert candidate['complete'] and not candidate['excluded'] and profiled['complete']
    assert candidate['ordinary_record_file'] == profiled['ordinary_record_file'] == ORDINARY
    assert candidate['ordinary_record_sha256'] == profiled['ordinary_record_sha256'] == FIXED[ORDINARY]
    assert audited['profile_audit'] == audited['frame_audit'] == 'pass' and not audited['excluded']
    assert audited['quadratic_factor_count'] == audited['inherited_branch_count'] == 1
    assert audited['joint_leaf_count_before_lp'] == audited['verified_joint_leaf_count'] == 1
    assert audited['support_rejected_branch_count'] == 0
    assert audited['inherited_support_rejected_branch'] == profiled['support_rejected_branch'] == []
    assert len(candidate['branch']) == len(profiled['branch']) == 1
    branch, pbranch = candidate['branch'][0], profiled['branch'][0]
    identity = {
        'inherited_branch_index': 0, 'support_case_index': 1, 'family': 'rank_two',
        'source_file': SOURCE, 'source_sha256': FIXED[SOURCE], 'projection_joint_class_index': 3,
    }
    assert branch['inherited_projection_identity'] == identity
    assert {k: pbranch[k] for k in identity} == identity
    assert candidate['inherited_union_deletion_index'] == profiled['inherited_union_deletion_index'] == ALLOWED
    assert candidate['retained_union_deletion_index'] == audited['retained_union_deletion_index'] == ALLOWED
    assert branch['before_field_allowed_deletion_index'] == pbranch['allowed_deletion_index'] == ALLOWED
    assert branch['omitted_all_zero_joint_class'] == pbranch['omitted_joint_class'] == []
    assert not branch['excluded'] and len(branch['leaf']) == 1
    retained = branch['leaf'][0]
    assert retained['joint_leaf_index'] == 0 and retained['field_class_index_by_factor'] == [0]
    assert retained['allowed_deletion_index'] == ALLOWED
    assert retained['configuration']['status'] == 'rationally feasible'
    expected_joint = {'field_class_index_by_factor': [0], 'allowed_deletion_index': ALLOWED}
    assert pbranch['joint_class'] == [expected_joint]
    leaf_identity = dict(expected_joint, inherited_projection_identity=identity,
                         joint_leaf_index=0, configuration_status='rationally feasible')
    assert audited['verified_leaf_identity'] == [leaf_identity]
    branch_identity = {
        'inherited_projection_identity': identity, 'before_field_allowed_deletion_index': ALLOWED,
        'omitted_all_zero_joint_class': [], 'verified_joint_leaf_count': 1, 'excluded': False,
    }
    assert audited['verified_inherited_branch'] == [branch_identity]
    CERTIFICATE['binding'] = {
        'inherited_projection_identity': identity, 'verified_leaf_identity': [leaf_identity],
        'verified_inherited_branch': [branch_identity], 'inherited_support_rejected_branch': [],
        'allowed_deletion_index': ALLOWED, 'ordinary_record_file': ORDINARY,
        'ordinary_record_sha256': FIXED[ORDINARY], 'complete_incoming_coverage_verified': True,
        'input_maps': input_maps,
    }
    ordinary = files[ORDINARY]
    assert ordinary['complete'] and ordinary['deck_size'] == len(ordinary['deck']) == 28
    meta = next(c for c in files['spectral_resultant_squareclass_profile.json']['candidate'] if c['source_id'] == 13)
    assert meta['ordinary_record_file'] == ORDINARY and meta['ordinary_record_sha256'] == FIXED[ORDINARY]
    factors = [([5, 1], 41)] + [(list(reversed(f['polynomial_descending'])), f['multiplicity']) for f in meta['factor']]
    assert factors == [([5, 1], 41), ([-13, 1], 4), ([-9, 1], 4), ([-11, 1], 8), ([206, -29, 1], 1)]
    minimal = [F(1)]
    for factor, multiplicity in factors:
        minimal = mul(minimal, factor)
    assert minimal[::-1] == candidate['minimal_polynomial_descending'] == profiled['minimal_polynomial_descending'] == meta['minimal_polynomial_descending']
    minimal_derivative = derivative(minimal)
    numerator = [F(0)]
    for factor, multiplicity in factors:
        quotient, remainder = divide(minimal, factor)
        assert remainder == [0]
        numerator = add(numerator, [multiplicity * z for z in mul(quotient, derivative(factor))])
    target = [v / 32 for v in affine(numerator, 11, 2)][::-1]
    assert target == list(map(F, candidate['rebuilt_full_ordinary_target_descending']))
    assert target == list(map(F, profiled['rebuilt_full_target_descending'])) == list(map(F, ordinary['target']))
    CERTIFICATE['characteristic_factor'] = [{'polynomial_descending': f[::-1], 'multiplicity': mu} for f, mu in factors]
    CERTIFICATE['minimal_polynomial_descending'] = minimal[::-1]
    CERTIFICATE['minimal_derivative_descending'] = minimal_derivative[::-1]
    CERTIFICATE['multiplicity_weighted_numerator_ascending'] = numerator
    CERTIFICATE['rebuilt_full_ordinary_target'] = target
    assert len(retained['factor_frame']) == len(pbranch['factor_partition']) == 1
    qframe, partition = retained['factor_frame'][0], pbranch['factor_partition'][0]
    assert qframe['factor_position'] == partition['factor_position'] == 0
    assert qframe['factor_index_in_metadata'] == 3 and qframe['field_class_index'] == 0
    assert qframe['factor_polynomial_descending'] == partition['factor_polynomial_descending'] == [1, -29, 206]
    assert qframe['representative_deletion_index'] == 1 and qframe['positive_row_scale'] == 2 and qframe['target'] == 0
    assert partition['zero_deletion_index'] == [] and partition['positive_deletion_index'] == ALLOWED
    assert len(partition['class']) == 1 and len(partition['comparison']) == 6
    field_class = partition['class'][0]
    assert field_class['class_index'] == 0 and field_class['representative_deletion_index'] == 1
    assert field_class['positive_deletion_index'] == field_class['allowed_deletion_index'] == ALLOWED
    assert qframe['beta_ascending'] == field_class['beta_ascending']
    beta = {i: list(map(F, qframe['beta_ascending'][str(i)])) for i in ALLOWED}
    assert beta == dict(zip(ALLOWED, [[F(1), F(0)], [F(-6), F(1, 2)], [F(-13), F(1)],
                                    [F(-18), F(3, 2)], [F(-25), F(2)], [F(-25), F(2)], [F(-37), F(3)]]))
    h = {i: [32 * c for c in affine(list(reversed(ordinary['deck'][i])), F(-11, 2), F(1, 2))] for i in ALLOWED}
    h_mod = {i: reduce_q(h[i]) for i in ALLOWED}
    assert h_mod == {int(i): list(map(F, v)) for i, v in partition['h_mod_factor_ascending'].items()}
    h_reference, derivative_q = h_mod[1], reduce_q(minimal_derivative)
    assert derivative_q == list(map(F, partition['minimal_derivative_mod_factor_ascending']))
    w = fmul(h_reference, finv(derivative_q))
    assert w == list(map(F, field_class['reference_trace_weight_ascending']))
    square_identity = []
    for i in ALLOWED:
        square = fmul(beta[i], beta[i])
        rebuilt = fmul(h_reference, square)
        assert rebuilt == h_mod[i] and any(beta[i])
        if i != 1:
            comparison = partition['comparison'][field_class['positive_comparison_index'][str(i)]]
            assert comparison['deletion_index'] == i and comparison['representative_deletion_index'] == 1
            assert comparison['compared_class_index'] == 0 and comparison['is_square_in_field']
            assert list(map(F, comparison['root_ascending'])) == beta[i]
            assert list(map(F, comparison['ratio_ascending'])) == square
        square_identity.append({'deletion_index': i, 'beta_square_mod_q': square,
                                'h_reference_times_beta_square_mod_q': rebuilt, 'original_h_mod_q': h_mod[i]})
    norm = [beta[i][0] ** 2 + 29 * beta[i][0] * beta[i][1] + 206 * beta[i][1] ** 2 for i in ALLOWED]
    assert norm == list(map(F, qframe['norm_by_allowed_index']))
    scaled_norm = [2 * v for v in norm]
    assert scaled_norm == qframe['scaled_norm_by_allowed_index']
    columns = [list(map(F, ordinary['deck'][i])) + [v] for i, v in zip(ALLOWED, scaled_norm)]
    full_target = target + [F(0)]
    assert columns == retained['full_column_by_allowed_index'] and full_target == list(map(F, retained['full_target']))
    matrix = [list(row) for row in zip(*columns)]
    assert matrix[1] == [-v for v in matrix[0]] and full_target[1] == -full_target[0]
    assert matrix[2] == [-7 * v for v in matrix[0]] and full_target[2] == -7 * full_target[0]
    reduced_count = [matrix[0], [6 * x - y for x, y in zip(matrix[0], matrix[3])],
                     [-v / 2 for v in matrix[5]], matrix[4], matrix[6]]
    reduced_target = [full_target[0], 6 * full_target[0] - full_target[3], -full_target[5] / 2, full_target[4], full_target[6]]
    assert reduced_count == [[1, 1, 1, 1, 1, 1, 1], [1, 1, 0, 0, 0, -2, -5],
                             [0, 1, 0, 1, 2, 0, 0], [2, 3, 0, 3, 5, -2, -4], [2, 1, -4, 9, -2, -2, 8]]
    assert reduced_target == [59, 3, 64, 154, 0]
    rref = fixed_elimination([row + [b] for row, b in zip(matrix, full_target)])
    origin = list(map(F, [-10, 13, 23, 15, 18, 0, 0]))
    f_direction = list(map(F, [1, 1, -2, -1, 0, 1, 0]))
    g_direction = list(map(F, [2, 3, -3, -3, 0, 0, 1]))
    expected_rref = [[F(j == k) for j in range(5)] + [-f_direction[k], -g_direction[k], origin[k]] for k in range(5)]
    expected_rref += [[F(0)] * 8, [F(0)] * 8]
    assert rref == expected_rref
    assert [dot(row, origin) for row in matrix] == full_target
    assert [dot(row, f_direction) for row in matrix] == [0] * 7
    assert [dot(row, g_direction) for row in matrix] == [0] * 7
    type13_multiplier = [F(v, 17) for v in [-52, 0, 0, 8, 7, 4, -1]]
    assert [dot(type13_multiplier, column) for column in columns] == [0, 0, 0, 0, 1, 0, 0]
    assert dot(type13_multiplier, full_target) == 18
    CERTIFICATE.update({
        'ordinary_polynomial_descending': {i: ordinary['deck'][i] for i in ALLOWED},
        'h_ascending': h, 'h_reference_mod_q': h_reference, 'minimal_derivative_mod_q': derivative_q,
        'beta_ascending': beta, 'beta_square_identity': square_identity, 'w_ascending': w,
        'norm_by_allowed_index': norm, 'scaled_norm_by_allowed_index': scaled_norm,
        'full_column_by_allowed_index': columns, 'full_target': full_target,
        'reduced_count_matrix': reduced_count, 'reduced_count_target': reduced_target,
        'rref_augmented_matrix': rref, 'coefficient_rank': 5, 'augmented_rank': 5, 'affine_dimension': 2,
        'affine_origin': origin, 'f_direction': f_direction, 'g_direction': g_direction,
        'type13_count_multiplier': type13_multiplier, 'forced_type13_count': F(18),
    })
    powers = [[F(1), F(0)], [F(0), F(1)], reduce_q([0, 0, 1])]
    weighted_w = fmul([5, 1], w)
    trace_matrix = [[trace(fmul(w, powers[a + b])) for b in range(2)] for a in range(2)]
    gamma = [[trace(fmul(weighted_w, powers[a + b])) for b in range(2)] for a in range(2)]
    assert gamma == [[F(49, 13), F(610, 13)], [F(610, 13), F(7596, 13)]]
    basis = dict(zip(ALLOWED, [[1, 0], [0, 1], [-1, 2], [0, 3], [-1, 4], [-1, 4], [-1, 6]]))
    for i in ALLOWED:
        assert beta[i] == [basis[i][0] - 6 * basis[i][1], F(basis[i][1], 2)]
    change = [[F(1), F(0)], [F(-6), F(1, 2)]]
    basis_matrix = matrix_product(matrix_product(change, gamma), list(map(list, zip(*change))))
    assert basis_matrix == [[F(49, 13), F(11, 13)], [F(11, 13), F(3, 13)]]
    pair, kernel = [], {}
    for a, i in enumerate(ALLOWED):
        for j in ALLOWED[a:]:
            product = fmul(beta[i], beta[j])
            weighted = trace(fmul(weighted_w, product))
            assert weighted == dot(basis[i], [dot(row, basis[j]) for row in basis_matrix])
            pair.append({'deletion_index': [i, j], 'weighted_quadratic_projector': weighted})
            kernel[i, j] = kernel[j, i] = weighted
    assert len(pair) == 28
    eigenvalues = [9, 11, 13]
    derivative_value = {lam: evaluate(minimal_derivative, F(lam)) for lam in eigenvalues}
    assert derivative_value == {9: F(2912), 11: F(-512), 13: F(-288)}
    diagonal = {lam: [evaluate(h[i], F(lam)) / derivative_value[lam] for i in ALLOWED] for lam in eigenvalues}
    weighted_diagonal = {lam: [(lam + 5) * v for v in diagonal[lam]] for lam in eigenvalues}
    assert weighted_diagonal == {9: [F(v, 13) for v in [16, 10, 22, 12, 4, 30, 40]],
                                 11: list(map(F, [0, 2, 0, 2, 4, 0, 0])), 13: list(map(F, [0, 2, 2, 0, 0, 2, 0]))}
    ranks = {9: 4, 11: 8, 13: 4}
    for lam in eigenvalues:
        assert all(v >= 0 for v in diagonal[lam])
        assert dot(diagonal[lam], origin) == ranks[lam]
        assert dot(diagonal[lam], f_direction) == dot(diagonal[lam], g_direction) == 0
    for k, i in enumerate(ALLOWED):
        assert kernel[i, i] + sum((weighted_diagonal[lam][k] for lam in eigenvalues), F(0)) == 5
    CERTIFICATE.update({
        'trace_matrix': trace_matrix, 'weighted_trace_matrix': gamma,
        'basis_r': basis, 'weighted_basis_matrix': basis_matrix, 'unordered_type_kernel': pair,
        'rational_projector_rank': ranks, 'minimal_derivative_at_rational_eigenvalue': derivative_value,
        'rational_projector_diagonal_by_eigenvalue': diagonal,
        'weighted_rational_projector_diagonal_by_eigenvalue': weighted_diagonal,
    })
    u = {i: weighted_diagonal[9][k] for k, i in enumerate(ALLOWED)}
    v = {i: weighted_diagonal[11][k] for k, i in enumerate(ALLOWED)}
    a_pair = [F(1) - kernel[1, 1], F(-1) - kernel[1, 1]]
    ad_pair = [F(1) - kernel[1, 11], F(-1) - kernel[1, 11]]
    assert a_pair == [F(-36, 13), F(-62, 13)] and min(x * x for x in a_pair) > u[1] ** 2
    assert ad_pair == [F(-20, 13), F(-46, 13)] and min(x * x for x in ad_pair) > u[1] * u[11]
    d_diagonal, d_off = u[11] + v[11], F(1) - kernel[11, 11]
    g_diagonal, g_off = u[27], F(1) - kernel[27, 27]
    assert d_diagonal == F(38, 13) and d_off == F(-14, 13)
    assert g_diagonal == F(40, 13) and g_off == F(-12, 13)
    d_at_four = 4 * d_diagonal + 12 * d_off
    g_at_five = 5 * g_diagonal + 20 * g_off
    assert d_at_four < 0 and g_at_five < 0
    forced_cross = []
    for i, j, expected in ((13, 27, F(2, 13)), (11, 27, F(-8, 13)), (13, 19, F(4, 13))):
        assert weighted_diagonal[11][ALLOWED.index(i)] * weighted_diagonal[11][ALLOWED.index(j)] == 0
        assert weighted_diagonal[13][ALLOWED.index(i)] * weighted_diagonal[13][ALLOWED.index(j)] == 0
        positive, negative = F(1) - kernel[i, j], F(-1) - kernel[i, j]
        bound = u[i] * u[j]
        assert positive == expected and positive ** 2 <= bound < negative ** 2
        forced_cross.append({'deletion_index': [i, j], 'quadratic_entry': kernel[i, j],
                             'positive_edge_u': positive, 'negative_edge_u': negative,
                             'cauchy_squared_bound': bound, 'rejected_entry_square': negative ** 2,
                             'forced_u': expected})
    CERTIFICATE['capacity_certificate'] = {
        'type1_candidate_inner_product': a_pair, 'type1_cauchy_squared_bound': u[1] ** 2,
        'type1_maximum_count': 1, 'type1_type11_candidate_inner_product': ad_pair,
        'type1_type11_cauchy_squared_bound': u[1] * u[11], 'type1_type11_cannot_coexist': True,
        'type11_block_diagonal': d_diagonal, 'type11_block_off_diagonal_upper': d_off,
        'type11_all_ones_upper_at_four': d_at_four, 'type11_maximum_count': 3,
        'type27_block_diagonal': g_diagonal, 'type27_block_off_diagonal_upper': g_off,
        'type27_all_ones_upper_at_five': g_at_five, 'type27_maximum_count': 4,
        'forced_cross_entry': forced_cross,
        'a_zero_prescribed_g': [2, 3, 4], 'a_one_forced_d': 0, 'a_one_forced_g': 4,
        'common_field_switch_only': True, 'repeated_eigenspace_vectors_unrestricted': True,
    }
    # These four cases are prescribed by the analytic capacities, never searched.
    regimes = []
    prescribed = [(6, 2, [0, 25, 5, 3, 18, 6, 2]), (4, 3, [0, 26, 6, 2, 18, 4, 3]),
                  (2, 4, [0, 27, 7, 1, 18, 2, 4]), (3, 4, [1, 28, 5, 0, 18, 3, 4])]
    for f, g, expected in prescribed:
        count = [a + f * b + g * c for a, b, c in zip(origin, f_direction, g_direction)]
        assert count == expected and all(n >= 0 and n.denominator == 1 for n in count)
        assert [dot(row, count) for row in matrix] == full_target
        a, d = count[0], count[3]
        assert f == 10 + a - 2 * g and d == 5 - a - g
        assert a in (0, 1) and a * d == 0 and 0 <= d <= 3 and 0 <= g <= 4
        regimes.append({'f': f, 'g': g, 'count_by_allowed_index': count})
    CERTIFICATE['prescribed_count_regime'] = regimes
    spans, inverse_by_g = [], {}
    for g in (2, 3, 4):
        gram = [[F(4 * (a == b)) - F(12, 13) for b in range(g)] for a in range(g)]
        inverse = [[F(a == b, 4) + F(3, 4 * (13 - 3 * g)) for b in range(g)] for a in range(g)]
        assert matrix_product(gram, inverse) == [[F(a == b) for b in range(g)] for a in range(g)]
        sum_eigenvalue = F(52 - 12 * g, 13)
        assert sum_eigenvalue > 0
        all_ones = sum((sum(row, F(0)) for row in gram), F(0))
        assert all_ones == g * sum_eigenvalue
        if g in (3, 4):
            assert all_ones < 4
        spans.append({'g': g, 'gram_matrix': gram, 'inverse_matrix': inverse,
                      'all_ones_eigenvalue': sum_eigenvalue, 'orthogonal_eigenvalue': F(4),
                      'orthogonal_eigenvalue_multiplicity': g - 1, 'all_positive_all_ones_norm': all_ones,
                      'one_negative_edge_decrement': F(4)})
        inverse_by_g[g] = inverse
    CERTIFICATE['gram_span'] = spans
    pair_negative_norm = 2 * u[27] + 2 * (F(-1) - kernel[27, 27])
    pair_cross = 2 * (F(1) - kernel[11, 27])
    pair_cauchy = u[11] * pair_negative_norm
    assert pair_negative_norm == F(4, 13) and pair_cross == F(-16, 13)
    assert pair_cross ** 2 == F(256, 169) > pair_cauchy == F(48, 169)
    q_coefficient = dot(inverse_by_g[2][0], [F(-8, 13)] * 2)
    q_norm = 2 * F(-8, 13) * q_coefficient
    residual_diag, residual_off = u[11] + v[11] - q_norm, F(1) - kernel[11, 11] - q_norm
    contradiction = 3 * residual_diag + 6 * residual_off
    assert q_coefficient == F(-2, 7) and q_norm == F(32, 91)
    assert residual_diag == F(18, 7) and residual_off == F(-10, 7) and contradiction == F(-6, 7) < 0
    CERTIFICATE['g2_certificate'] = {
        'type11_count': 3, 'negative_pair_sum_norm': pair_negative_norm,
        'type11_pair_sum_inner_product': pair_cross, 'pair_sum_inner_product_square': pair_cross ** 2,
        'pair_sum_cauchy_squared_bound': pair_cauchy, 'projection_sum_coefficient': q_coefficient,
        'projection_norm': q_norm, 'residual_block_diagonal': residual_diag,
        'residual_block_off_diagonal_upper': residual_off, 'all_ones_quadratic_form_upper': contradiction,
    }
    p_coefficient = dot(inverse_by_g[3][0], [F(2, 13)] * 3)
    p_norm = 3 * F(2, 13) * p_coefficient
    residual13 = u[13] - p_norm
    assert p_coefficient == F(1, 8) and p_norm == F(3, 52) and residual13 == F(1, 4)
    k_cases = []
    # k is the prescribed four-case local scalar, not an edge/sign assignment.
    for k in (0, 1, 2, 3):
        entry_sum = F(6 - 26 * k, 13)
        entry_square_sum = F((3 - k) * 4 + k * 576, 169)
        projection_norm = entry_square_sum / 4 + F(3, 16) * entry_sum ** 2
        polynomial_norm = F(39 * k * k + 26 * k + 3, 52)
        assert projection_norm == polynomial_norm
        residual19 = u[19] - projection_norm
        projection_p_inner = p_coefficient * entry_sum
        required_product = F(4, 13) - projection_p_inner
        if k >= 2:
            assert projection_norm >= F(211, 52) > u[19]
        if k == 0:
            assert projection_norm == p_norm and residual19 == F(9, 4)
            assert required_product == F(1, 4) and required_product ** 2 != residual13 * residual19
        if k == 1:
            assert projection_norm == F(17, 13) and residual19 == 1
            assert projection_p_inner == F(-5, 26) and required_product == F(1, 2)
            assert required_product ** 2 == residual13 * residual19 and required_product > 0
        k_cases.append({'k': k, 'entry_sum': entry_sum, 'entry_square_sum': entry_square_sum,
                        'projection_norm': projection_norm, 'residual_norm': residual19,
                        'projection_inner_product_with_p': projection_p_inner,
                        'required_residual_product': required_product})
    assert kernel[13, 13] + u[13] == 1 and v[13] == 4
    # The PF nullity argument is hand-proved in the bound theory note.
    type13_count, minimum_singular_component_size = 18, 3
    nullity_upper = type13_count // minimum_singular_component_size
    rank_lower = type13_count - nullity_upper
    assert nullity_upper == 6 and rank_lower == 12 > ranks[11]
    CERTIFICATE['g3_certificate'] = {
        'type19_count': 4, 'type13_count': type13_count, 'u_space_rank_upper': ranks[9],
        'type27_span_dimension': 3, 'orthogonal_dimension_upper': ranks[9] - 3,
        'type13_projection_sum_coefficient': p_coefficient, 'type13_projection_norm': p_norm,
        'type13_residual_norm': residual13, 'prescribed_k_case': k_cases,
        'all_type13_u_vectors_coincide': True, 'type13_v_block_diagonal': v[13],
        'type13_v_block_off_diagonal_values': [F(0), F(-2)],
        'adjacency_eigenvalue_upper': F(2), 'singular_component_nullity_upper': 1,
        'minimum_singular_component_size': minimum_singular_component_size,
        'total_nullity_upper': nullity_upper, 'v_rank_lower': rank_lower, 'v_rank_upper': ranks[11],
        'perron_frobenius_step_in_frozen_theory': True,
    }
    g4_p_norm = spans[2]['all_positive_all_ones_norm']
    g4_coefficient = dot(inverse_by_g[4][0], [F(2, 13)] * 4)
    g4_norm = 4 * F(2, 13) * g4_coefficient
    forced_sum = F(4, 13) / g4_coefficient
    maximum_sum = 4 * F(2, 13)
    assert g4_p_norm == F(16, 13) and g4_coefficient == F(1, 2)
    assert forced_sum == maximum_sum == F(8, 13)
    assert g4_norm == g4_coefficient ** 2 * g4_p_norm == u[13] == F(4, 13)
    assert u[19] == F(30, 13) > g4_norm
    CERTIFICATE['g4_certificate'] = {
        'prescribed_f': [2, 3], 'type13_count': 18, 'type27_span_dimension': 4,
        'u_space_rank_upper': ranks[9], 'type27_sum_norm': g4_p_norm,
        'type13_sum_coefficient': g4_coefficient, 'type13_norm': g4_norm,
        'type19_cross_entry_values': [F(2, 13), F(-24, 13)],
        'type19_forced_cross_sum': forced_sum, 'type19_maximum_cross_sum': maximum_sum,
        'negative_entry_decrement': F(2), 'forced_negative_entry_count': 0,
        'forced_type19_norm': g4_norm, 'actual_type19_norm': u[19],
        'norm_gap': u[19] - g4_norm,
    }
    RESULT['assessment_complete'] = True
    RESULT['parent_excluded'] = True


try:
    main()
except BaseException as error:
    RESULT['assessment_complete'] = False
    RESULT['parent_excluded'] = False
    RESULT['failure'] = {'kind': type(error).__name__, 'message': str(error)}
finally:
    signal.setitimer(signal.ITIMER_PROF, 0)
    RESULT['producer_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    RESULT['elapsed_cpu_seconds_including_import_before_output'] = time.process_time()
    if RESULT['elapsed_cpu_seconds_including_import_before_output'] >= 1.5:
        RESULT['assessment_complete'] = False
        RESULT['parent_excluded'] = False
        RESULT['failure'] = {'kind': 'BudgetExpired', 'message': 'source13 working CPU deadline'}
    with OUTPUT.open('x') as stream:
        json.dump(encode(RESULT), stream, indent=2, sort_keys=True)
        stream.write('\n')
    print(json.dumps({'assessment_complete': RESULT['assessment_complete'], 'parent_excluded': RESULT['parent_excluded'],
                      'failure': RESULT['failure'],
                      'cpu_seconds_including_import_before_output': RESULT['elapsed_cpu_seconds_including_import_before_output'],
                      'cpu_seconds_including_import_and_output': time.process_time()}))
    if RESULT['failure'] is not None:
        raise SystemExit(1)
