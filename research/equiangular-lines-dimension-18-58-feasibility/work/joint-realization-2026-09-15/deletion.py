"""Complete ordinary deletion decks, preserving OPEN frontiers.

Mathematical migration of the 59-unit's spectral_deletion_interval.py;
new even-order normalization uses 2*chi_deleted/forced, not chi_deleted.
Floating linear programming only proposes certificates; exact checks decide.
"""
from __future__ import annotations
from fractions import Fraction as F
from math import comb, floor, ceil, lcm
import time
from functools import lru_cache
import sympy as sp
X=sp.Symbol('x')

def rat(x):return F(int(x.p),int(x.q)) if hasattr(x,'q') else F(x)
def pow_interval(a,b,n):
    if n==0:return F(1),F(1)
    if n%2:return a**n,b**n
    return (F(0) if a<=0<=b else min(a**n,b**n)),max(a**n,b**n)
def eval_interval(p,a,b):
    lo=hi=F(0)
    for c in p:
        v=[lo*a,lo*b,hi*a,hi*b];lo=min(v)+c;hi=max(v)+c
    return lo,hi

def sign_at(p,reference,ab):
    a,b=(sp.Rational(v.numerator,v.denominator) for v in ab)
    pol=sp.Poly.from_list(p,X)
    if a==b:return int(sp.sign(pol.eval(a)))
    lo,hi=eval_interval(p,rat(a),rat(b))
    if lo>0:return 1
    if hi<0:return -1
    g=sp.gcd(pol,reference)
    if g.degree()>0 and g.count_roots(a,b)>0:return 0
    for _ in range(80):
        a,b=sp.refine_root(reference,a,b,steps=4)
        lo,hi=eval_interval(p,rat(a),rat(b))
        if lo>0:return 1
        if hi<0:return -1
    raise ArithmeticError('Exact sign unresolved; no exclusion is certified')

