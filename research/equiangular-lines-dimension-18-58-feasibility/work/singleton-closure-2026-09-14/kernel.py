"""Exact anchored Gram completion. All scope restrictions are explicit.

The first nine lines are a negative-five core and four singleton exceptions,
with the first row switched positive. All later lines are main points. The
completed configuration is required to have minimum exception count >=4.
This is a CONDITIONAL branch, not a classification of all 58-line matrices.
"""
from __future__ import annotations
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, permutations, product
from math import comb, isqrt, lcm
import numpy as np
import sympy as sp

DIMENSION=18
TARGET=58
MIN_EXCEPTIONS=4

class ResourceGuard(RuntimeError):
    """A guard leaves a branch OPEN; it never establishes nonexistence."""

def require(test, message):
    if not bool(test):raise ValueError(message)

def root_gram(rank=13):
    require(rank in (9,13,14,15,16), 'unsupported explicit control prefix')
    n=rank
    K=np.full((n,n),1,dtype=np.int64);np.fill_diagonal(K,5)
    for i in range(5):
        for j in range(i):K[i,j]=K[j,i]=-1
        for j in range(4):K[i,5+j]=K[5+j,i]=1-2*int(i==j)
    for j in range(9,n):
        t=[1,1,1,-1,-1] if j<13 else [1,1,-1,1,-1]
        K[:5,j]=K[j,:5]=t;K[5:9,j]=K[j,5:9]=[-1,1,1,1]
    s=np.ones(n,dtype=np.int64);s[1:6]=-1
    return s[:,None]*K*s[None,:]

def psd_basis(K):
    """Exact rational Schur elimination, including singular pivots."""
    n=len(K);A=[[Fraction(int(x)) for x in row] for row in K]
    require(all(len(row)==n for row in A), 'nonsquare Gram')
    require(all(A[i][j]==A[j][i] for i in range(n) for j in range(i)), 'asymmetric Gram')
    basis=[]
    for k in range(n):
        d=A[k][k]
        if d<0:return None
        if not d:
            if any(A[k][j] for j in range(k+1,n)):return None
            continue
        basis.append(k)
        for i in range(k+1,n):
            for j in range(i,n):A[i][j]=A[j][i]=A[i][j]-A[i][k]*A[k][j]/d
    return basis

def check_core(K):
    K=np.asarray(K,dtype=np.int64);n=len(K)
    require(n>=9 and np.array_equal(K[:9,:9],root_gram(9)), 'wrong nine-line anchor')
    require(all(K[i,i]==5 and all(abs(int(K[i,j]))==1 for j in range(i)) for i in range(n)), 'wrong equiangular entries')
    require(all(abs(int(K[0,j]-sum(K[i,j] for i in range(1,5))))==1 for j in range(9,n)), 'non-main appended point')
    basis=psd_basis(K)
    require(basis is not None and len(basis)<=DIMENSION, 'inadmissible PSD/rank')
    return basis

def int_bound(value):
    if int(value)>=2**60:raise ResourceGuard('int64 bound exceeded')

def positions(K):
    """All main-point projections, modulo global sign, to the core span.

    This does NOT choose independent residual directions. Norm remainders
    are retained, and all dependent core columns are checked.
    """
    K=np.asarray(K,np.int64);basis=check_core(K);r=len(basis)
    require(basis[0]==0,'orientation anchor missing')
    R=sp.Matrix(K[np.ix_(basis,basis)].tolist()).inv()
    D=lcm(*(int(x.q) for x in R));Cobj=(D*R).tolist()
    mx=max(abs(int(x)) for row in Cobj for x in row);int_bound(r*r*mx);int_bound(5*D)
    C=np.array(Cobj,dtype=np.int64)
    require(sp.Matrix(K[np.ix_(basis,basis)].tolist())*sp.Matrix(C.tolist())==D*sp.eye(r),'inverse identity')
    masks=np.arange(1<<(r-1),dtype=np.int64);V=np.ones((len(masks),r),np.int64)
    for j in range(1,r):V[:,j]=1-2*((masks>>(j-1))&1)
    delta=5*D-np.einsum('ij,ij->i',V@C,V)
    keep=(delta==0) if r==DIMENSION else (delta>=0)
    V=V[keep];delta=delta[keep];masks=masks[keep]
    int_bound(5*r*r*mx)
    H=V@C@K[basis,:]
    keep=(abs(H)==D).all(axis=1)&(abs(H[:,0]-H[:,1:5].sum(axis=1))==D)
    return {'basis':basis,'rank':r,'D':D,'C':C,'V':V[keep],
            'd':delta[keep],'H':H[keep]//D,'masks':masks[keep],
            'raw_signatures':1<<(r-1)}

def negative_cores(K,size=5):
    K=np.asarray(K,np.int64);out=[]
    for I in combinations(range(len(K)),size):
        s=(1,)+tuple(-int(K[I[0],j]) for j in I[1:])
        if all(s[i]*s[j]*K[I[i],I[j]]==-1 for i in range(size) for j in range(i)):
            out.append((I,s))
    return out

def marks(K,H):
    """Lower exception counts for EVERY negative-five core contained in K.

    abs(z.v)=5 produces a negative-six core and is forbidden by global
    minimum >=4. No upper exception bound or probability relaxation is used.
    """
    cs=negative_cores(K);Z=np.zeros((len(cs),len(K)),np.int64)
    for i,(I,s) in enumerate(cs):Z[i,list(I)]=s
    base=(abs(K@Z.T)==3).sum(axis=0);v=H@Z.T
    allowed=~(abs(v)==5).any(axis=1);E=abs(v)==3
    return cs,Z,base,E,allowed

