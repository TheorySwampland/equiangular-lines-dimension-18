"""Exact arithmetic and positive controls for cross-dimensional implications.

The cited theorems N(14)=28, N(15)=36, N(16)=40, N(17)=48 are
external mathematical dependencies, NOT proved by this script. No complete
16/17-dimensional classification, 58-line construction, or global exclusion
is asserted. The 57-line seed is inherited from the preceding route review.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
SEED = HERE.parent / 'route-review-2026-09-12'
sys.path.insert(0, str(SEED))
from construction import build
from exact import mul


def run():
    # Dependency values from published dimension-specific theorems.
    maxima = {14: 28, 15: 36, 16: 40, 17: 48}
    supports = []
    for r in range(1, 5):
        d = 18-r
        relative = (24*d)//(25-d)
        supports.append({'projection_dimension': r,
                         'orthogonal_complement_dimension': d,
                         'external_upper_bound': maxima[d],
                         'support_at_least_for_58': 58-maxima[d],
                         'relative_bound_only_support': 58-relative})
    assert [r['support_at_least_for_58'] for r in supports] == [10,18,22,30]

    alpha = F(1,5)
    projected = [(s*alpha-alpha*alpha)/(1-alpha*alpha) for s in (1,-1)]
    assert projected == [F(1,6), F(-1,4)]
    defects = []
    for d,n in [(16,40),(17,48),(18,58),(21,126),(22,176),(23,276)]:
        defect = F(n*(n+24))-F(25*n*n,d)
        defects.append({'dimension':d,'line_count':n,
                        'frame_defect_squared':str(defect),
                        'relative_bound_for_cosine_one_fifth':str(F(24*d,25-d))})
    assert defects[2]['frame_defect_squared'] == '754/9'
    assert all(F(z['frame_defect_squared']) == 0 for z in defects[3:])

    W,G = build()  # Exact PSD and rank 18 checked in the inherited seed builder.
    n = len(G)
    S = [[G[i][j]-5*(i==j) for j in range(n)] for i in range(n)]
    S2 = mul(S,S)
    supports_seen = Counter()
    for i,j in combinations(range(n),2):
        different = sum(S[i][k] != S[j][k] for k in range(n) if k not in (i,j))
        assert S2[i][j] == n-2-2*different
        for sign in (-1,1):
            c = [G[k][i]+sign*G[k][j] for k in range(n)]
            t = sum(bool(z) for z in c)
            supports_seen[t] += 1
            expected = 2 + (different if sign == -1 else n-2-different)
            assert t == expected
            assert t >= n-48  # Positive control, not a proof of the external bound.
        assert abs(S2[i][j]) <= 98-n
    assert sum(supports_seen.values()) == 3192
    assert min(supports_seen) == 23
    max_offdiag = max(abs(S2[i][j]) for i,j in combinations(range(n),2))
    assert max_offdiag == 13

    # Anchor projection, independently computed from the entire seed Gram.
    # Switch every non-anchor representative to pair +1 with the anchor.
    values = {F(G[0][i]*G[0][j]*G[i][j]-F(1,5),F(24,5))
              for i,j in combinations(range(1,n),2)}
    assert values == {F(1,6),F(-1,4)}
    return {
        'verified_finite_checks': True,
        'scope': 'Elementary consequences of external dimension bounds and exact positive controls; not a new full-spectrum exclusion.',
        'external_dimension_bounds': maxima,
        'support_bounds': supports,
        'universal_58_pair_constraint': {'different_sign_count_min':8,
                                       'different_sign_count_max':48,
                                       'off_diagonal_abs_S_squared_max':40},
        'anchor_projection_inner_products':list(map(str,projected)),
        'frame_defects':defects,
        'positive_control':{'seed_lines':n,'rank':18,
                            'pairs':n*(n-1)//2,
                            'signed_sum_difference_tests':sum(supports_seen.values()),
                            'minimum_tested_support':min(supports_seen),
                            'maximum_off_diagonal_abs_S_squared':max_offdiag,
                            'support_histogram':dict(sorted(supports_seen.items()))},
        'seed_source_sha256':{f:hashlib.sha256((SEED/f).read_bytes()).hexdigest()
                              for f in ('construction.py','exact.py')},
        'not_executed':['Complete 16/17-dimensional benchmark search',
                        'Global application of these support cuts to the 58 candidate ledger',
                        'Construction by lifting a 17-dimensional extremal system'],
        'new_complete_parent_spectra_excluded':0,
        'general_58_decided':False
    }

if __name__ == '__main__':
    result = run()
    (HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False,indent=2))
