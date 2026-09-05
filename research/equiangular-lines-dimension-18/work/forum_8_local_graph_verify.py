#!/usr/bin/env python3
"""Exact arithmetic audit for the local-graph deductions in AI Forum issue 8.

Run: uv run --no-project forum_8_local_graph_verify.py
Standard library only. This checks identities/constants and finite degree filters;
it does NOT enumerate Seidel matrices or certify nonexistence of 59 lines.
"""
from __future__ import annotations
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import json
import random


def matmul(a: list[list[int]], b: list[list[int]]) -> list[list[int]]:
    bt = list(zip(*b))
    return [[sum(x*y for x, y in zip(row, col)) for col in bt] for row in a]


def audit_seidel_identities(seed: int, n: int = 59) -> dict[str, int]:
    """Algebraic identities hold even for indefinite random test matrices."""
    rng = random.Random(seed)
    s = [[0]*n for _ in range(n)]
    for i, j in combinations(range(n), 2):
        s[i][j] = s[j][i] = rng.choice((-1, 1))
    h = [[s[i][j] + 5*(i == j) for j in range(n)] for i in range(n)]
    h2 = matmul(h, h)
    h3 = matmul(h2, h)
    m = [0]*n
    d = [[0]*n for _ in range(n)]
    triangles = 0
    for i, j, k in combinations(range(n), 3):
        if s[i][j]*s[j][k]*s[k][i] == -1:
            triangles += 1
            for v in (i, j, k):
                m[v] += 1
            for u, v in ((i, j), (i, k), (j, k)):
                d[u][v] += 1
                d[v][u] += 1
    for i in range(n):
        assert h2[i][i] == 83
        assert h3[i][i] == 4301 - 4*m[i]
        assert sum(d[i]) == 2*m[i]
        # Coefficients of a_i in the affine lattice: c_i = row_i(S)-12 e_i.
        coeff = [s[i][j] - 12*(i == j) for j in range(n)]
        assert sum(coeff) % 2 == 0  # integral coefficient of switching root r
        formal_norm = Q(sum(coeff[j]*h[j][k]*coeff[k]
                            for j in range(n) for k in range(n)), 2)
        assert formal_norm == 2*(731-m[i])
        for j in range(n):
            pairing = Q(h2[i][j]-17*h[i][j], 2)
            assert pairing.denominator == 1
            assert pairing == (-1 if i == j else s[i][j]*(25-d[i][j]))
    assert sum(m) == 3*triangles
    assert len({x % 2 for x in m}) == 1
    # Independently count edges after switching and deleting each vertex.
    for i in range(n):
        others = [j for j in range(n) if j != i]
        edges = sum(s[i][j]*s[j][k]*s[k][i] == -1
                    for j, k in combinations(others, 2))
        assert edges == m[i]
    return {"seed": seed, "negative_triangles": triangles, "identities_checked": n*n}


