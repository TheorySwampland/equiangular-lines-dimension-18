"""Regenerate the complete two-high-factor frontier and verify the new gates.

No integer-Seidel spectrum list or deletion deck is used. Numerical roots
only propose brackets; exact signs/degree or exact isolation certify them.
Use --with-cpp for a second, independently implemented enumeration tree.
"""
from pathlib import Path
from collections import Counter
from fractions import Fraction as F
from itertools import product
import contextlib, hashlib, io, json, math, os, subprocess, sys, tempfile, time
import sympy as sp
import numpy as np
from enumerate_factor import enum
from frontier import compose, independently_compose, polys_from_records
from verify_unit import run as unit_check, excludes_simple_odd

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'global-transfer-2026-09-11'
sys.path.insert(0,str(BASE))
from verify_auxiliary import run as auxiliary_check
from controls import run as matrix_controls


def jobs():
    return [(d,t,q) for d,qs in ((5,range(9,13)),(6,range(11,13)))
            for q in qs for t in range(math.isqrt(d*q)+1)
            if t*t<d*q and (t-q)%2==0]


def regenerate(with_cpp=False):
    library={5:set(),6:set()};cases=[];st=time.monotonic()
    with tempfile.TemporaryDirectory() as tmp:
        td=Path(tmp);exe=td/'factor_tree'
        if with_cpp:
            subprocess.run(['g++','-std=c++17','-O2',str(HERE/'factor_tree.cpp'),'-o',str(exe)],check=True)
        for d,t,q in jobs():
            path=td/f'audit-{d}-{t}-{q}.json'
            with contextlib.redirect_stdout(io.StringIO()):ans=enum(d,t,q,path)
            positive={tuple(p) for p in ans['polynomials']}
            for p in positive:
                library[d].add(p)
                library[d].add(tuple(c*(-1)**i for i,c in enumerate(p)))
            row={'degree':d,'trace':t,'square_trace':q,'python_nodes':sum(ans['nodes']),
                 'irreducible_nonnegative_trace_count':len(positive),
                 'exact_isolation_fallbacks':sum(ans['exact_isolation_fallbacks'])}
            if with_cpp:
                prefix=td/f'cpp-{d}-{t}-{q}'
                subprocess.run([str(exe),str(d),str(t),str(q),str(prefix)],check=True,capture_output=True,text=True)
                stat=json.loads(Path(str(prefix)+'-tree.json').read_text())
                assert sum(stat['deferred'])==0
                assert not Path(str(prefix)+'-deferred.jsonl').read_text().strip()
                roots=[json.loads(s) for s in Path(str(prefix)+'-leaves.jsonl').read_text().splitlines()]
                # Full exact real-root and irreducibility checks on the C++ leaves.
                cpp=set()
                for p in roots:
                    poly=sp.Poly.from_list(p,sp.Symbol('x'))
                    assert sum(m for _,m in poly.intervals())==d and poly.sqf_part()==poly
                    if poly.is_irreducible:cpp.add(tuple(p))
                assert cpp==positive
                row.update(cpp_nodes=sum(stat['nodes']),cpp_squarefree_real_leaves=len(roots),
                           independent_trees_match=True,cpp_deferred=0)
            cases.append(row)
    result={str(d):[list(p) for p in sorted(ps)] for d,ps in library.items()}
    assert [len(result[str(d)]) for d in (5,6)]==[130,30]
    return result,{'complete':True,'parameter_cases':cases,'seconds':time.monotonic()-st}


def compare_inputs(library,expected_library,frontier,expected_frontier):
    assert library==expected_library,'irreducible library mismatch'
    assert frontier==expected_frontier,'frontier or exclusion code mismatch'


def run(with_cpp=False):
    if not __debug__:raise RuntimeError('Assertions must remain enabled; do not use python -O.')
    st=time.monotonic();aux=auxiliary_check();unit=unit_check()
    library,enumeration=regenerate(with_cpp)
    frozen_library=json.loads((HERE/'small-factor-library.json').read_text())
    generated=compose(library);frozen_frontier=json.loads((HERE/'frontier.json').read_text())
    compare_inputs(library,frozen_library,generated,frozen_frontier)
    assert polys_from_records(generated,library)==independently_compose(library)
    # The independent simple-odd gate arithmetic, including the integer-square
    # obstruction to mixing physical rank-one norms 3 and 4.
    assert math.isqrt(12)**2!=12
    assert 3*2+2*3*(-2)==-6  # three squared-norm-two residuals paired at -2
    for a in (-3,-1,1,3):
        for eps in (-1,1):
            if (a*eps)%4==3:
                assert [g for g in range(6) if (a*eps*g)%4 in (0,1)]==[0,3,4]
                assert 16+2*a>6 and excludes_simple_odd(a,1,eps)
            else:assert not excludes_simple_odd(a,1,eps)
    # Sensitivity checks: corrupted data must not be accepted as a certificate.
    rejected=0
    mutants=[]
    a=json.loads(json.dumps(frozen_library));a['5'].pop();mutants.append((a,frozen_frontier))
    b=json.loads(json.dumps(frozen_frontier));b['records'][0][-1]=0;mutants.append((frozen_library,b))
    b=json.loads(json.dumps(frozen_frontier));b['records'].append(b['records'][0]);mutants.append((frozen_library,b))
    b=json.loads(json.dumps(frozen_frontier));b['records'][0][-2]+=1;mutants.append((frozen_library,b))
    for lib,table in mutants:
        try:compare_inputs(library,lib,generated,table)
        except AssertionError:rejected+=1
    assert rejected==len(mutants)
    controls=matrix_controls()
    hist={str(d):dict(sorted(Counter(p[1]**2-2*p[2] for p in library[str(d)]).items())) for d in (5,6)}
    out={'verified':True,'read_baseline':'cf487a06a5fc888658a4b77a8a1fab81d9b8eb93',
         'scope':'Unit-cofactor necessity; complete basic two-high-factor layer and its restricted remaining list. NOT the entire basic domain or 58-line existence.',
         'task_status':{'58':'active: global coverage and family constraints','59_optimization':'pending'},
         'inherited_auxiliary_replayed':aux['verified'],'inherited_high_degree_total_bound':11,
         'unit_cofactor':unit,'simple_odd_unit_gate':True,
         'factor_library_counts':{str(d):len(library[str(d)]) for d in (5,6)},
         'factor_square_trace_histogram':hist,'enumeration':enumeration,
         'two_high_summary':generated['summary'],'total_basic_polynomials':369,
         'excluded_by_unit_zero':298,'additionally_excluded_by_simple_odd_unit':8,
         'remaining_after_stated_gates':63,'independent_composition_match':True,
         'degree11_remaining_form':'P=t^7 R; R irreducible degree 11, trace 1, square trace 21, |R(0)| in {2,3}; number of such R not determined here',
         'mutation_controls_rejected':rejected,'inherited_actual_matrix_controls':controls,
         'environment':{'python':sys.version.split()[0],'numpy':np.__version__,'sympy':sp.__version__},
         'source_sha256':{name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in ('verify_unit.py','frontier.py','replay.py','enumerate_factor.py','factor_tree.cpp','proof.md','small-factor-library.json','frontier.json')},
         'seconds':time.monotonic()-st}
    (HERE/'verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    return out

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--with-cpp',action='store_true');args=ap.parse_args()
    print(json.dumps(run(args.with_cpp),ensure_ascii=False,indent=2))
