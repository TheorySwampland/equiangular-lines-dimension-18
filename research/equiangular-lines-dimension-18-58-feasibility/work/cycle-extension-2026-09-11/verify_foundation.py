"""Self-contained exact recovery of ID20's four deletion types and projectors.

Only this fixed parent spectrum is used. Neither a previous enumeration JSON
nor a numerical optimizer is required. Finite matrix controls supplement the
universal divisibility proof, which is in proof-axis.md.
"""
from fractions import Fraction as F
from itertools import combinations, product
from math import prod,ceil,floor
from pathlib import Path
import json
import numpy as np
import sympy as s
P=Path(__file__).resolve().parent

def conv(a,b):
    c=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):c[i+j]+=x*y
    return c

def strong57(a):
    co=a[::-1]
    if any(co[k]%2 for k in range(1,len(co),2)):return False
    h=[co[k]%2 for k in range(0,len(co),2)];sq=conv(h,h)
    return all((v+(sq[k] if k<len(sq) else 0)-2*(sq[k-1] if 0<=k-1<len(sq) else 0))%4==0 for k,v in enumerate(co))

def run():
    x=s.Symbol('x');ts=[-8,-2,-1,0,1];multiplicity=[40,3,1,6,8]
    basis=[s.Poly(prod(x-u for j,u in enumerate(ts) if i!=j),x) for i in range(5)]
    den=[prod(t-u for j,u in enumerate(ts) if i!=j) for i,t in enumerate(ts)]
    verts=[]
    for ids in combinations(range(5),3):
        M=s.Matrix([[1]*3,[ts[i] for i in ids],[ts[i]**2 for i in ids]])
        w=M.inv()*s.Matrix([1,s.Rational(-11,2),s.Rational(89,2)])
        if min(w)<0:continue
        p=sum(2*w[j]*basis[i].as_expr() for j,i in enumerate(ids));verts.append(s.Poly(p,x).all_coeffs())
    assert all(v[:3]==[2,9,9] for v in verts)
    boxes=[(ceil(min(v[k] for v in verts)),floor(max(v[k] for v in verts))) for k in (3,4)]
    forced=s.Poly((x+8)**39*(x+2)**2*x**5*(x-1)**7,x);fo=list(map(int,forced.all_coeffs()))
    result=[];weights=[];tested=0
    for a in range(boxes[0][0],boxes[0][1]+1):
        for b in range(boxes[1][0],boxes[1][1]+1):
            tested+=1;cs=[2,9,9,a,b];p=s.Poly(sum(c*x**(4-i) for i,c in enumerate(cs)),x)
            w=[F(int(p.eval(t)),2*d) for t,d in zip(ts,den)]
            if min(w)<0 or w[0]<=0:continue
            if not strong57(conv(fo,cs)):continue
            result.append(cs);weights.append(w)
    expected=[[2,9,9,-5,-7],[2,9,9,-4,-4],[2,9,9,-1,-3],[2,9,9,0,0]]
    assert result==expected
    A=s.Matrix([[1]*4,[p[3] for p in result],[p[4] for p in result]])
    goal=s.Matrix([58]+[2*sum(m*int(p.all_coeffs()[i]) for m,p in zip(multiplicity,basis)) for i in (3,4)])
    k=s.Symbol('k');family=s.Matrix([k,15-k,44-k,k-1]);assert A*family==goal
    assert A.rank()==3 and list(A.nullspace()[0])==[1,-1,-1,1]
    assert [i for i in range(-1,18) if min(family.subs(k,i))>=0]==list(range(1,16))
    # The sole simple root is 9. Its projector has diagonal 0 or 1/14;
    # rank one makes all nonzero coordinates equal in absolute value.
    assert [w[2] for w in weights]==[F(0),F(1,14),F(0),F(1,14)]
    projector_table=[]
    for w in weights:
        projector_table.append({'E7':str(w[1]),'E9':str(w[2]),'E11':str(w[3]),'E13':str(w[4]),'U_norm':str(72*w[1]),'V_norm':str(32*w[3]),'physical13_norm':str(18*w[4])})
    # Orthogonal spectral formulas checked on every eigenvalue.
    for lam in (-5,7,9,11,13):
        f=-(lam+5)*(lam-9)*(lam-11)*(lam-13)//8
        assert f==(72 if lam==7 else 0)
        g=-(lam+5)*(lam-7)*(lam-9)*(lam-13)//8
        assert g==(32 if lam==11 else 0)
        m=(lam+5)-(lam+5)*(lam-11)//2-(28 if lam==9 else 0)
        assert m==({7:36,11:16}.get(lam,0))
    rng=np.random.default_rng(20260911);controls=0
    for n in (2,4,6,10,58):
        for _ in range(10):
            T=rng.integers(0,2,size=(n,n),dtype=np.int64)*2-1;S=np.triu(T,1);S=S+S.T;I=np.eye(n,dtype=np.int64);K=S+5*I
            assert not np.any((K@K)%2) and not np.any((K@K@K)%4)
            F4=(S+5*I)@(S-9*I)@(S-11*I)@(S-13*I)
            assert not np.any(F4%8);controls+=1
    # Enumerate A2-dual norms <=5. The formula also provides an a-priori bound:
    # m^2+mn+n^2 >= (m^2+n^2)/2, hence |m|,|n|<=2 suffices.
    norms={F(4,3)*(a*a+a*b+b*b) for a,b in product(range(-3,4),repeat=2) if F(4,3)*(a*a+a*b+b*b)<=5}
    assert norms=={F(0),F(4,3),F(4)} and norms&{F(5),F(4),F(1)}=={F(4)}
    out={'verified':True,'fixed_spectrum':{'-5':40,'7':3,'9':1,'11':6,'13':8},'tail_boxes':boxes,'box_points':tested,
      'complete_deletion_types':result,'projection_table':projector_table,'count_family':['k','15-k','44-k','k-1'],'initial_k':list(range(1,16)),
      'divisibility_controls':controls,'A2_dual_norms_at_most_5':list(map(str,sorted(norms))),
      'axis_lemma_contradiction':'44+4*d=72 forces d=7, while each core cycle forces an even d',
      'analytic_axis_lemma_reference':'proof-axis.md','scope':'Fixed parent foundation; finite controls do not replace the general arithmetic and root argument'}
    (P/'foundation-verification.json').write_text(json.dumps(out,indent=2,default=int)+'\n');print(json.dumps(out,indent=2,default=int));return out
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Do not disable assertions')
    run()