def mod4_square(poly,N):
    """2 chi_{X[-i]} == (2x - (-1)^((N-2)/2))*q^2 (mod 4)."""
    if N%2:raise ValueError('Even parent order required')
    sg=(-1)**((N-2)//2);p=[int(v)%4 for v in reversed(poly)]
    z=[0]*(len(p)+1)
    # Inverse of 2x-sg is -sg-2x modulo four.
    for i,v in enumerate(p):z[i]=(z[i]-sg*v)%4;z[i+1]=(z[i+1]-2*v)%4
    q=[z[2*i]%2 for i in range((len(z)+1)//2)];square=[0]*len(z)
    for i,u in enumerate(q):
        for j,v in enumerate(q):
            if i+j<len(z):square[i+j]=(square[i+j]+u*v)%4
    return z==square


def poly_product_mod4(p,q):
    z=[0]*(len(p)+len(q)-1)
    for i,a in enumerate(p):
        for j,b in enumerate(q):z[i+j]=(z[i+j]+a*b)%4
    return z

@lru_cache(maxsize=4096)
def residue_patterns(divisor):
    """All h mod4 with A*h = t(2t-1)*v^2, v monic of degree8 over F2.

    This uses the same 256-residue domain as the pinned spectral-sieve,
    now as prefix restrictions rather than only individual length residues.
    The divisor is MONIC so division in Z/4Z is unambiguous.
    """
    if not divisor or divisor[0]!=1:raise ValueError('Monic residue divisor required')
    a=[int(v)%4 for v in divisor];found=set()
    for bits in range(256):
        v=[1]+[(bits>>i)&1 for i in range(8)]
        p=poly_product_mod4([2,-1,0],poly_product_mod4(v,v));n=len(p)-len(a)+1
        if n<1:raise ValueError('Residue quotient has negative degree')
        q=[]
        for j in range(n):
            c=p[j];q.append(c)
            for k,b in enumerate(a):p[j+k]=(p[j+k]-c*b)%4
        if not any(p):found.add(tuple(q))
    return tuple(sorted(found))

def enumerate_deck(parent,*,budget=300000,seconds=60.0,use_mod4=True,early_mod4=False):
    """parent is chi_X, X=(S-11 I)/2, for an N-order Seidel matrix.

    No cached success flag is accepted. At a resource stop, pending contains
    every not-yet-processed coefficient prefix. It is NOT an empty deck.
    """
    start=time.monotonic();parent=sp.Poly(parent,X,domain=sp.QQ)
    if not parent.is_monic:raise ValueError('Nonmonic characteristic polynomial')
    N=parent.degree();scale=2 if N%2==0 else 1
    squarefree=parent.sqf_part();forced=parent.exquo(squarefree)
    if any(v.q!=1 for v in forced.all_coeffs()):raise ValueError('Nonintegral forced factor')
    if sum(m for _,m in squarefree.intervals())!=squarefree.degree():raise ValueError('Nonreal parent')
    d=squarefree.degree()-1
    if d<2:raise ValueError('Pilot requires at least three distinct eigenvalues')
    f=squarefree.all_coeffs()
    ini=[sp.Rational(scale),scale*(f[1]-sp.Rational(11,2)),scale*(f[2]-sp.Rational(11,2)*f[1]+sp.Rational(N+120,4))]
    if any(v.q!=1 for v in ini):
        return {'N':N,'complete':True,'degree':d,'initial_integral':False,'deck':[],'pending':[],'nodes':0,'target':[], 'reason':'nonintegral forced leading child coefficients'}
    initial=list(map(int,ini));levels={};prefix_table={}
    if early_mod4:
        if N!=58 or not use_mod4:raise ValueError('Early residue port requires the 58-order modular domain')
        A=forced.exquo(sp.Poly(X+8,X)**39)
        pats=residue_patterns(tuple(map(int,A.all_coeffs())))
        for k in range(3,d+1):
            table={}
            for p in pats:table.setdefault(p[:k],set()).add(p[k])
            prefix_table[k]=table
        valid_prefixes={p[:k] for p in pats for k in range(3,d+2)}
    for k in range(2,d+1):
        ref=squarefree.diff((X,d-k))
        iv=ref.intervals(eps=sp.Rational(1,2**48))
        if len(iv)!=k+1 or any(m!=1 for _,m in iv):raise ValueError('Wrong reference root count')
        levels[k]=(ref,[(rat(a),rat(b)) for (a,b),m in iv])
    fixed={};DEN=1<<80
    for k,(ref,ivs) in levels.items():
        rows=[]
        for a,b in ivs:
            row=[]
            for j in range(k+1):
                lo,hi=pow_interval(a,b,k-j);v=comb(d-j,k-j)
                row.append((floor(lo*v*DEN),ceil(hi*v*DEN)))
            rows.append(row)
        fixed[k]=rows
    def linear_box(row,pre):
        lo=hi=0
        for (a,b),v in zip(row,pre):
            lo+=v*(a if v>=0 else b);hi+=v*(b if v>=0 else a)
        return lo,hi
    def valid(pre):
        k=len(pre)-1;ref,ivs=levels[k]
        if early_mod4 and tuple(v%4 for v in pre) not in valid_prefixes:return False
        for i,(row,iv) in enumerate(zip(fixed[k],ivs)):
            lo,hi=linear_box(row,pre);sg=(-1)**(k-i)
            if (sg>0 and lo>=0) or (sg<0 and hi<=0):continue
            if (sg>0 and hi<0) or (sg<0 and lo>0):return False
            p=[v*comb(d-j,k-j) for j,v in enumerate(pre)]
            if sg*sign_at(p,ref,iv)<0:return False
        return True
    def children(pre):
        k=len(pre);lower=[];upper=[]
        for i,row in enumerate(fixed[k]):
            lo,hi=linear_box(row,pre)
            if (k-i)%2==0:lower.append(-(hi//DEN))
            else:upper.append((-lo)//DEN)
        lo,hi=max(lower),min(upper)
        if not early_mod4:return [pre+[v] for v in range(lo,hi+1)]
        residues=prefix_table[k].get(tuple(v%4 for v in pre),())
        choices=sorted(v for r in residues for v in range(lo+((r-lo)%4),hi+1,4))
        return [pre+[v] for v in choices]
    forced_mod=[int(v)%4 for v in reversed(forced.all_coeffs())]
    def child_mod4(pre):
        pp=[0]*(len(pre)+len(forced_mod)-1)
        for i,a in enumerate(reversed(pre)):
            for j,b in enumerate(forced_mod):pp[i+j]=(pp[i+j]+a*b)%4
        return mod4_square(list(reversed(pp)),N)
    pending=[initial];deck=[];nodes=0;raw_leaves=0;reject_mod4=0;bad=0
    while pending and nodes<budget and time.monotonic()-start<seconds:
        pre=pending[-1]
        # Failed algebraic operations retain the current prefix for diagnosis.
        if not valid(pre):pending.pop();nodes+=1;bad+=1;continue
        if len(pre)==d+1:
            accepted=(N%2 or not use_mod4 or child_mod4(pre))
            pending.pop();nodes+=1;raw_leaves+=1
            if accepted:deck.append(pre)
            else:reject_mod4+=1
        else:
            nxt=children(pre);pending.pop();nodes+=1;pending.extend(reversed(nxt))
    target=list(map(int,(scale*parent.diff().exquo(forced)).all_coeffs()))
    if any(target[i]!=N*initial[i] for i in range(3)):raise ValueError('Incorrect parent moments')
    return {'N':N,'scale':scale,'degree':d,'initial_integral':True,'initial':initial,'squarefree':[str(v) for v in f],
            'forced':[int(v) for v in forced.all_coeffs()],'complete':not pending,'deck':deck,'pending':pending,
            'nodes':nodes,'invalid_prefixes':bad,'raw_leaves':raw_leaves,'mod4_rejected':reject_mod4,
            'target':target,'seconds':time.monotonic()-start}

def configuration(record):
    """Verified Farkas certificate or verified rational counts. Never a matrix."""
    if not record['complete']:return {'status':'OPEN_DECK'}
    deck=record['deck']
    if not deck:return {'status':'EXCLUDED_EMPTY_DECK'}
    import numpy as np
    from scipy.optimize import linprog
    # First three coordinates are common. Keep point count plus free suffix.
    cols=[[1,*p[3:]] for p in deck];b=[record['N'],*record['target'][3:]]
    scales=[max(1,abs(z),max(abs(c[i]) for c in cols)) for i,z in enumerate(b)]
    A=np.array(cols,dtype=float).T/np.array(scales)[:,None];bb=np.array(b,dtype=float)/scales
    dual=linprog(bb,A_ub=-A.T,b_ub=np.zeros(len(cols)),bounds=[(-1,1)]*len(b),method='highs')
    if dual.success and dual.fun < -1e-8:
        y=[F(float(z)).limit_denominator(10**8)/t for z,t in zip(dual.x,scales)]
        minimum=min(sum(u*v for u,v in zip(y,c)) for c in cols)
        if minimum<0:y[0]-=minimum
        val=sum(u*v for u,v in zip(y,b))
        if val<0:
            D=lcm(*(v.denominator for v in y));a=[int(v*D) for v in y]
            assert all(sum(u*v for u,v in zip(a,c))>=0 for c in cols)
            return {'status':'EXCLUDED_FARKAS','vector':a,'target_dot':int(val*D),'minimum_column_dot':min(sum(u*v for u,v in zip(a,c)) for c in cols)}
    result=linprog(np.zeros(len(cols)),A_eq=A,b_eq=bb,bounds=(0,None),method='highs')
    if result.success:
        support=[i for i,v in enumerate(result.x) if v>1e-8]
        M=sp.Matrix([[cols[j][i] for j in support] for i in range(len(b))]);rhs=sp.Matrix(b)
        try:
            sol,params=M.gauss_jordan_solve(rhs)
            if params.rows:sol=sol.subs({v:0 for v in params})
            if all(v>=0 for v in sol) and M*sol==rhs:
                return {'status':'RATIONAL_CONFIGURATION','support':support,'weights':[str(v) for v in sol],'integral':all(v.q==1 for v in sol)}
        except (ValueError,ZeroDivisionError):pass
    return {'status':'OPEN_CONFIGURATION','discovery_status':int(result.status)}
