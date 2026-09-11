"""Independent coordinates / symbolic audit. Optional SymPy dependency.

This does not prove ADE classification or the universal written argument.
It reconstructs all numerical root data without the reflection-orbit code.
"""
from pathlib import Path
from itertools import combinations,product
from fractions import Fraction as F
from collections import Counter
import sympy as s
import json,time
HERE=Path(__file__).resolve().parent

def ambient(kind,n):
    if kind=='A':
        out=[]
        for i,j in product(range(n+1),repeat=2):
            if i==j:continue
            v=[0]*(n+1);v[i]=2;v[j]=-2;out.append(tuple(v))
        return out
    if kind=='D':
        out=[]
        for i,j in combinations(range(n),2):
            for a,b in product((-2,2),repeat=2):
                v=[0]*n;v[i]=a;v[j]=b;out.append(tuple(v))
        return out
    rs=ambient('D',8)+[v for v in product((-1,1),repeat=8) if sum(z<0 for z in v)%2==0]
    if n<=7:rs=[v for v in rs if v[6]+v[7]==0]
    if n==6:rs=[v for v in rs if v[5]==v[6]]
    assert len(rs)=={6:72,7:126,8:240}[n]
    return rs

def audit_roots():
    rows=[];root_total=0
    for kind,ns in [('A',range(1,12)),('D',range(4,12)),('E',range(6,9))]:
        for n in ns:
            rs=ambient(kind,n);root_total+=len(rs)
            pos={v for v in rs if sum(x*(2**i) for i,x in enumerate(v))>0}
            simple=sorted(v for v in pos if not any(tuple(a-b for a,b in zip(v,w)) in pos for w in pos))
            assert len(simple)==n
            B=s.Matrix(simple);G=B*B.T/4;I=G.inv()
            coeff=I*B*s.Matrix(rs).T/4
            assert all(v.q==1 for v in coeff)
            assert all((I[i,i]+2*I[i,j]+I[j,j])>s.Rational(3,2) for i in range(n) for j in range(n))
            for i in range(n):
                if I[i,i]<=s.Rational(3,2):rows.append((kind,n,str(I[i,i]),sum(v==1 for v in coeff.row(i))))
    data=json.loads((HERE/'verification.json').read_text())
    primary=Counter((k,n,q,h) for k,n,j,q,h in data['height_table']['weights'])
    assert Counter(rows)==primary
    # Rebuild E7 dual coset condition in the independent simple system.
    rs=ambient('E',7);pos={v for v in rs if sum(x*2**i for i,x in enumerate(v))>0}
    simple=sorted(v for v in pos if not any(tuple(a-b for a,b in zip(v,w)) in pos for w in pos))
    G=s.Matrix(simple)*s.Matrix(simple).T/4;I=G.inv();j=next(j for j in range(7) if I[j,j]==s.Rational(3,2))
    assert G.det()==2
    for a in product((0,1),repeat=7):
        c=I*s.Matrix(a)
        if c[j].q==1:assert all(v.q==1 for v in c)
    return {'coordinate_root_count':root_total,'short_fundamental_weights':len(rows),'E7_dual_cosets_checked':128}

def audit_pairs():
    import verify
    types=[(0,3,4,7),(0,3,8,11),(0,1,4,9,13),(0,5,8,9)]
    count=0
    for a,b in sorted({(a,b) for ts in types for a,b in product(ts,repeat=2)}):
        got=[]
        for z,eps in product(range(-15,16),(-1,1)):
            P=s.Matrix([[a,z],[z,b]]);Q=s.Matrix([[15-a,3*eps-z],[3*eps-z,15-b]])
            residue=a%3 if a%3 and b%3 else 0
            if P.det()>=0 and Q.det()>=0 and (z*z-a*b)%4==0 and z%3==residue:
                got.append((z,eps))
        assert got==verify.signed_pairs(a,b);count+=1
    return count

def audit_identities():
    m,n4,u,v,n9,n5,a,b,c,d,e=s.symbols('m n4 u v n9 n5 a b c d e')
    # Negative square-class-one, one h4 direction: solve independent equations.
    sol=s.solve([2*u-v-n4,4*(n4+u)+v-48],[n4,v],dict=True)[0]
    assert s.expand(sol[n4]-(16-2*u))==0 and s.expand(sol[v]-(4*u-16))==0
    assert s.simplify((84+9*n9-48*m).subs(n9,8*(m-4)))==24*m-204
    # One/two h5 directions: eliminate frame equations, without using verifier formulas.
    sol1=s.solve([5*n5+8*(a+b)+9*n9-48*m,25*n5+16*a+4*b+9*n9-240],[b,n9],dict=True)[0]
    assert s.expand(sol1[b]-(12*m-60+5*n5+2*a))==0
    sol2=s.solve([n5+b+e-16,4*n5+4*a+b+16*c+9*d-96,5*n5+8*(a+b+c)+9*(d+e)-48*m],[a,d,e],dict=True)[0]
    assert s.expand(sol2[a]-(12*m-60+2*n5+b/2+2*c))==0
    # D10+A1 actual rational root Gram, followed by centering.
    ws=[]
    for j in range(1,10):
        for sign in (-1,1):
            w=[0]*11;w[0]=1;w[j]=sign;ws.append(w)
    W=s.Matrix(ws)*s.Matrix(ws).T
    W=W.row_join(s.zeros(18,1)).col_join(s.zeros(1,19));W[18,18]=2
    P=2*(W-s.ones(19)*s.Rational(2,3))
    assert W.rank()==11 and P.rank()==10
    assert P[18,18]==s.Rational(8,3)
    assert 2*sum(x*x for x in P.row(18))==s.Rational(704,9)
    # All direct eigenvalues of the centered Gram are nonnegative: this is a
    # genuine height slice, but it cannot be embedded in the required frame.
    assert all(ev>=0 for ev in P.eigenvals())
    return {'symbolic_eliminations':4,'actual_D10_A1_centered_rank':10,'actual_D10_A1_energy':'704/9'}

def run():
    start=time.monotonic();out={'verified':True,'scope':'Independent finite audit, not formalization of the universal theorem',
        'roots':audit_roots(),'pair_tables':audit_pairs(),'identities':audit_identities(),'seconds':time.monotonic()-start}
    (HERE/'independent-audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2));return out
if __name__=='__main__':run()
