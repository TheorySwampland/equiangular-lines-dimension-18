"""Bounded source-334 certificate: force a forbidden 60-by-60 Seidel border."""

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
ORDINARY = 'spectral_deletion_resume_record/c3472fc4d57aa3e11fc787a82e0450986c1804e91bad4e985983d393e2d34b45.json'
OLD_PROJECTION = 'spectral_low_rank_projection_screen_record/source-334.json'
THEORY = 'spectral_quadratic_field_no_integer_preflight_source334_theory_audit.md'
UPPER_PROOF = {
    'regularization.md': 'a1121e44f4a3065e67db375af2ee920f5f4cc7c9ae67672b8bbe72b08814486c',
    'regularization-cycle.md': 'd652fcbc51619c54b768617e1574c9a2d7ec366d62e367715914be1d7140ab5c',
    'regularization-audit.md': '5b86e0aa762b7db80df9c81a4d126a586f56df0af5554af37e41a972eda4e1d1',
    'regularization-support-audit.md': '134e3a416b13da0d4e838d35c703499ca551a57e0a39a99ab6e11d6f12336653',
}
FIXED = {
    THEORY: 'a7e5e11324bf67c4eb786140ad71df5f6ff034cda76812e6e1e6b45e16226986',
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
    OLD_PROJECTION: '7719d2808d14b86fa7b83d5e1f396b23d9a2dd28d10833aca0247025b72199e8',
    ORDINARY: 'ad944d0d9e850753b3b099bba8cf1f51bd7d8f4b72e0e792473cae0b9edd3d31',
    **UPPER_PROOF,
}
RESULT = {
    'source_id': 334,
    'scope': 'Only source334, sole complete B22 leaf, all four original types and six count rows; exact all-ones border scalar certificate',
    'assessment_complete': False, 'independent_audit_complete': False, 'parent_excluded': False,
    'complete_incoming_coverage_verified': False, 'failure': None, 'input_sha256': {},
    'budget_whole_process_cpu_seconds': 1, 'working_cpu_deadline_seconds_including_import': 0.75,
    'new_square_decisions_run': False, 'integer_or_polynomial_factorization_run': False,
    'linear_programs_run': False, 'count_vector_enumeration_run': False,
    'sign_assignment_search_run': False, 'kernel_pair_enumeration_run': False,
    'old_classification_or_auditor_replayed': False, 'other_parent_arithmetic_run': False,
}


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
    out = [F(0)] * max(1, len(a) - len(b) + 1)
    while len(a) >= len(b) and any(a):
        k, c = len(a) - len(b), a[-1] / b[-1]
        out[k] = c
        a = add(a, [F(0)] * k + [-c * z for z in b])
    return trim(out), trim(a)


def derivative(a):
    return [i * a[i] for i in range(1, len(a))]


def affine(a, shift, slope):
    out = [F(0)]
    for c in reversed(a):
        out = add(mul(out, [F(shift), F(slope)]), [c])
    return out


def reduce_q(a):
    remainder = divide(a, [94, -21, 1])[1]
    return (remainder + [F(0), F(0)])[:2]


def fmul(a, b):
    return reduce_q(mul(a, b))


def finv(a):
    u, v = a
    norm = u * u + 21 * u * v + 94 * v * v
    assert norm
    inverse = [(u + 21 * v) / norm, -v / norm]
    assert fmul(a, inverse) == [1, 0]
    return inverse


def trace(a):
    u, v = reduce_q(a)
    return 2 * u + 21 * v


def dot(a, b):
    assert len(a) == len(b)
    return sum((x * y for x, y in zip(a, b)), F(0))


