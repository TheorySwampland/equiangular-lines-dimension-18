"""One bounded source-12 quadratic projector capacity certificate."""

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
FIXED = {
    'spectral_quadratic_field_no_integer_preflight_theory_audit.md': '203dc2a3a2b12097f97f09585cb919fc822301cac4ae63b45ed872ee9f1462ae',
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
    'spectral_low_rank_projection_screen_record/source-12.json': 'e5e42232fde1fa6b70e18279c7d63e3b209da690ae55cbd6babf23d857b2b28f',
    'spectral_deletion_resume_record/e4bcd85fdfe2396a2d3d853ed55081a422dad962f5bed38aa263245692838e57.json': 'e1c2e4e0018b3303a63f4e3bfa420108c0ec4aa494ed31561c2acf0a71de1f28',
}
RESULT = {
    'source_id': 12,
    'scope': 'Source12 sole retained B22 field leaf, all five columns and seven rows; both inherited leaf identities; 15 unordered quadratic kernel entries',
    'assessment_complete': False,
    'independent_audit_complete': False,
    'parent_excluded': False,
    'input_sha256': {},
    'failure': None,
    'budget_whole_process_cpu_seconds': 1,
    'working_cpu_deadline_seconds_including_import': 0.75,
    'new_square_decisions_run': False,
    'integer_or_polynomial_factorization_run': False,
    'linear_programs_run': False,
    'count_vector_enumeration_run': False,
    'sign_assignment_search_run': False,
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
    rem = divide(a, [118, -23, 1])[1]
    return (rem + [F(0), F(0)])[:2]


def fmul(a, b):
    return reduce_q(mul(a, b))


def finv(a):
    u, v = a
    norm = u * u + 23 * u * v + 118 * v * v
    assert norm
    return [(u + 23 * v) / norm, -v / norm]


def trace(a):
    u, v = reduce_q(a)
    return 2 * u + 23 * v


def dot(a, b):
    return sum((x * y for x, y in zip(a, b)), F(0))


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
        data = (WORK / name).read_bytes()
        actual = hashlib.sha256(data).hexdigest()
        assert actual == expected, name
        RESULT['input_sha256'][name] = actual
        if name.endswith('.json'):
            files[name] = json.loads(data)
    frame = files['spectral_quadratic_field_frame.json']
    audit = files['spectral_quadratic_field_audit.json']
    profile = files['spectral_quadratic_field_profile.json']
    assert frame['assessment_complete'] and not frame['pending_source_id'] and frame['failure'] is None
    assert audit['audit'] == 'pass' and audit['audit_complete'] and audit['frame_audit_complete']
    assert audit['complete_frozen_incoming_scope_verified'] and audit['all_selected_parents_audited']
    assert audit['profile_sha256'] == FIXED['spectral_quadratic_field_profile.json']
    assert audit['source_sha256'] == FIXED['spectral_quadratic_field_frame.json']
    candidate = next(c for c in frame['candidate'] if c['source_id'] == 12)
    audited = next(c for c in audit['candidate'] if c['source_id'] == 12)
    profiled = next(c for c in profile['candidate'] if c['source_id'] == 12)
    assert candidate['complete'] and not candidate['excluded']
    assert audited['frame_audit'] == 'pass' and audited['profile_audit'] == 'pass'
    assert len(candidate['branch']) == 1 and audited['inherited_support_rejected_branch'] == []
    branch = candidate['branch'][0]
    identity = branch['inherited_projection_identity']
    assert identity == {
        'inherited_branch_index': 0, 'support_case_index': 1, 'family': 'rank_two',
        'source_file': 'spectral_low_rank_projection_screen_record/source-12.json',
        'source_sha256': FIXED['spectral_low_rank_projection_screen_record/source-12.json'],
        'projection_joint_class_index': 5,
    }
    expected_leaf = [(0, [0], [0, 4, 6, 10, 47], 'rationally feasible'), (1, [1], [25], 'infeasible')]
    assert len(branch['leaf']) == len(audited['verified_leaf_identity']) == 2
    for leaf, saved, expected in zip(branch['leaf'], audited['verified_leaf_identity'], expected_leaf):
        assert (leaf['joint_leaf_index'], leaf['field_class_index_by_factor'], leaf['allowed_deletion_index'], leaf['configuration']['status']) == expected
        assert saved == {'inherited_projection_identity': identity, 'joint_leaf_index': expected[0],
                         'field_class_index_by_factor': expected[1], 'allowed_deletion_index': expected[2],
                         'configuration_status': expected[3]}
    assert branch['omitted_all_zero_joint_class'] == []
    assert branch['before_field_allowed_deletion_index'] == [0, 4, 6, 10, 25, 47]
    assert profiled['support_rejected_branch'] == []
    RESULT['inherited_leaf_identity'] = audited['verified_leaf_identity']
    RESULT['inherited_projection_identity'] = identity
    RESULT['complete_incoming_coverage_verified'] = True
    RESULT['earlier_rejected_leaf_inherited_without_replay'] = [1]
    retained = branch['leaf'][0]
    allowed = retained['allowed_deletion_index']
    RESULT['allowed_deletion_index'] = allowed
    RESULT['ordinary_record_file'] = candidate['ordinary_record_file']
    ordinary = files[candidate['ordinary_record_file']]
    meta = next(c for c in files['spectral_resultant_squareclass_profile.json']['candidate'] if c['source_id'] == 12)
    factors = [([5, 1], 41)] + [(list(reversed(f['polynomial_descending'])), f['multiplicity']) for f in meta['factor']]
    assert factors == [([5, 1], 41), ([-9, 1], 3), ([-13, 1], 6), ([-11, 1], 7), ([118, -23, 1], 1)]
    minimal = [F(1)]
    for factor, multiplicity in factors:
        minimal = mul(minimal, factor)
    assert minimal[::-1] == candidate['minimal_polynomial_descending']
    numerator = [F(0)]
    for factor, multiplicity in factors:
        quotient, remainder = divide(minimal, factor)
        assert remainder == [0]
        numerator = add(numerator, [multiplicity * z for z in mul(quotient, derivative(factor))])
    target = [v / 32 for v in affine(numerator, 11, 2)][::-1]
    assert target == list(map(F, candidate['rebuilt_full_ordinary_target_descending'])) == list(map(F, ordinary['target']))
    RESULT['characteristic_factor'] = [{'polynomial_descending': f[::-1], 'multiplicity': mu} for f, mu in factors]
    RESULT['minimal_polynomial_descending'] = minimal[::-1]
    RESULT['rebuilt_full_ordinary_target'] = list(target)
    qframe = retained['factor_frame'][0]
    assert qframe['factor_polynomial_descending'] == [1, -23, 118]
    assert qframe['representative_deletion_index'] == 0 and qframe['positive_row_scale'] == 4
    beta = {i: list(map(F, qframe['beta_ascending'][str(i)])) for i in allowed}
    h = {i: [32 * c for c in affine(list(reversed(ordinary['deck'][i])), F(-11, 2), F(1, 2))] for i in allowed}
    h_reference = reduce_q(h[0])
    derivative_q = reduce_q(derivative(minimal))
    w = fmul(h_reference, finv(derivative_q))
    for i in allowed:
        assert fmul(h_reference, fmul(beta[i], beta[i])) == reduce_q(h[i])
    norm = [beta[i][0] ** 2 + 23 * beta[i][0] * beta[i][1] + 118 * beta[i][1] ** 2 for i in allowed]
    columns = [list(map(F, ordinary['deck'][i])) + [4 * v] for i, v in zip(allowed, norm)]
    target += [F(0)]
    assert columns == retained['full_column_by_allowed_index'] and target == list(map(F, retained['full_target']))
    matrix = [list(row) for row in zip(*columns)]
    reduced, left, pivots = rref_with_left([row + [b] for row, b in zip(matrix, target)])
    assert pivots == [0, 1, 2, 3, 4]
    counts = [row[-1] for row in reduced[:5]]
    assert counts == [3, 36, 9, 6, 5]
    for j in range(5):
        assert [dot(left[j], c) for c in columns] == [F(k == j) for k in range(5)]
        assert dot(left[j], target) == counts[j]
    count_multiplier = [F(v, 228) for v in [362, 0, 0, 47, 17, 11, 2]]
    assert [dot(count_multiplier, c) for c in columns] == [0, 0, 0, 0, 1]
    assert dot(count_multiplier, target) == 5
    RESULT['full_column_by_allowed_index'] = columns
    RESULT['full_target'] = target
    RESULT['rref_augmented_matrix'] = reduced
    RESULT['rref_left_transform'] = left
    RESULT['coefficient_rank'] = RESULT['augmented_rank'] = 5
    RESULT['affine_dimension'] = 0
    RESULT['unique_count_by_allowed_index'] = counts
    RESULT['count_left_inverse'] = left[:5]
    RESULT['type47_count_multiplier'] = count_multiplier
    RESULT['beta_ascending'] = beta
    RESULT['ordinary_polynomial_descending'] = {i: ordinary['deck'][i] for i in allowed}
    RESULT['h_ascending'] = h
    RESULT['h_reference_mod_q'] = h_reference
    RESULT['minimal_derivative_mod_q'] = derivative_q
    RESULT['w_ascending'] = w
    powers = [[F(1), F(0)]]
    for k in range(3):
        powers.append(fmul(powers[-1], [0, 1]))
    T = [[trace(fmul(w, powers[a + b])) for b in range(2)] for a in range(2)]
    weighted_w = fmul([5, 1], w)
    gamma = [[trace(fmul(weighted_w, powers[a + b])) for b in range(2)] for a in range(2)]
    assert T == [[F(13, 903), F(150, 903)], [F(150, 903), F(1916, 903)]]
    assert gamma == [[F(5, 21), F(62, 21)], [F(62, 21), F(836, 21)]]
    gram = [[sum(counts[k] * beta[i][a] * beta[i][b] for k, i in enumerate(allowed)) for b in range(2)] for a in range(2)]
    assert [[sum(T[a][k] * gram[k][b] for k in range(2)) for b in range(2)] for a in range(2)] == [[1, 0], [0, 1]]
    RESULT['trace_matrix'] = T
    RESULT['weighted_trace_matrix'] = gamma
    RESULT['count_coefficient_gram'] = gram
    pair = []
    for a, i in enumerate(allowed):
        for j in allowed[a:]:
            product = fmul(beta[i], beta[j])
            pair.append({'deletion_index': [i, j], 'quadratic_projector': trace(fmul(w, product)),
                         'weighted_quadratic_projector': trace(fmul(weighted_w, product))})
    assert len(pair) == 15
    RESULT['unordered_type_kernel'] = pair
    rational_eigenvalue = [-5, 9, 11, 13]
    derivative_value = {lam: evaluate(derivative(minimal), F(lam)) for lam in rational_eigenvalue}
    diagonal = {i: {lam: evaluate(h[i], F(lam)) / derivative_value[lam] for lam in rational_eigenvalue} for i in allowed}
    for i in allowed:
        own = next(r for r in pair if r['deletion_index'] == [i, i])
        assert sum(diagonal[i].values()) + own['quadratic_projector'] == 1
        assert own['weighted_quadratic_projector'] + 14 * diagonal[i][9] + 16 * diagonal[i][11] + 18 * diagonal[i][13] == 5
        assert all(v >= 0 for v in diagonal[i].values())
    ranks = {-5: 41, 9: 3, 11: 7, 13: 6}
    for lam in rational_eigenvalue:
        assert sum(counts[k] * diagonal[i][lam] for k, i in enumerate(allowed)) == ranks[lam]
    assert derivative_value[11] == 896 and diagonal[47][9] == diagonal[47][13] == 0 and diagonal[47][11] == F(5, 28)
    own47 = next(r for r in pair if r['deletion_index'] == [47, 47])
    assert own47['weighted_quadratic_projector'] == F(15, 7)
    residual_diagonal, residual_off_upper = F(20, 7), F(-8, 7)
    forced_count = counts[-1]
    upper = forced_count * residual_diagonal + forced_count * (forced_count - 1) * residual_off_upper
    assert upper == F(-60, 7) < 0
    RESULT['rational_projector_rank'] = ranks
    RESULT['minimal_derivative_at_rational_eigenvalue'] = derivative_value
    RESULT['rational_projector_diagonal_by_type'] = diagonal
    RESULT['capacity_certificate'] = {
        'deletion_index': 47, 'forced_count': forced_count, 'maximum_integer_count': 3,
        'zero_projector_eigenvalue': [9, 13], 'weighted_quadratic_block_value': F(15, 7),
        'residual_projector_coefficient': {9: 14, 11: 16, 13: 18},
        'residual_diagonal': residual_diagonal, 'residual_off_diagonal_upper': residual_off_upper,
        'all_ones_quadratic_form_upper_at_forced_count': upper,
        'common_field_switch_only': True, 'rational_projector_sign_parametrization_used': False,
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
