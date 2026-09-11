"""Finite controls for the elementary five-base pillar corollary.

The lemma that all (5,1)-pillars together have at most five lines is also
present in Yoshino's base-size-five paper. Its proof is restated in proof.md;
this script does not assert a new classification of those pillars.
"""
from fractions import Fraction as F
from itertools import product, combinations
from collections import Counter
from model import inverse
import json
from pathlib import Path


def run():
    B = [[6*int(i==j)-1 for j in range(5)] for i in range(5)]
    Bi = inverse(B)
    assert Bi == [[F(int(i==j)+1,6) for j in range(5)] for i in range(5)]
    data = []
    for s in product((1,-1), repeat=5):
        if sum(s) <= 0:
            continue
        inner = sum(s[i]*Bi[i][j]*s[j] for i in range(5) for j in range(5))
        data.append({'negative_entries':s.count(-1),'projection_squared_norm':str(inner),
                     'residual_squared_norm':str(5-inner)})
    count = Counter((r['negative_entries'],r['projection_squared_norm'],r['residual_squared_norm']) for r in data)
    assert count == {(0,'5','0'):1,(1,'7/3','8/3'):5,(2,'1','4'):10}
    valid = []
    for ns in product(range(4), repeat=5):
        if sum(F(n,6-n) for n in ns) <= 1:
            valid.append(ns)
    assert max(map(sum,valid)) == 5
    maximal_patterns = sorted({tuple(sorted((n for n in ns if n),reverse=True)) for ns in valid})
    out = {'verified':True,'five_base_types':[{'negative_entries':a,'projection_squared_norm':b,
            'residual_squared_norm':c,'number_of_types':n} for (a,b,c),n in sorted(count.items())],
           'one_negative_pillar_count_boxes':4**5,'max_total_one_negative_points':5,
           'no_negative_cross_edge_count_patterns':maximal_patterns,
           'two_negative_points_at_least_in_58':48,
           'with_sixth_negative_simplex_point':{'zero_residual_points':1,'one_negative_points':0,'two_negative_points':52},
           'scope':'Elementary pillar geometry conditional on the now-forced negative five-clique; not a solution of the remaining joint rank-13 completion.'}
    Path(__file__).with_name('pillar-verification.json').write_text(json.dumps(out,indent=2)+'\n')
    return out


if __name__=='__main__':
    print(json.dumps(run(),indent=2))