def matrix_product(a, b):
    return [[sum((a[i][k] * b[k][j] for k in range(len(b))), F(0))
             for j in range(len(b[0]))] for i in range(len(a))]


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
            if k == row:
                continue
            c = a[k][col]
            a[k] = [x - c * y for x, y in zip(a[k], a[row])]
            left[k] = [x - c * y for x, y in zip(left[k], left[row])]
        pivots.append(col)
        row += 1
        if row == n:
            break
    return a, left, pivots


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
    assert audit['audit'] == 'pass' and audit['audit_complete'] and audit['frame_audit_complete'] and audit['profile_audit_complete']
    assert audit['complete_frozen_incoming_scope_verified'] and audit['all_selected_parents_audited']
    assert not audit['pending_source_id'] and audit['failure'] is None
    for name in ['spectral_quadratic_field_profile.json', 'spectral_quadratic_field_frame.json']:
        assert audit['artifact_sha256'][name] == FIXED[name]
    candidate = next(c for c in frame['candidate'] if c['source_id'] == 334)
    audited = next(c for c in audit['candidate'] if c['source_id'] == 334)
    profiled = next(c for c in profile['candidate'] if c['source_id'] == 334)
    metadata = next(c for c in files['spectral_resultant_squareclass_profile.json']['candidate'] if c['source_id'] == 334)
    allowed = [0, 2, 3, 16]
    identity = {
        'inherited_branch_index': 0, 'support_case_index': 1, 'family': 'rank_two',
        'source_file': OLD_PROJECTION, 'source_sha256': FIXED[OLD_PROJECTION],
        'projection_joint_class_index': 1,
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
    leaf_identity = {'inherited_projection_identity': identity, 'joint_leaf_index': 0,
                     'field_class_index_by_factor': [0], 'allowed_deletion_index': allowed,
                     'configuration_status': 'rationally feasible'}
    assert audited['verified_leaf_identity'] == [leaf_identity]
    assert candidate['retained_union_deletion_index'] == audited['retained_union_deletion_index'] == allowed
    assert candidate['ordinary_record_file'] == profiled['ordinary_record_file'] == metadata['ordinary_record_file'] == ORDINARY
    assert candidate['ordinary_record_sha256'] == profiled['ordinary_record_sha256'] == metadata['ordinary_record_sha256'] == FIXED[ORDINARY]
    ordinary = files[ORDINARY]
    assert ordinary['complete'] and ordinary['deck_size'] == 21 and len(ordinary['deck']) == 21
    assert ordinary['eleven_multiplicity'] == 14 and ordinary['distinct_eigenvalue_count'] == 5
    old = files[OLD_PROJECTION]
    assert old['complete'] and old['source_id'] == 334 and old['candidate']['complete']
    assert old['candidate']['joint_class'][1]['allowed_deletion_index'] == allowed
    RESULT['inherited_projection_identity'] = identity
    RESULT['inherited_leaf_identity'] = [leaf_identity]
    RESULT['allowed_deletion_index'] = allowed
    RESULT['ordinary_record_file'] = ORDINARY
    RESULT['complete_incoming_coverage_verified'] = True
    RESULT['upper_bound_proof_sha256'] = dict(UPPER_PROOF)

    factors = [([5, 1], 41)] + [(list(reversed(f['polynomial_descending'])), f['multiplicity']) for f in metadata['factor']]
    assert factors == [([5, 1], 41), ([-15, 1], 2), ([-11, 1], 14), ([94, -21, 1], 1)]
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
    RESULT['characteristic_factor'] = [{'polynomial_descending': f[::-1], 'multiplicity': mu} for f, mu in factors]
    RESULT['minimal_polynomial_descending'] = minimum[::-1]
    RESULT['rebuilt_full_ordinary_target'] = list(ordinary_target)

    field = leaf['factor_frame'][0]
    assert len(leaf['factor_frame']) == 1 and field['factor_index_in_metadata'] == 2
    assert field['factor_polynomial_descending'] == [1, -21, 94]
    assert field['field_class_index'] == 0 and field['representative_deletion_index'] == 0
    beta = {i: list(map(F, field['beta_ascending'][str(i)])) for i in allowed}
    h = {i: [16 * v for v in affine(list(reversed(ordinary['deck'][i])), F(-11, 2), F(1, 2))] for i in allowed}
    h_mod = {i: reduce_q(poly) for i, poly in h.items()}
    derivative_mod = reduce_q(derivative(minimum))
    w = fmul(h_mod[0], finv(derivative_mod))
    for i in allowed:
        assert fmul(h_mod[0], fmul(beta[i], beta[i])) == h_mod[i]
    norm = [a * a + 21 * a * b + 94 * b * b for a, b in (beta[i] for i in allowed)]
    assert norm == list(map(F, field['norm_by_allowed_index'])) and field['positive_row_scale'] == 4
    columns = [list(map(F, ordinary['deck'][i])) + [4 * value] for i, value in zip(allowed, norm)]
    target = ordinary_target + [F(0)]
    assert columns == leaf['full_column_by_allowed_index'] and target == list(map(F, leaf['full_target']))
    matrix = [list(row) for row in zip(*columns)]
    reduced, left, pivots = rref_with_left([row + [rhs] for row, rhs in zip(matrix, target)])
    assert pivots == [0, 1, 2, 3]
    counts = [row[-1] for row in reduced[:4]]
    assert counts == [17, 40, 2, 0]
    for j in range(4):
        assert [dot(left[j], c) for c in columns] == [F(j == k) for k in range(4)]
        assert dot(left[j], target) == counts[j]
    zero_multiplier = [F(v, 65) for v in [64, 0, 0, 1, -4, 1]]
    assert [dot(zero_multiplier, c) for c in columns] == [0, 0, 0, 1]
    assert dot(zero_multiplier, target) == 0
    RESULT['full_column_by_allowed_index'] = columns
    RESULT['full_target'] = target
    RESULT['coefficient_rank'] = RESULT['augmented_rank'] = 4
    RESULT['affine_dimension'] = 0
    RESULT['rref_augmented_matrix'] = reduced
    RESULT['rref_left_transform'] = left
    RESULT['count_left_inverse'] = left[:4]
    RESULT['unique_count_by_allowed_index'] = counts
    RESULT['type16_zero_count_multiplier'] = zero_multiplier
    RESULT['ordinary_polynomial_descending'] = {i: ordinary['deck'][i] for i in allowed}
    RESULT['h_ascending'] = h
    RESULT['h_mod_q_ascending'] = h_mod
    RESULT['minimal_derivative_mod_q'] = derivative_mod
    RESULT['w_ascending'] = w
    RESULT['beta_ascending'] = beta

    gram = [[sum(counts[k] * beta[i][a] * beta[i][b] for k, i in enumerate(allowed))
             for b in range(2)] for a in range(2)]
    powers = [[F(1), F(0)], [F(0), F(1)], [F(-94), F(21)]]
    trace_matrix = [[trace(fmul(w, powers[a + b])) for b in range(2)] for a in range(2)]
    assert gram == [[579, -41], [-41, 3]]
    assert trace_matrix == [[F(3, 56), F(41, 56)], [F(41, 56), F(579, 56)]]
    assert matrix_product(trace_matrix, gram) == [[1, 0], [0, 1]]
    action = [[F(0), F(1)], [F(-94), F(21)]]
    action_square = matrix_product(action, action)
    assert [[action_square[i][j] - 21 * action[i][j] + 94 * F(i == j) for j in range(2)] for i in range(2)] == [[0, 0], [0, 0]]
    gram_action = matrix_product(gram, action)
    assert gram_action == [list(row) for row in zip(*gram_action)]
    functional = [F(1), F(10)]
    functional_value = {i: dot(beta[i], functional) for i in allowed}
    active = [i for i, count in zip(allowed, counts) if count > 0]
    assert active == [0, 2, 3] and all(functional_value[i] == 1 for i in active)
    assert functional_value[16] == 3 and counts[-1] == 0
    image = [dot(row, functional) for row in action]
    assert image == [10, 116]
    row_sum = {i: dot(beta[i], image) for i in active}
    assert row_sum == {0: 10, 2: 6, 3: 2}
    squared_norm = dot(functional, [dot(row, functional) for row in gram])
    moment = dot(functional, [dot(row, image) for row in gram])
    assert squared_norm == 59 and moment == 414
    assert moment == sum(count * row_sum.get(i, 0) for i, count in zip(allowed, counts))
    RESULT['count_coefficient_gram'] = gram
    RESULT['trace_matrix'] = trace_matrix
    RESULT['quadratic_action_matrix_in_coefficient_basis'] = action
    RESULT['all_ones_coefficient_vector'] = functional
    RESULT['all_ones_functional_by_allowed_type'] = functional_value
    RESULT['active_deletion_index'] = active
    RESULT['absent_deletion_index'] = [16]
    RESULT['S_all_ones_coefficient_vector'] = image
    RESULT['S_row_sum_by_active_type'] = row_sum
    RESULT['all_ones_squared_norm'] = squared_norm
    RESULT['all_ones_S_moment'] = moment
    RESULT['common_field_switch_only'] = True
    RESULT['rational_projector_sign_parametrization_used'] = False

    q = [F(94), F(-21), F(1)]
    resolvent_numerator = [moment - 21 * squared_norm, squared_norm]
    border_numerator = add([F(0)] + q, [-v for v in resolvent_numerator])
    product_cubic = mul(mul([5, 1], [-11, 1]), [-15, 1])
    assert resolvent_numerator == [-825, 59]
    assert border_numerator == product_cubic == [825, 35, -21, 1]
    bordered_factors = [{'polynomial_descending': [1, 5], 'multiplicity': 42},
                       {'polynomial_descending': [1, -11], 'multiplicity': 15},
                       {'polynomial_descending': [1, -15], 'multiplicity': 3}]
    assert sum(f['multiplicity'] for f in bordered_factors) == 60
    assert {tuple(f[::-1]): mu for f, mu in factors[:-1]} == {(1, 5): 41, (1, -15): 2, (1, -11): 14}
    RESULT['resolvent_numerator_ascending'] = resolvent_numerator
    RESULT['resolvent_denominator_ascending'] = q
    RESULT['border_numerator_ascending'] = border_numerator
    RESULT['border_cubic_factor_descending'] = [[1, 5], [1, -11], [1, -15]]
    RESULT['bordered_characteristic_factor'] = bordered_factors
    RESULT['border_characteristic_factor_identity_verified'] = True
    RESULT['bordered_Seidel_order'] = 60
    RESULT['bordered_Gram_positive_eigenvalue'] = [{'eigenvalue': 16, 'multiplicity': 15}, {'eigenvalue': 20, 'multiplicity': 3}]
    RESULT['bordered_Gram_zero_multiplicity'] = 42
    RESULT['bordered_Gram_rank'] = 18
    RESULT['matches_independently_excluded_sixty_spectrum'] = True
    RESULT['exclusion_dependency'] = 'The four bound independent analytic regularization proof files exclude the exact bordered 60-spectrum; no 59-spectrum filtering is used in that proof.'
    RESULT['assessment_complete'] = True
    RESULT['parent_excluded'] = True


signal.setitimer(signal.ITIMER_PROF, max(0.001, 0.75 - time.process_time()))
try:
    main()
except BaseException as error:
    RESULT['failure'] = {'kind': type(error).__name__, 'message': str(error)}
finally:
    RESULT['producer_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    RESULT['elapsed_cpu_seconds_including_import_before_output'] = time.process_time()
    with OUTPUT.open('w') as stream:
        json.dump(encode(RESULT), stream, indent=2, sort_keys=True)
        stream.write('\n')
    after_output = time.process_time()
    print(json.dumps({'assessment_complete': RESULT['assessment_complete'], 'parent_excluded': RESULT['parent_excluded'],
                      'failure': RESULT['failure'], 'cpu_seconds_including_import_before_output': RESULT['elapsed_cpu_seconds_including_import_before_output'],
                      'cpu_seconds_including_import_and_output': after_output}))
    signal.setitimer(signal.ITIMER_PROF, 0)
    if RESULT['failure'] is not None:
        raise SystemExit(1)
