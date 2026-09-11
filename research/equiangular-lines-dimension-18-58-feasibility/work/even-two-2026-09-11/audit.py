"""Independent finite audit. SymPy is optional, not a default proof dependency.

This reconstructs type pairs by two 2x2 PSD tests, checks the generated
factor library by exact factorization and real-root counting, and counts
norm-two products by an independent norm-one/norm-two factor split.
"""
from pathlib import Path
from itertools import product
from collections import Counter
from math import comb
from fractions import Fraction as F
import json,time
import sympy as sp
import verify, low_domain

HERE=Path(__file__).resolve().parent

def split_count(fs):
    # A product of nonzero integral constants with absolute value two has
    # exactly one norm-two irreducible factor, counted with multiplicity one.
    units=Counter((d,t,q,p[-1]) for p,d,t,q in fs if abs(p[-1])==1)
    twos=[(d,t,q,p[-1]) for p,d,t,q in fs if abs(p[-1])==2]
    dp={(0,0,0,1):1}
    for (d,t,q,c),L in sorted(units.items(),reverse=True):
        nxt={}
        for (D,T,Q,C),n in dp.items():
            for k in range(min((9-D)//d,(20-Q)//q)+1):
                key=(D+k*d,T+k*t,Q+k*q,C*c**k)
                nxt[key]=nxt.get(key,0)+n*comb(L+k-1,k)
        dp=nxt
    result={-2:0,2:0}
    for d,t,q,c in twos:
        for s in (-1,1):
            result[c*s]+=dp.get((10-d,1-t,21-q,s),0)
    return result,len(units),len(twos)

def run():
    start=time.monotonic();primary=verify.run();x=sp.Symbol('x');pair_checks=0
    for sign,ts in ((1,(0,3,4,7,8)),(-1,(0,1,4,5,8,9))):
        for a,b in product(ts,repeat=2):
            actual=[]
            for z,s in product(range(-10,11),(-1,1)):
                if not a or not b:
                    if z==0:actual.append((z,s))
                    continue
                residue=(3 if sign==1 else 1) if (a%2 and b%2) else 2 if (a+b)%2 else 0
                if z%4!=residue:continue
                M=sp.Matrix([[a,z],[z,b]])
                Q=sp.Matrix([[10-a,2*s-z],[2*s-z,10-b]])
                if M.det()>=0 and Q.det()>=0:actual.append((z,s))
            assert actual==primary['pair_tables'][str(sign)][f'{a},{b}'];pair_checks+=1
    graph_checks=0
    # Independently build Dynkin trees by arms; compare ranks by determinant
    # over GF(2), rather than the primary bit-vector elimination.
    from sympy.polys.matrices import DomainMatrix
    for kind,n,r in primary['ade_mod2_table']:
        if kind=='A':
            ed=[(i,i+1) for i in range(n-1)]
        else:
            arms=(1,1,n-3) if kind=='D' else (1,2,n-4)
            ed=[];last=1
            for length in arms:
                prev=0
                for _ in range(length):ed.append((prev,last));prev=last;last+=1
            assert last==n
        C=2*sp.eye(n)
        for i,j in ed:C[i,j]=C[j,i]=-1
        rank=DomainMatrix.from_Matrix(C).convert_to(sp.GF(2)).rank()
        assert rank==r;graph_checks+=1
    fs,_,_=low_domain.factor_library();real_count=0
    for p,d,t,q in fs:
        f=sp.Poly.from_list(p,x,domain=sp.ZZ)
        assert f.is_irreducible and f.count_roots(-sp.oo,sp.oo)==d
        assert -p[1]==t and (p[1]**2-(2*p[2] if d>=2 else 0))==q
        real_count+=1
    independent,groups,twos=split_count(fs)
    assert independent=={-2:1062,2:912}==low_domain.count_domain(fs)
    o,a=sp.symbols('o a');e=(96-o-4*a)/8
    assert sp.expand(o-8*e-4*a-(2*o-96))==0
    # Re-derive the high-type row square from the zero row sum.
    nminus=(o+8)/4
    assert sp.expand(81+9*nminus+(o-1-nminus)-(3*o+96))==0
    out={'verified':True,'ordered_pair_tables_rebuilt':pair_checks,
         'Dynkin_trees_rebuilt_by_arms':graph_checks,
         'irreducible_factors_exactly_refactored_and_root_counted':real_count,
         'independent_grouped_unit_factor_count':groups,'norm_two_factor_count':twos,
         'independent_low_subdomain_counts':independent,'symbolic_row_identities':2,
         'seconds':time.monotonic()-start,
         'scope':'Independent finite checks; not a formalization of the written proof or of the cited classical 1/3-line theorem.'}
    (HERE/'independent-audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    return out
if __name__=='__main__':print(json.dumps(run(),indent=2))
