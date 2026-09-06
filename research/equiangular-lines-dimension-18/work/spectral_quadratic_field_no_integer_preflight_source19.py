"""Bounded source-19 count lower bound and quadratic residual capacity."""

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
ORDINARY = 'spectral_deletion_resume_record/fe8aff9db86721ab9ea258812f3ef7731e2d4b895d802617de5ea220491429fb.json'
OLD_PROJECTION = 'spectral_low_rank_projection_screen_record/source-19.json'
THEORY = 'spectral_quadratic_field_no_integer_preflight_source19_theory_audit.md'
FIXED = {
    THEORY: '32896520520abefde3fb45328027c85062ad1babfb373a8653bcd1ec3d752139',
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
    OLD_PROJECTION: '4fddebe7eaaeda10598789cb7c84c758fcecfceb2e436f52d4d91111a0a56599',
    ORDINARY: 'ef85a8fe3a6ee7180bcdd6f484c9dc75a2aa73edd9c6fbf162c9c9ff342ebf90',
}
RESULT = {
    'source_id': 19,
    'scope': 'Only source19: six retained types, all seven count rows, three B22 field leaves and prior support rejection; one exact count multiplier and one same-type residual capacity',
    'assessment_complete': False, 'independent_audit_complete': False, 'parent_excluded': False,
    'complete_incoming_coverage_verified': False, 'failure': None, 'input_sha256': {},
    'budget_whole_process_cpu_seconds': 1, 'working_cpu_deadline_seconds_including_import': 0.75,
    'new_square_decisions_run': False, 'integer_or_polynomial_factorization_run': False,
    'linear_programs_run': False, 'count_vector_enumeration_run': False,
    'sign_assignment_search_run': False, 'kernel_pair_enumeration_run': False,
    'full_affine_space_computed': False, 'old_classification_or_auditor_replayed': False,
    'other_parent_arithmetic_run': False,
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


def evaluate(poly, x):
    result = F(0)
    for coefficient in reversed(poly):
        result = result * x + coefficient
    return result


def reduce_q(a):
    remainder = divide(a, [138, -25, 1])[1]
    return (remainder + [F(0), F(0)])[:2]


def fmul(a, b):
    return reduce_q(mul(a, b))


def finv(a):
    u, v = a
    norm = u * u + 25 * u * v + 138 * v * v
    assert norm
    inverse = [(u + 25 * v) / norm, -v / norm]
    assert fmul(a, inverse) == [1, 0]
    return inverse


def trace(a):
    u, v = reduce_q(a)
    return 2 * u + 25 * v


def dot(a, b):
    assert len(a) == len(b)
    return sum((x * y for x, y in zip(a, b)), F(0))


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
    candidate = next(c for c in frame['candidate'] if c['source_id'] == 19)
    audited = next(c for c in audit['candidate'] if c['source_id'] == 19)
    profiled = next(c for c in profile['candidate'] if c['source_id'] == 19)
    metadata = next(c for c in files['spectral_resultant_squareclass_profile.json']['candidate'] if c['source_id'] == 19)
    allowed = [1, 4, 10, 49, 82, 107]
    incoming = [1, 4, 8, 10, 27, 49, 82, 107]
    identity = {'inherited_branch_index': 0, 'support_case_index': 1, 'family': 'rank_two',
                'source_file': OLD_PROJECTION, 'source_sha256': FIXED[OLD_PROJECTION],
                'projection_joint_class_index': 0}
    support_rejected = {'support_case_index': 2, 'family': 'rank_two', 'source_file': OLD_PROJECTION,
                        'projection_joint_class_index': 1}
    assert candidate['complete'] and profiled['complete'] and not candidate['excluded']
    assert len(candidate['branch']) == len(profiled['branch']) == 1
    assert audited['frame_audit'] == audited['profile_audit'] == 'pass'
    assert audited['verified_joint_leaf_count'] == audited['joint_leaf_count_before_lp'] == 3
    assert audited['inherited_support_rejected_branch'] == profiled['support_rejected_branch'] == [support_rejected]
    branch = candidate['branch'][0]
    assert branch['inherited_projection_identity'] == identity
    assert branch['before_field_allowed_deletion_index'] == incoming
    assert branch['omitted_all_zero_joint_class'] == [] and len(branch['leaf']) == 3
    expected_leaf = [(0, [0], allowed, 'rationally feasible'), (1, [1], [8], 'infeasible'), (2, [2], [27], 'infeasible')]
    leaf_identity = []
    for leaf, saved, expected in zip(branch['leaf'], audited['verified_leaf_identity'], expected_leaf):
        assert (leaf['joint_leaf_index'], leaf['field_class_index_by_factor'], leaf['allowed_deletion_index'], leaf['configuration']['status']) == expected
        record = {'inherited_projection_identity': identity, 'joint_leaf_index': expected[0],
                  'field_class_index_by_factor': expected[1], 'allowed_deletion_index': expected[2],
                  'configuration_status': expected[3]}
        assert saved == record
        leaf_identity.append(record)
    assert len(audited['verified_leaf_identity']) == 3
    assert candidate['retained_union_deletion_index'] == audited['retained_union_deletion_index'] == allowed
    assert candidate['ordinary_record_file'] == profiled['ordinary_record_file'] == metadata['ordinary_record_file'] == ORDINARY
    assert candidate['ordinary_record_sha256'] == profiled['ordinary_record_sha256'] == metadata['ordinary_record_sha256'] == FIXED[ORDINARY]
    ordinary = files[ORDINARY]
    assert ordinary['complete'] and ordinary['deck_size'] == len(ordinary['deck']) == 139
    assert ordinary['eleven_multiplicity'] == 10 and ordinary['distinct_eigenvalue_count'] == 6
    old = files[OLD_PROJECTION]
    assert old['complete'] and old['source_id'] == 19 and old['candidate']['complete']
    expected_old = [(incoming, 'rationally feasible'), ([0, 9, 28, 29, 35, 56, 93], 'rationally feasible'),
                    ([45], 'infeasible'), ([12, 30, 50, 55], 'infeasible')]
    assert len(old['candidate']['joint_class']) == 4
    old_identity = []
    for index, (actual, expected) in enumerate(zip(old['candidate']['joint_class'], expected_old)):
        assert (actual['allowed_deletion_index'], actual['configuration']['status']) == expected
        old_identity.append({'projection_joint_class_index': index, 'allowed_deletion_index': expected[0], 'configuration_status': expected[1]})
    support = next(c for c in files['spectral_projection_support.json']['candidate'] if c['source_id'] == 19)
    support_audit = next(c for c in files['spectral_projection_support_audit.json']['candidate'] if c['source_id'] == 19)
    assert support['complete'] and support_audit['audit'] == 'pass'
    assert support['case'][1]['joint_class_index'] == 0 and not support['case'][1]['excluded']
    assert support['case'][1]['allowed_deletion_index'] == incoming
    assert support['case'][2]['joint_class_index'] == 1 and support['case'][2]['excluded']
    assert support['case'][2]['allowed_deletion_index'] == expected_old[1][0]
    RESULT['inherited_projection_identity'] = identity
    RESULT['inherited_leaf_identity'] = leaf_identity
    RESULT['inherited_support_rejected_branch'] = [support_rejected]
    RESULT['inherited_old_projection_joint_identity'] = old_identity
    RESULT['earlier_rejected_field_leaf_inherited_without_replay'] = [1, 2]
    RESULT['allowed_deletion_index'] = allowed
    RESULT['ordinary_record_file'] = ORDINARY
    RESULT['complete_incoming_coverage_verified'] = True

    factors = [([5, 1], 41)] + [(list(reversed(f['polynomial_descending'])), f['multiplicity']) for f in metadata['factor']]
    assert factors == [([5, 1], 41), ([-9, 1], 2), ([-13, 1], 4), ([-11, 1], 10), ([138, -25, 1], 1)]
    assert metadata['factor'][3]['simple'] and metadata['factor'][3]['degree'] == 2
    minimum = [F(1)]
    for factor, multiplicity in factors:
        minimum = mul(minimum, factor)
    assert minimum[::-1] == candidate['minimal_polynomial_descending']
    numerator = [F(0)]
    for factor, multiplicity in factors:
        quotient, remainder = divide(minimum, factor)
        assert remainder == [0]
        numerator = add(numerator, [multiplicity * v for v in mul(quotient, derivative(factor))])
    ordinary_target = [v / 32 for v in affine(numerator, 11, 2)][::-1]
    assert ordinary_target == list(map(F, candidate['rebuilt_full_ordinary_target_descending'])) == list(map(F, ordinary['target']))
    RESULT['characteristic_factor'] = [{'polynomial_descending': f[::-1], 'multiplicity': mu} for f, mu in factors]
    RESULT['minimal_polynomial_descending'] = minimum[::-1]
    RESULT['rebuilt_full_ordinary_target'] = list(ordinary_target)
    leaf = branch['leaf'][0]
    field = leaf['factor_frame'][0]
    assert len(leaf['factor_frame']) == 1 and field['factor_index_in_metadata'] == 3
    assert field['factor_polynomial_descending'] == [1, -25, 138]
    assert field['field_class_index'] == 0 and field['representative_deletion_index'] == 1
    beta = {i: list(map(F, field['beta_ascending'][str(i)])) for i in allowed}
    h = {i: [32 * v for v in affine(list(reversed(ordinary['deck'][i])), F(-11, 2), F(1, 2))] for i in allowed}
    h_mod = {i: reduce_q(poly) for i, poly in h.items()}
    derivative_mod = reduce_q(derivative(minimum))
    inverse_derivative = finv(derivative_mod)
    w = fmul(h_mod[1], inverse_derivative)
    for i in allowed:
        assert fmul(h_mod[1], fmul(beta[i], beta[i])) == h_mod[i]
    norm = [a * a + 25 * a * b + 138 * b * b for a, b in (beta[i] for i in allowed)]
    assert norm == list(map(F, field['norm_by_allowed_index'])) and field['positive_row_scale'] == 3
    columns = [list(map(F, ordinary['deck'][i])) + [3 * value] for i, value in zip(allowed, norm)]
    target = ordinary_target + [F(0)]
    assert columns == leaf['full_column_by_allowed_index'] and target == list(map(F, leaf['full_target']))
    multiplier = [F(v, 146) for v in [-236, 0, 0, -38, -2, -27, 5]]
    evaluations = [dot(multiplier, c) for c in columns]
    multiplier_target = dot(multiplier, target)
    assert evaluations == [0, 0, 1, 0, 0, -3] and multiplier_target == -12
    lower_bound = multiplier_target / evaluations[-1]
    assert lower_bound == 4
    RESULT['full_column_by_allowed_index'] = columns
    RESULT['full_target'] = target
    RESULT['ordinary_polynomial_descending'] = {i: ordinary['deck'][i] for i in allowed}
    RESULT['h_ascending'] = h
    RESULT['h_mod_q_ascending'] = h_mod
    RESULT['minimal_derivative_mod_q'] = derivative_mod
    RESULT['reference_deletion_index'] = 1
    RESULT['reference_weight_ascending'] = w
    RESULT['beta_ascending'] = beta
    RESULT['signed_norm_by_allowed_index'] = norm
    RESULT['count_multiplier'] = multiplier
    RESULT['count_multiplier_column_evaluation'] = evaluations
    RESULT['count_multiplier_target_evaluation'] = multiplier_target
    RESULT['count_identity_type_coefficient'] = {10: F(1), 107: F(-3)}
    RESULT['type107_count_lower_bound'] = lower_bound
    RESULT['count_integrality_used'] = False

    rational_eigenvalue = [9, 11, 13]
    derivative_values = {lam: evaluate(derivative(minimum), F(lam)) for lam in rational_eigenvalue}
    h_values = {lam: evaluate(h[107], F(lam)) for lam in rational_eigenvalue}
    diagonal = {lam: h_values[lam] / derivative_values[lam] for lam in rational_eigenvalue}
    assert derivative_values == {9: -672, 11: 1024, 13: -2592}
    assert h_values == {9: 0, 11: 128, 13: 0}
    assert diagonal == {9: F(0), 11: F(1, 8), 13: F(0)}
    type_weight = fmul(h_mod[107], inverse_derivative)
    assert type_weight != [0, 0]
    assert type_weight == fmul(w, fmul(beta[107], beta[107]))
    quadratic_block = trace(fmul([5, 1], type_weight))
    assert quadratic_block == 5 - 14 * diagonal[9] - 16 * diagonal[11] - 18 * diagonal[13] == 3
    residual_diagonal = 5 - quadratic_block
    residual_off_upper = 1 - quadratic_block
    capacity_upper = 1 - residual_diagonal / residual_off_upper
    assert residual_diagonal == 2 and residual_off_upper == -2 and capacity_upper == 2 < lower_bound
    capacity_at_lower = lower_bound * residual_diagonal + lower_bound * (lower_bound - 1) * residual_off_upper
    assert capacity_at_lower == -16
    RESULT['rational_projector_rank'] = {-5: 41, 9: 2, 11: 10, 13: 4}
    RESULT['minimal_derivative_at_rational_eigenvalue'] = derivative_values
    RESULT['type107_h_at_rational_eigenvalue'] = h_values
    RESULT['type107_rational_projector_diagonal'] = diagonal
    RESULT['type107_quadratic_weight_ascending'] = type_weight
    RESULT['type107_weighted_quadratic_block_value'] = quadratic_block
    RESULT['capacity_certificate'] = {
        'deletion_index': 107, 'count_lower_bound': lower_bound, 'count_upper_bound_from_psd': capacity_upper,
        'zero_projector_eigenvalue': [9, 13], 'residual_projector_coefficient': {9: 14, 11: 16, 13: 18},
        'residual_diagonal': residual_diagonal, 'residual_off_diagonal_upper': residual_off_upper,
        'all_ones_upper_polynomial_ascending_in_type_count': [F(0), F(4), F(-2)],
        'all_ones_upper_at_count_lower_bound': capacity_at_lower,
        'common_conjugate_switch_on_type107': True, 'actual_type107_reference_exists_from_lower_bound': True,
        'rational_projector_sign_parametrization_used': False,
    }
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