def audit_degree_bound() -> dict:
    allowed = []
    for d in range(58):
        hp, hm = 25-Q(d, 3), 4+Q(d, 2)
        td = 295-hp-hm
        slack = 4897-hp*hp-hm*hm-td*td/16
        factored = -Q(19, 576)*(d-12)*(11*d-420)
        assert slack == factored
        if slack >= 0:
            allowed.append(d)
    assert allowed == list(range(12, 39))
    # At d=12, equality forces a rational nonintegral eigenvalue 33/2.
    assert (295-(25-Q(12, 3))-(4+Q(12, 2)))/16 == Q(33, 2)
    # At d=38, separate residual norm congruences beat the trace allowance.
    a, b = 19, 38
    up_offset = Q(2*a*a, 3)+4*a
    um_offset = Q(b*b, 2)+4*b
    up_min = up_offset-4*(up_offset//4)
    um_min = um_offset-4*(um_offset//4)
    cost = up_min/3+um_min/2
    allowance = -Q(19, 1152)*(38-12)*(11*38-420)
    assert (up_min, um_min, cost, allowance) == (Q(2,3), Q(2), Q(11,9), Q(247,288))
    assert cost > allowance
    return {"raw_degree_interval": [12, 38], "proved_degree_interval": [13, 37],
            "d38_cross_cost_lower_bound": str(cost),
            "d38_cross_cost_upper_bound": str(allowance)}


def audit_dense_base() -> dict:
    assert 65**3 < 525**2
    # tr(S^3) = 23519 + sum(y^3); sum(m_i)=(171535-sum(y^3))/4.
    assert -125*41 + 18*11**3 + 3*11**2*7 + 3*11*65 == 23519
    assert 6*(59*58*57//6)-23519 == 171535
    total_lower = Q(171535-525, 4)
    assert total_lower > 59*724
    degree_table = {}
    for m in range(725, 731):
        ds = [d for d in range(58) if (126-5*d)**2 <= 12*(7308-10*m)]
        degree_table[str(m)] = [min(ds), max(ds)]
    assert degree_table == {"725": [20,30], "726": [21,30], "727": [21,29],
                            "728": [22,28], "729": [23,28], "730": [24,27]}
    return {"sum_m_strict_lower_bound": str(total_lower),
            "maximum_m_interval": [725,730], "psd_degree_intervals": degree_table,
            "m730_degree_interval_after_no_norm_one": [24,26]}


def audit_root_branch() -> dict:
    # Projection onto span(r,y_0,a_0) for m_0=730 and d(0,j)=24.
    gram = [[2,1,0],[1,3,-1],[0,-1,2]]
    coeff = [Q(1,4), Q(1,2), Q(3,4)]
    assert [sum(Q(x)*y for x,y in zip(row,coeff)) for row in gram] == [1,1,1]
    assert sum(coeff) == Q(3,2)
    distributions = []
    for n24 in range(59):
        for n25 in range(59-n24):
            n26 = 58-n24-n25
            if 24*n24+25*n25+26*n26 != 1460:
                continue
            if Q(n24*(4-n24), 2) < 0:
                continue
            distributions.append([n24,n25,n26])
    assert distributions == [[0,48,10],[1,46,11],[2,44,12],[3,42,13],[4,40,14]]
    # Equality n24=4: sum y_P = r+2y_0+3a_0.
    neighbor_counts = {str(d): 4-(1+2+3*(25-d)) for d in (25,26)}
    assert neighbor_counts == {"25":1,"26":4}
    assert 24-14 == 10
    return {"m730_degree_distributions": distributions,
            "n24_4_neighbors_in_degree24_class": neighbor_counts,
            "n24_4_degree25_block_sizes": [10,10,10,10]}


def audit_orthogonal_projection_branch() -> dict:
    # In the n24=4 case the five original core vectors have Gram 4I+J.
    # Its inverse is I/4-J/36. Four B classes have one minus among the last
    # four signs; class C has all four minus. Counts are 10,10,10,10,14.
    signs = []
    for i in range(1,5):
        v = [1]*5
        v[i] = -1
        signs.append(v)
    signs.append([1,-1,-1,-1,-1])
    inverse = [[Q(i==j,4)-Q(1,36) for j in range(5)] for i in range(5)]
    def pairing(u, v):
        return sum(u[i]*inverse[i][j]*v[j] for i in range(5) for j in range(5))
    assert [[pairing(u,v) for v in signs] for u in signs] == [[Q(i==j) for j in range(5)] for i in range(5)]
    return {"five_orthogonal_projection_classes": [10,10,10,10,14],
            "projection_squared_norm": 1, "residual_squared_norm": 4,
            "residual_ambient_dimension": 13}


def main() -> None:
    report = {
        "scope": "Exact identity and constant audit; not an existence or nonexistence certificate.",
        "basis_snapshot": "a33a4a8dcba11703f114bfddd95bcabef2580ffd",
        "degree_bound": audit_degree_bound(),
        "dense_base": audit_dense_base(),
        "root_branch": audit_root_branch(),
        "orthogonal_projection_branch": audit_orthogonal_projection_branch(),
        "algebraic_random_tests": [audit_seidel_identities(seed) for seed in (8,59,730)],
        "status": "all_assertions_passed",
    }
    target = Path(__file__).with_name("forum_8_local_graph_verify.json")
    target.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
