"""Exact count-moment audit of the archived all-harmonic pseudodata.

This script does NOT repeat the old Gegenbauer PSD/tail proof, solve the
strengthened relaxation, or exclude a complete 58-line spectrum. It rebuilds
point orbits and their integer-count moments without the old decoder.
"""
from __future__ import annotations
import argparse
from collections import defaultdict
from fractions import Fraction as F
import gzip
import hashlib
from itertools import combinations, permutations, product
import json
from math import floor
from pathlib import Path
import time

SOURCE_SHA256 = '5e9f0800e1c34622b66c91e4a23285bf4b5084c0035cfd596f8660950b0533cf'
HERE = Path(__file__).resolve().parent

def key(t):
    return tuple(t[0]), tuple(t[1])

def transform(t, perm):
    neg, signs = t
    extended = (*perm, 4)
    out = [0] * 4
    for i in range(4):
        out[perm[i]] = signs[i]
    return tuple(sorted(extended[i] for i in neg)), tuple(out)

def inverse(B):
    n = len(B)
    M = [[F(x) for x in row] + [F(i == j) for j in range(n)] for i, row in enumerate(B)]
    determinant = F(1)
    for j in range(n):
        pivot = next(i for i in range(j, n) if M[i][j])
        if pivot != j:
            M[pivot], M[j] = M[j], M[pivot]
            determinant = -determinant
        v = M[j][j]
        determinant *= v
        M[j] = [x / v for x in M[j]]
        for i in range(n):
            if i != j:
                v = M[i][j]
                M[i] = [a - v*b for a, b in zip(M[i], M[j])]
    return [row[n:] for row in M], determinant

def decode(data):
    perms = list(permutations(range(4)))
    p, q = {}, {}
    for record in data['point_orbits']:
        for perm in perms:
            a = transform(key(record['type']), perm)
            value = F(record['p'])
            if a in p:
                assert p[a] == value
            p[a] = value
    for record in data['pair_orbits']:
        for perm in perms:
            a = transform(key(record['left']), perm)
            b = transform(key(record['right']), perm)
            a, b = sorted((a, b))
            k = a, b, record['sign']
            value = F(record['p'])
            if k in q:
                assert q[k] == value
            q[k] = value
    assert all(x >= 0 for x in p.values()) and all(x >= 0 for x in q.values())
    assert sum(p.values()) == 1
    types = sorted(p)
    orbits, seen = [], set()
    for a in types:
        if a not in seen:
            orbit = sorted({transform(a, perm) for perm in perms})
            orbits.append(orbit)
            seen.update(orbit)
    assert len(types) == 104 and len(orbits) == 10
    def at(a, b):
        a, b = sorted((a, b))
        return sum(q.get((a, b, sign), F(0)) for sign in (-1, 1))
    for a in types:
        assert sum(at(a, b) for b in types) == p[a]
    return types, orbits, p, q, at

def convolution_caps(caps):
    coefficients = [1]
    for cap in caps:
        result = [0] * (len(coefficients) + cap)
        for i, v in enumerate(coefficients):
            for j in range(cap+1):
                result[i+j] += v
        coefficients = result
    return coefficients