def square_class(x):
    x=int(x);require(x>=0,'negative residual norm')
    if x==0:return 0
    ans=1;p=2
    while p*p<=x:
        e=0
        while x%p==0:x//=p;e^=1
        if e:ans*=p
        p+=1
    return ans*x

def graph_classes(K,P):
    r=P['rank'];require(r in (17,18), 'graph needs residual dimension <=1')
    V=P['V'];d=P['d'];H=P['H'];o=np.ones(len(V),np.int64)
    if r==17:
        pos=np.flatnonzero(d>0);V=np.r_[V,V[pos]];H=np.r_[H,H[pos]]
        o=np.r_[o,-np.ones(len(pos),np.int64)];d=np.r_[d,d[pos]]
    cl=np.array([square_class(x) for x in d],np.int64)
    # A zero-only completion at rank17 would make all 58 vectors rank<=17,
    # excluded by 17*(58*82)<(58*5)^2.
    for c in ([0] if r==18 else sorted(set(map(int,cl))-{0})):
        ids=np.flatnonzero((cl==0)|(cl==c));W=V[ids];dd=d[ids];oo=o[ids]
        if len(ids)>5000:raise ResourceGuard('graph vertex guard')
        Q=W@P['C']@W.T;D=P['D']
        A=np.zeros(Q.shape,dtype=bool)
        if len(Q):
            mx=D+max(abs(int(x)) for x in Q.flat);int_bound(mx*mx)
            md=max(map(int,dd),default=0);int_bound(md*md)
            prod=dd[:,None]*dd[None,:];orient=oo[:,None]*oo[None,:]
            for s in (-1,1):
                diff=s*D-Q
                A|=(diff*diff==prod)&((prod==0)|(np.sign(diff)==orient))
            np.fill_diagonal(A,False)
        adj=[sum(1<<int(j) for j in np.flatnonzero(row)) for row in A]
        yield {'class':c,'V':W,'d':dd,'o':oo,'H':H[ids],'adj':adj,'A':A,'D':D}

def choose_block(K,P):
    cs,Z,base,E,good=marks(K,P['H']);choices=[]
    for k,c in enumerate(base):
        l=MIN_EXCEPTIONS-int(c)
        if l not in (1,2,3):continue
        group=np.flatnonzero(E[:,k]&good).tolist()
        choices.append((comb(len(group)+l-1,l)*2**(l*(l-1)//2),k,l,group))
    if not choices:return None
    _,k,l,g=min(choices,key=lambda a:(a[0],a[1]))
    return {'core':k,'need':l,'group':g}

def small_rank(R):
    """Integer principal-minor PSD test for orders 1--3."""
    R=[[int(x) for x in row] for row in R];n=len(R)
    if any(R[i][i]<0 for i in range(n)):return None
    minors=[R[i][i]*R[j][j]-R[i][j]**2 for i in range(n) for j in range(i)]
    if any(x<0 for x in minors):return None
    if n==3:
        a,b,c=(R[i][i] for i in range(3));x,y,z=R[0][1],R[0][2],R[1][2]
        det=a*b*c+2*x*y*z-a*z*z-b*y*y-c*x*x
        if det<0:return None
        if det>0:return 3
    if any(x>0 for x in minors):return 2
    return int(any(R[i][i] for i in range(n)))

def block_list(K,P,choice):
    g=choice['group'];l=choice['need'];W=P['V'][g];d=P['d'][g];Q=W@P['C']@W.T;D=P['D'];pairs={}
    for i in range(len(g)):
        for j in range(i,len(g)):
            pairs[i,j]=[s for s in (-1,1) if (s*D-int(Q[i,j]))**2<=int(d[i])*int(d[j])]
    ij=list(combinations(range(l),2));out=[]
    for J in combinations_with_replacement(range(len(g)),l):
        for signs in product(*(pairs[J[i],J[j]] for i,j in ij)):
            T=5*np.eye(l,dtype=np.int64);R=np.diag(d[list(J)])
            for (i,j),s in zip(ij,signs):T[i,j]=T[j,i]=s;R[i,j]=R[j,i]=s*D-Q[J[i],J[j]]
            r=small_rank(R)
            if r is None or P['rank']+r>18:continue
            I=[int(g[j]) for j in J];cross=P['H'][I]
            child=np.block([[K,cross.T],[cross,T]])
            out.append({'indices':I,'signs':list(signs),'gram':child,'rank':P['rank']+r})
    return out

def twin_automorphisms(K):
    """Only explicitly checked permutations of equal signed rows; fixes anchor."""
    n=len(K);groups=[]
    for s in (-1,1):
        buckets={}
        for i in range(9,n):
            row=K[i].copy();row[i]=s;buckets.setdefault(tuple(map(int,row)),[]).append(i)
        groups.extend(g for g in buckets.values() if len(g)>1)
    used=[i for g in groups for i in g];require(len(used)==len(set(used)),'overlapping twin groups')
    out=[]
    for choices in product(*(permutations(g) for g in groups)):
        p=list(range(n))
        for g,t in zip(groups,choices):
            for i,j in zip(g,t):p[i]=j
        require(p[:9]==list(range(9)) and np.array_equal(K[np.ix_(p,p)],K),'not a core automorphism')
        out.append(p)
        if len(out)>10000:raise ResourceGuard('automorphism enumeration guard')
    return out

def orbit_representatives(K,blocks):
    autos=twin_automorphisms(K);n=len(K);keys={};reps=[];mapping=[]
    for b in blocks:
        M=b['gram'];l=len(M)-n
        key=min(tuple(map(int,M[np.ix_(p,range(n,n+l))][:,s].flat))+tuple(map(int,M[n:,n:][np.ix_(s,s)].flat))
                for p in autos for s in permutations(range(l)))
        if key not in keys:keys[key]=len(reps);reps.append(b)
        mapping.append(keys[key])
    return reps,mapping,autos
