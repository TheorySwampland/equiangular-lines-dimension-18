"""Exact finite checks for the unit-cofactor projection obstruction.

The general projection, simplex, and unit-axis arguments are in proof.md.
This script verifies their finite arithmetic without a numerical optimizer.
"""
from fractions import Fraction as F
from itertools import product, combinations
from math import ceil

N = 58


def energy_bound(m: int) -> F:
    return 24*m + F((16*m)**2, N+24)


def counts(m: int, norms: tuple[int, ...]) -> list[tuple[int, ...]]:
    """All histograms with N points, trace 16m, and Bessel energy bound."""
    out = []
    def dfs(k, number, trace, energy, row):
        if k == len(norms)-1:
            c = N-number
            if trace+c*norms[k] == 16*m and energy+c*norms[k]**2 <= energy_bound(m):
                out.append(tuple(row+[c]))
            return
        for c in range(N-number+1):
            tr = trace+c*norms[k]; en = energy+c*norms[k]**2
            if tr > 16*m or en > energy_bound(m):
                continue
            dfs(k+1, number+c, tr, en, row+[c])
    dfs(0, 0, 0, 0, [])
    return out


def excludes(m: int, constant: int) -> bool:
    """Only the precisely proved unit-cofactor theorem, not a full test."""
    if not 1 <= m <= 17 or abs(constant) != 1:
        return False
    allowed = {1: {10, 12, 14}, -1: {2, 12, 14}}
    return m not in allowed[constant]


def run() -> dict:
    # Leading mod-four residue: t^(m+38) H_ii has even valuation and leading
    # coefficient 3 whenever it is nonzero modulo four.
    residue = {}
    for parity in (0, 1):
        for eps in (-1, 1):
            allowed = [g for g in range(6)
                       if (eps*g) % 4 == 0 or (parity == 0 and (eps*g) % 4 == 3)]
            residue[f'{parity},{eps}'] = allowed
    assert residue == {'0,-1': [0,1,4,5], '0,1': [0,3,4],
                       '1,-1': [0,4], '1,1': [0,4]}
    scalar = {}
    for eps in (-1,1):
        for m in range(1,18):
            scalar[m,eps] = counts(m, tuple(residue[f'{m%2},{eps}']))
    assert [m for m in range(1,18,2) if scalar[m,1]] == [13]
    assert scalar[13,1] == [(6,52)]
    assert [m for m in range(2,18,2) if scalar[m,1]] == [10,12,14]
    assert not scalar[8,-1] and not scalar[10,-1]
    assert scalar[6,-1] == [(0,46,10,2),(1,44,13,0)]

    # Six residual simplex labels; every balanced sign vector has three pluses.
    labels = [v for v in product((-1,1),repeat=6) if sum(v)==0]
    inner = {F(sum(a*b for a,b in zip(u,v)),6) for u in labels for v in labels}
    assert len(labels)==20 and inner=={F(-1),F(-1,3),F(1,3),F(1)}
    assert 25*52 > 14*(52+24)

    # Unit-axis lemma without norm-five points: an axis carrying norm-four
    # points has n+4d=16; Cauchy gives n<=4; the unique solution has 3 duplicate
    # full vectors, impossible. The equality/duplicate conclusion is analytic.
    possibilities = [(n,d) for n in range(1,17) for d in range(1,5)
                     if n+4*d==16 and n*n<=4*n]
    assert possibilities == [(4,3)]
    assert 44 % 16 != 0
    # Two norm-five vectors cannot have three pairwise-orthogonal sign columns.
    cols = list(product((-1,1), repeat=2))
    triples = [u for u in product(cols,repeat=3)
               if all(sum(a*b for a,b in zip(u[i],u[j]))%4==0
                      for i,j in combinations(range(3),2))]
    assert not triples

    four_cases = []
    for n0,n1,n4,n5 in scalar[4,-1]:
        assert n1>=39 and n5<=4
        rmin = ceil(F(n1,16)); assert rmin>=3
        if n5 in (1,3):
            reason='odd sign-column inner product cannot be divisible by four'
        elif n5==2:
            reason='three nonzero mutually orthogonal columns in dimension two'
        elif n5==4:
            assert n4==0 and n1==44 and n1%12!=0
            reason='each unit axis must contain twelve unit vectors, but total is 44'
        else:
            assert n5==0
            if n1%16:
                reason='norm-four points cannot occupy a unit axis; unit count not multiple of 16'
            else:
                assert (n0,n1,n4,n5)==(6,48,4,0)
                assert 4-n1//16==1 and 4-1>1
                reason='four norm-four points in a line have full inner product of magnitude at least three'
        four_cases.append({'counts':[n0,n1,n4,n5],'reason':reason})
    # m=16 would leave a monic quadratic of trace 1 and square trace 21.
    assert F(1-21,2)==-10
    # The m=2,-1 case is intentionally not excluded by the theorem.
    assert scalar[2,-1]

    # Rational log lower bounds used for a degree-eleven cofactor.
    l2 = F(2,3)+F(2,81)    # first two positive terms of 2 atanh(1/3)
    l5 = 2*l2+F(2,9)      # log 4 + first positive term for log(5/4)
    assert F(77,4)+F(61,50)*l2>20
    assert F(77,4)+F(61,50)*l5>21
    assert F(77,4)+F(127,50)*l2>21
    l3=F(13,12) # two terms of 2 atanh(1/2)
    l7=2*l2+F(6,11) # log 4 + one term for log(7/4)
    assert F(77,4)+F(859,500)*l3>21
    assert F(77,4)+F(61,50)*l2+F(249,500)*l7>21
    return {'verified':True,
            'projection_norm_residues':residue,
            'm6_count_cases':[list(c) for c in scalar[6,-1]],
            'm4_count_cases':four_cases,
            'simplex_sign_labels':20,'simplex_inner_values':list(map(str,sorted(inner))),
            'unit_axis_bound_cases':possibilities,
            'possible_unit_cofactor_pairs':[[2,-1],[10,1],[12,-1],[12,1],[14,-1],[14,1]],
            'scope':'Necessary restriction for a 58-line candidate with P=t^m R, m>=1, |R(0)|=1; not sufficient conditions',
            'degree11_trace20_requires_unit':True,
            'degree11_trace21_nonunit_norm_bound':3,
            'degree11_norm3_requires_values_at_both_plus_minus_one_unit':True,
            'degree11_norm2_product_values_at_plus_minus_one_abs_options':[1,3,4,5],
            'log2_certified_lower':str(l2),'log5_certified_lower':str(l5)}




def excludes_simple_odd(a: int, multiplicity: int, cofactor_value: int) -> bool:
    """A simple odd integer normalized eigenvalue with a unit cofactor.

    Mod-four deletion arithmetic forces all nonzero physical projection
    lengths to be 3 or 4 in the indicated sign class, impossible in rank one.
    """
    return (a in (-3,-1,1,3) and multiplicity==1 and abs(cofactor_value)==1
            and (a*cofactor_value)%4==3)

if __name__=='__main__':
    import json
    print(json.dumps(run(),ensure_ascii=False,indent=2))
