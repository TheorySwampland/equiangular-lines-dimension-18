"""Replay a rational forcing certificate; finite arithmetic is not a Lean proof."""
from pathlib import Path
from fractions import Fraction as F
from math import comb
import hashlib
import json
import time
from model import classes, matrix, negative_cliques, blocks, quadratic_coefficients, psd_rank

HERE = Path(__file__).resolve().parent


def check_certificate(data):
    if (data['N'], data['dimension']) != (58, 18):
        raise ValueError('Certificate theorem parameters changed')
    reps, sizes, _ = classes(6)
    if list(reps) != data['representatives'] or list(sizes) != data['orbit_sizes']:
        raise ValueError('Switching partition mismatch')
    clique_counts = [len(negative_cliques(matrix(6, r))) for r in reps]
    forbidden = [r for r, n in zip(reps, clique_counts) if n]
    if forbidden != data['forbidden_representatives']:
        raise ValueError('Forbidden classes must be regenerated, not assumed')
    model = blocks()
    total = [F(0)] * len(reps)
    for term in data['terms']:
        weight = F(term['weight'])
        if weight < 0:
            raise ValueError('Negative sum-of-squares weight')
        key = (term['anchor_mask'], term['degree'])
        row = quadratic_coefficients(model[key], list(map(F, term['vector'])))
        total = [x + weight*y for x, y in zip(total, row)]
    beta = F(1, 40000)
    if any(x > -beta for x, n in zip(total, clique_counts) if n == 0):
        raise ValueError('No certified negative gap on all allowed six-types')
    # This stronger coefficient comparison forces at least 39 negative K5 subsets.
    if any(x > -beta + F(251, 500)*n for x, n in zip(total, clique_counts)):
        raise ValueError('Quantitative counting comparison failed')
    if list(map(str, total)) != data['coefficients']:
        raise ValueError('Stored coefficients differ from the exact reconstruction')
    lower = F(comb(58, 5), 120480)
    lower_int = -(-lower.numerator // lower.denominator)
    assert lower_int == 39
    return {
        'verified': True,
        'six_point_classes': len(reps),
        'normalized_six_masks': sum(sizes),
        'forbidden_representatives': forbidden,
        'negative_five_counts_in_six_representatives': clique_counts,
        'nonnegative_quadratic_summands': len(data['terms']),
        'largest_matrix_order': max(len(t['vector']) for t in data['terms']),
        'maximum_certificate_vector_entry': max(abs(x) for t in data['terms'] for x in t['vector']),
        'rational_negative_gap': str(beta),
        'largest_allowed_coefficient': str(max(x for x, n in zip(total, clique_counts) if not n)),
        'negative_five_subsets_at_least': lower_int,
        'unrounded_count_lower_bound': str(lower),
        'general_58_decided': False,
        'scope': 'An exact sum-of-nonnegative-forms certificate forcing a negative five-clique; not a 58-line nonexistence proof.'
    }


def check_pseudodata(path):
    data = json.loads(path.read_text())
    q = list(map(F, data['class_probabilities']))
    reps = classes(6)[0]
    assert len(q) == len(reps) and min(q) >= 0 and sum(q) == 1
    forbidden_size = data['forbidden_clique_size']
    assert all(q[j] == 0 for j, r in enumerate(reps)
               if negative_cliques(matrix(6, r), forbidden_size))
    tested = []
    for key, B in blocks(data['N']).items():
        d = len(B[0])
        M = [[sum(q[v]*B[v][i][j] for v in range(len(q))) for j in range(d)] for i in range(d)]
        ok, rank = psd_rank(M)
        assert ok, (path.name, key)
        tested.append({'anchor': key[0], 'degree': key[1], 'rank': rank})
    return {'verified': True, 'N': data['N'], 'forbidden_clique_size': forbidden_size,
            'psd_forms': len(tested), 'checks': tested,
            'scope': 'Feasible six-point pseudodata for the nine stated forms, NOT a line construction.'}


def run():
    start = time.monotonic()
    raw = (HERE/'certificate.json').read_bytes()
    result = check_certificate(json.loads(raw))
    result['input_sha256'] = hashlib.sha256(raw).hexdigest()
    result['pseudodata_controls'] = [check_pseudodata(HERE/name) for name in
                                    ('pseudodata-57-no-five.json', 'pseudodata-58-no-six.json')]
    result['seconds'] = time.monotonic()-start
    (HERE/'verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    return result


if __name__ == '__main__':
    print(json.dumps(run(), ensure_ascii=False, indent=2))