def run(witness_path):
    start = time.monotonic()
    raw = gzip.decompress(witness_path.read_bytes()) if witness_path.suffix == '.gz' else witness_path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SOURCE_SHA256
    data = json.loads(raw)
    assert data['N'] == 58 and data['main_count'] == 49
    types, orbits, p, q, at = decode(data)
    n = 49
    means = [n*sum(p[a] for a in o) for o in orbits]
    second = [[n*(n-1)*sum(at(a,b) for a in o for b in oo) + (means[i] if i == j else 0)
               for j, oo in enumerate(orbits)] for i, o in enumerate(orbits)]
    assert sum(means) == n
    assert all(sum(second[i]) == n*means[i] for i in range(10))

    # Independent sparse contraction of all unordered records, restoring multiplicities.
    index = {a: i for i, o in enumerate(orbits) for a in o}
    sparse = [[F(0) for _ in orbits] for _ in orbits]
    for (a,b,sign), value in q.items():
        i, j = index[a], index[b]
        sparse[i][j] += n*(n-1)*value
        if a != b:
            sparse[j][i] += n*(n-1)*value
    for i in range(10):
        sparse[i][i] += means[i]
    assert sparse == second

    tests = []
    for mask in range(1, 1023):
        ids = [i for i in range(10) if mask >> i & 1]
        mu = sum(means[i] for i in ids)
        mu2 = sum(second[i][j] for i in ids for j in ids)
        a = floor(mu)
        gap = mu2-(2*a+1)*mu+a*(a+1)
        tests.append({'mask':mask, 'orbit_indices':ids, 'mean':str(mu), 'second':str(mu2),
                      'integer_threshold':a, 'gap':str(gap)})
    bad = [t for t in tests if F(t['gap']) < 0]
    assert len(bad) == 26
    assert all(t['mask'] ^ 1023 in {b['mask'] for b in bad} for t in bad)
    simple = next(t for t in tests if t['orbit_indices'] == [2,9])
    assert sum(len(orbits[i]) for i in [2,9]) == 10
    assert F(simple['gap']) == -F(2303790132417,31250000000000)
    assert simple['integer_threshold'] == 1
    assert all(F(t['gap']) >= 0 for t in tests if len(t['orbit_indices']) == 1)
    single_type_gaps = []
    for a in types:
        mu = n*p[a]; mu2 = mu+n*(n-1)*at(a,a); k = floor(mu)
        single_type_gaps.append(mu2-(2*k+1)*mu+k*(k+1))
    assert min(single_type_gaps) >= 0

    # Finite controls for the exact elementary integer-polynomial inequality.
    controls = 0
    for x in range(50):
        for a in range(49):
            assert (x-a)*(x-a-1) >= 0
            controls += 1
    # Fractional expectation is permissible: an actual integer-valued mixture.
    mu, mu2 = F(3,2), F(5,2)
    assert mu2-3*mu+2 == 0

    # Count a deliberately weak integer-orbit relaxation, NOT actual configurations.
    B = [[5 if i == j else (-1 if max(i,j)<5 else (1 if min(i,j)>=5 else 1-2*(abs(i-j)==5)))
          for j in range(9)] for i in range(9)]
    R, determinant = inverse(B)
    assert determinant == 32000
    caps, weights, projections = [], [], []
    for o in orbits:
        T, s = o[0]; b = [1-2*(i in T) for i in range(5)] + list(s)
        g = sum(F(b[i])*R[i][j]*b[j] for i in range(9) for j in range(9))
        assert g > 1
        caps.append(min(n, len(o)*floor(F(4)/(g-1))))
        weights.append(sum(s[i] == -1 for i in T if i < 4))
        projections.append(str(g))
    assert set(weights) == {0,1}
    dp = {(0,0): 1}
    for cap,h in zip(caps,weights):
        nxt = defaultdict(int)
        for (s,k), number in dp.items():
            for x in range(min(cap,n-s)+1):
                if k+h*x <= 16:
                    nxt[s+x,k+h*x] += number
        dp = nxt
    loose_count = sum(dp.get((n,h),0) for h in range(12,17))
    one = convolution_caps([c for c,h in zip(caps,weights) if h])
    zero = convolution_caps([c for c,h in zip(caps,weights) if not h])
    assert loose_count == sum(one[h]*zero[n-h] for h in range(12,17)) == 722268491

    return {'verified_finite_count_audit':True, 'source_witness_sha256':SOURCE_SHA256,
            'scope':'Exact integer-count cuts on ONE archived all-harmonic pseudodata; not strengthened-model infeasibility.',
            'types':104, 'orbits':[{'index':i,'representative':o[0],'size':len(o),
                                     'mean':str(means[i]),'projection_squared_norm':projections[i],
                                     'loose_upper_count':caps[i],'exchange_incidence_weight':weights[i]}
                                    for i,o in enumerate(orbits)],
            'union_tests':1022, 'violating_unions':bad, 'violating_union_count':26,
            'complement_pairs':13, 'simple_certificate':simple,
            'individual_orbit_tests':10,'individual_orbit_violations':0,
            'individual_type_tests':104,'individual_type_violations':0,
            'integer_polynomial_controls':controls,
            'fractional_mean_positive_control':{'mean':'3/2','second_moment':'5/2','gap':0},
            'loose_count_relaxation':{'exact_count':loose_count,'sum':49,'bounds':caps,
                                     'exchange_weight_range':[12,16],
                                     'meaning':'Exact size of a deliberately weak count domain; not a remaining-spectrum count or runtime estimate.'},
            'not_executed':['Reoptimization after adding the new cuts','Old 40-degree PSD and infinite-tail revalidation',
                            'Integer orbit-count branch-and-bound','Six-pillar simultaneous-completion search'],
            'new_complete_spectra_excluded':0,'general_58_decided':False,
            'seconds':time.monotonic()-start}

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--witness',type=Path,default=HERE/'witness.json.gz')
    parser.add_argument('--output',type=Path,default=HERE/'verification.json')
    args = parser.parse_args()
    result = run(args.witness)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('verified_finite_count_audit','union_tests','violating_union_count',
                                         'simple_certificate','loose_count_relaxation','seconds')},indent=2))
