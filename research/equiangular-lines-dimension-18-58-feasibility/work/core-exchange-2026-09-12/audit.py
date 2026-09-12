"""Independent rational-coordinate audit and limited four-exception controls.

Uses SymPy for independent matrix operations. The scalar witnesses below
are NOT 58-line Gram matrices and do NOT satisfy a claimed complete SDP.
"""
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
import hashlib
import importlib.util
import json
import sys
import time
import sympy as s

HERE = Path(__file__).resolve().parent


def weighted_coordinates():
    """Positive metric on R^20; the physical subspace has dimension 18."""
    D = s.diag(s.Rational(1,5), *([6]*5), *([s.Rational(10,3)]*5), *([1]*9))
    H = s.eye(5)-s.ones(5)/5
    E = s.diag(s.ones(1), H, H, s.eye(9))
    fs = [H[:,i] for i in range(5)]
    def col(z,u,y,r):
        return s.Matrix([z,*u,*y,*r])
    cs = [col(1,f,s.zeros(5,1),s.zeros(9,1)) for f in fs]
    xs = [col(3,-f/3,f,s.zeros(9,1)) for f in fs]
    vs = cs+xs
    V = s.Matrix.hstack(*vs)
    B = V.T*D*V
    assert B == s.BlockMatrix([[6*s.eye(5)-s.ones(5),s.ones(5)-2*s.eye(5)],
                              [s.ones(5)-2*s.eye(5),4*s.eye(5)+s.ones(5)]]).as_explicit()
    assert V.rank() == 9 and E.rank() == 18 and E*V == V
    z = sum(cs,s.zeros(20,1))
    outer = lambda v,w: v*w.T*D
    C = sum((outer(v,v) for v in cs),s.zeros(20))
    X = sum((outer(v,v) for v in xs),s.zeros(20))
    M = sum((outer(c,x)+outer(x,c) for c,x in zip(cs,xs)),s.zeros(20))
    A = (46*E-3*outer(z,z)+2*C+X+2*M)/3
    assert A.T*D == D*A and E*A == A and s.trace(A*A) == 4712
    checked = 0
    for T in combinations(range(5),2):
        t = s.Matrix([s.Rational(int(i in T))-s.Rational(2,5) for i in range(5)])
        for j in range(5):
            incident = int(j in T)
            r = ([s.Rational(6,5),s.Rational(4,5),s.Rational(2,5),s.Rational(2,5)]+[0]*5
                 if incident else [s.Rational(8,5),s.Rational(4,5)]+[0]*7)
            v = col(1,-t/3,-(3*fs[j]+t)/5,r)
            assert E*v == v and (v.T*D*v)[0] == 5
            b = V.T*D*v
            assert list(b) == [-1 if i in T else 1 for i in range(5)]+[-1 if i == j else 1 for i in range(5)]
            F = C+X+outer(v,v)
            assert s.trace(F*F) == 11*(11+24)
            assert s.trace(F*A) == s.Rational(238*11+80+16*incident,3)
            assert s.trace((F-A)*(F-A)) == s.Rational(3*11**2-404*11+13976-32*incident,3)
            checked += 1
    return {'rational_ambient_dimension':20,'physical_dimension':18,
            'actual_eleven_line_controls':checked,'operator_norm_squared':4712,
            'method':'Explicit positive weighted coordinates, not the abstract five-operator Gram contraction'}


def negative_cores(B):
    out=[]
    for I in combinations(range(B.rows),5):
        w=[1]+[-B[I[0],j] for j in I[1:]]
        if all(w[a]*w[b]*B[I[a],I[b]] == -1 for a in range(5) for b in range(a)):
            z=s.zeros(B.rows,1)
            for i,sign in zip(I,w):z[i]=sign
            out.append(z)
    return out


