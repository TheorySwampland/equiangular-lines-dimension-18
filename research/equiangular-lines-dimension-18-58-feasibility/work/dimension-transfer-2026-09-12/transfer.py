"""Exact low-dimensional controls and codimension-one completion.

All coordinates W represent physical vectors W/sqrt(18). The seed is the
previous unit's independently implemented, published A5^3 construction.
No completeness over all 17-dimensional 48-line configurations is claimed.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from math import lcm
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'route-review-2026-09-12'
sys.path.append(str(PREVIOUS))
from construction import build
from exact import inv, mul, trans, submatrix, psd_rank
from completion import sphere, reorder, maximum_clique


def basis_indices(G, indices):
    basis = []
    for i in indices:
        if psd_rank(submatrix(G, basis+[i])) == (True, len(basis)+1):
            basis.append(i)
    return basis


def projection_candidates(G, indices, basis):
    """Enumerate every sign vector modulo global sign, imposing ALL core lines.

    Returns the exact norm, signature, and inverse-Gram times signature.
    Does not assume the projected norm equals the full norm five.
    """
    B = submatrix(G, basis)
    assert psd_rank(B) == (True, len(basis))
    R = inv(B)
    den = lcm(*(x.denominator for row in R for x in row))
    C = [[int(x*den) for x in row] for row in R]
    assert mul(B, C) == [[den*int(i == j) for j in range(len(B))] for i in range(len(B))]
    M = mul(C, submatrix(G, basis, indices))
    d = len(basis)
    b = [1]*d
    y = [sum(row) for row in C]
    q = sum(y)
    products = [sum(row[j] for row in M) for j in range(len(indices))]
    out = []
    ball = 0
    for k in range(1 << (d-1)):
        if k:
            j = (k & -k).bit_length()
            delta = -2*b[j]
            q += 2*delta*y[j] + delta*delta*C[j][j]
            for i in range(d):
                y[i] += delta*C[i][j]
            for h in range(len(indices)):
                products[h] += delta*M[j][h]
            b[j] = -b[j]
        if q > 5*den:
            continue
        ball += 1
        if all(abs(x) == den for x in products):
            out.append((tuple(b), F(q, den), tuple(y)))
    assert len({b for b, q, y in out}) == len(out)
    return out, C, den, ball


def universal_pair_bound(N, dimension, disagreement):
    """Lower bound on tr(F^2) after compression to span(v_i,v_j).

    The pair has been oriented to have inner product +1; disagreement
    excludes its two indices. All quantities use norm-five vectors.
    """
    b = disagreement
    a = N-2-b
    plus = 6+F(a, 3)
    minus = 4+F(b, 2)
    return plus*plus+minus*minus+(5*N-plus-minus)**2/(dimension-2)


def run(include_benchmark=True):
    W, G = build()
    selected = {
        15: list(range(36)),
        16: [i for i, w in enumerate(W) if w[18] == 0 and w[20]+w[22] == 0],
        17: [i for i, w in enumerate(W) if w[18]+w[20]+w[22] == 0],
    }
    assert {d:len(I) for d, I in selected.items()} == {15:36, 16:40, 17:48}
    assert all(psd_rank(submatrix(G, I)) == (True, d) for d, I in selected.items())
    G36 = submatrix(G, selected[15])
    assert mul(G36, G36) == [[12*x for x in row] for row in G36]
    accepted = [b for b in range(57) if universal_pair_bound(58, 18, b) <= 4756]
    assert accepted == list(range(10, 40))
    pair_controls = 0
    for i, j in combinations(range(57), 2):
        b = sum(G[i][h] != G[i][j]*G[j][h] for h in range(57) if h not in (i,j))
        assert universal_pair_bound(57, 18, b) <= 57*81
        pair_controls += 1

    # A whole 48-line hyperplane core, not just a basis, is fixed here.
    I = selected[17]
    B = basis_indices(G, I)
    proposals, C, den, ball = projection_candidates(G, I, B)
    assert len(B) == 17 and len(proposals) == 36 and ball == 1844
    assert {q for b, q, y in proposals} == {F(11,3)}
    # The fixed positive normal part in W-coordinates is (2,-2)^3.
    WB = [W[i] for i in B]
    lifted = []
    for b, q, y in proposals:
        projected = [F(sum(WB[i][j]*y[i] for i in range(17)), den) for j in range(24)]
        for sign in (1,-1):
            w = [sign*x+(2*(-1)**(j%2) if j >= 18 else 0) for j,x in enumerate(projected)]
            assert all(x.denominator == 1 for x in w)
            lifted.append(tuple(map(int,w)))
    assert len(set(lifted)) == 72
    assert all(sum(x*x for x in v) == 90 for v in lifted)
    assert all(abs(sum(a*b for a,b in zip(v,W[i]))) == 18 for v in lifted for i in I)

    # Nine explicit independent color classes: block and doubled Pasch pair.
    colors = []
    for v in lifted:
        active = [j for j in range(3) if any(v[6*j:6*j+6])]
        assert len(active) == 1
        block = active[0]
        negative = {j for j in range(6) if v[6*block+j] < 0}
        assert len(negative) == 3 and all(abs(x) == 3 for x in v[6*block:6*block+6])
        doubled = [j for j in range(3) if {2*j,2*j+1} <= negative]
        assert len(doubled) == 1
        colors.append((block,doubled[0]))
    assert sorted(Counter(colors).values()) == [8]*9
    edges = 0
    for i,j in combinations(range(72),2):
        compatible = abs(sum(a*b for a,b in zip(lifted[i],lifted[j]))) == 18
        if colors[i] == colors[j]:
            assert not compatible
        edges += compatible
    seed_outside = [i for i in range(57) if i not in I]
    assert len(seed_outside) == 9
    assert all(tuple(W[i]) in set(lifted) for i in seed_outside)
    assert edges == 1080

    # The smaller tight core has extra, mixed-block projections too.
    B15 = basis_indices(G, selected[15])
    p15,C15,D15,ball15 = projection_candidates(G, selected[15], B15)
    assert len(p15) == 84 and all(q == 3 for b,q,y in p15)
    vectors15=[]
    for b,q,y in p15:
        w=[F(sum(W[B15[i]][j]*y[i] for i in range(15)),D15) for j in range(24)]
        assert all(x.denominator == 1 for x in w)
        vectors15.append(tuple(map(int,w)))
    patterns=Counter(sum(any(w[6*j:6*j+6]) for j in range(3)) for w in vectors15)
    assert patterns == {1:30,3:54}
    assert all(sum(a*b for a,b in zip(u,v))%6 == 0 for u in vectors15 for v in vectors15)
    mixed = next(w for w in vectors15 if sum(any(w[6*j:6*j+6]) for j in range(3)) == 3)
    mixed = tuple(x+(3*(-1)**(j%2) if j >= 20 else 0) for j,x in enumerate(mixed))
    assert sum(x*x for x in mixed) == 90
    assert all(abs(sum(a*b for a,b in zip(mixed,W[i]))) == 18 for i in range(36))
    # This 37th line is an actual countercontrol to restricting the 36-core
    # extensions to the single-block family used by the known 57 construction.

    benchmark = None
    if include_benchmark:
        B16 = basis_indices(G, selected[16])
        V,C16,D16,A = sphere(submatrix(G,B16))
        vi={tuple(v):i for i,v in enumerate(V)}
        seed=[vi[tuple(G[B16[0]][k]*G[b][k] for b in B16)] for k in selected[16] if k not in B16]
        A,order=reorder(A,list(range(len(V))))
        ids={old:i for i,old in enumerate(order)}
        best,nodes=maximum_clique(A,[ids[i] for i in seed])
        assert len(V)==327 and len(best)==24 and nodes==3476
        benchmark={'dimension':16,'seed_lines':40,'basis_indices':B16,
                   'all_signatures':32768,'compatible_positions':327,
                   'maximum_additional_clique':24,'search_nodes':nodes,
                   'scope':'Fixed-basis completion only, NOT a new proof for every 16-dimensional configuration'}

    return {'verified':True,'scope':'Universal necessary inequalities and conditional lift theorem; general 58 undecided',
            'seed_sections':{str(d):{'line_count':len(I),'rank':d,'indices':I} for d,I in selected.items()},
            'universal_pair':{'disagreement_range':[10,39],'signed_S_squared_range':[-22,36],
                              'quadratic_slack_numerator':[-209,10304,-78848],'denominator':576,
                              'actual_57_pair_controls':pair_controls},
            'lift':{'fixed_core_lines':48,'core_rank':17,'basis_indices':B,'inverse_denominator':den,
                    'all_signatures':65536,'norm_ball_positions':ball,'projective_projection_positions':36,
                    'projection_norm':'11/3','height_squared':'4/3','lifted_positions':72,'edges':edges,
                    'independent_color_classes':9,'class_sizes':[8]*9,'maximum_new_lines':9,
                    'maximum_total_lines':57,'coverage':'Only the explicitly specified 48-line core'},
            'tight_core':{'core_lines':36,'rank':15,'frame_constant':12,'all_signatures':16384,
                          'projected_positions_mod_sign':84,'single_block_positions':30,'mixed_block_positions':54,
                          'projection_squared_norm':3,'remaining_squared_norm':2,'residual_dimension':3,
                          'complete_extension_problem_solved':False,'mixed_37th_W_vector':list(mixed)},
            'benchmark_16':benchmark}

if __name__ == '__main__':
    import json
    print(json.dumps(run(),indent=2))