def scalar_controls(data):
    results={}
    for name,entry in data.items():
        labels=entry['labels'];h=5+len(labels)
        B=s.eye(h)*5
        for i in range(h):
            for j in range(i):
                B[i,j]=B[j,i]=(-1 if i<5 or (j<5 and j==labels[i-5]) else 1)
        assert B.is_positive_definite and B.rank()==9
        inv=B.inv();types=[];signature=[];norm=[]
        for T in combinations(range(5),2):
            for signs in product((-1,1),repeat=4):
                v=s.Matrix([-1 if i in T else 1 for i in range(5)]+list(signs))
                g=(v.T*inv*v)[0]
                if g <= 5:
                    types.append([list(T),list(signs)]);signature.append(v);norm.append(g)
        assert types==entry['types']
        n=entry['counts'];assert len(n)==len(types) and all(isinstance(a,int) and a>=0 for a in n)
        assert sum(n)==49
        for a,g in zip(n,norm):
            if g>1:assert a <= s.floor(4/(g-1))
        cores=negative_cores(B);slacks=[]
        for z in cores:
            fixed=sum(abs(v)==3 for v in z.T*B)
            assert all(abs(v)!=5 for v in z.T*B)
            extra=0
            for count,b in zip(n,signature):
                value=(z.T*b)[0]
                if count:assert abs(value)!=5
                extra+=count*int(abs(value)==3)
            slacks.append(fixed+extra-4)
        assert min(slacks)>=0 and max(slacks)<=1
        T=sum((a*b*b.T for a,b in zip(n,signature)),s.zeros(h))
        trace_projection=s.trace(inv*T)
        square_projection=s.trace(inv*T*inv*T)
        energy=h*(h+24)+2*h*49+square_projection+(5*49-trace_projection)**2/9
        assert energy==s.Rational(entry['energy']) and 4756-energy==s.Rational(entry['slack'])
        assert energy<=4756
        results[name]={'types':len(types),'count':sum(n),'anchor_rank':9,
                       'within_anchor_negative_cores':len(cores),'minimum_core_slack':min(slacks),'maximum_core_exceptions':4+max(slacks),
                       'compression_energy':str(energy),'energy_slack':str(4756-energy),
                       'scope':'Only stated integer counts, within-anchor minimum-core constraints, type capacities, and scalar compression; NOT full Gram or anchored PSD feasibility'}
    return results


def size_audit():
    # Independent recursion over multiplicities of each possible pillar size.
    vals=[]
    def rec(size,slots,total,square,capacity,counts):
        if size==13:
            if slots==0 and total==52 and square<=356 and capacity<=Fraction(13,5):
                vals.append(tuple(x for x,m in enumerate(counts) for _ in range(m)))
            return
        for m in range(slots+1):
            t=total+m*size;q=square+m*size*size
            a=capacity+Fraction(m*size,27-size)
            if t>52 or q>356 or a>Fraction(13,5):continue
            if t+(slots-m)*12<52:continue
            rec(size+1,slots-m,t,q,a,counts+[m])
    rec(0,10,0,0,Fraction(0),[])
    vals.sort()
    digest=hashlib.sha256(json.dumps(vals,separators=(',',':')).encode()).hexdigest()
    assert len(vals)==2522 and digest=='63acecf4256394ae5946887c42fcdd8d175f28598761464e1b627d51ebacc901'
    return {'unordered_vectors':len(vals),'sha256':digest,'method':'Pillar-size multiplicities, not ordered-size recursion'}


def run():
    start=time.monotonic()
    raw=(HERE/'scalar-controls.json').read_bytes();data=json.loads(raw)
    result={'verified':True,'coordinates':weighted_coordinates(),
            'limited_scalar_controls':scalar_controls(data),'size_audit':size_audit(),
            'scalar_controls_sha256':hashlib.sha256(raw).hexdigest(),
            'scope':'Independent finite arithmetic and actual eleven-line positive controls; no formal proof of general 58 nonexistence',
            'seconds':time.monotonic()-start}
    # Negative testing of both a count constraint and the independently recomputed energy.
    import copy
    bad=copy.deepcopy(data);bad['double']['counts'][0]+=1
    try:scalar_controls(bad)
    except AssertionError:pass
    else:raise AssertionError('Count corruption accepted')
    bad=copy.deepcopy(data);bad['single']['energy']='0'
    try:scalar_controls(bad)
    except AssertionError:pass
    else:raise AssertionError('Energy corruption accepted')
    result['mutations_rejected']=['wrong_total_count','fabricated_energy']
    (HERE/'independent-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str)+'\n')
    return result


if __name__=='__main__':
    print(json.dumps(run(),ensure_ascii=False,indent=2,default=str))
