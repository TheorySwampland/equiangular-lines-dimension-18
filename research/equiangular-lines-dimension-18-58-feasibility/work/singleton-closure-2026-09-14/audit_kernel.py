"""Independent arithmetic and proof-tree checker for conditional core covers.

Does not call geometry.positions, graph_classes, block_list, or search DFS.
Gray signature order + Fraction inverse + direct residual inner products;
integer congruence PSD for small blocks; explicit orbit transport checks;
all forced subcliques are re-enumerated by combinations, not search.cliques.
"""
from __future__ import annotations
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, permutations, product
from math import isqrt,lcm
from pathlib import Path
import gzip,hashlib,json,time
import numpy as np
import sympy as sp


def require(v,msg):
    if not bool(v):raise ValueError(msg)
def digest(x):return hashlib.sha256(json.dumps(x,separators=(',',':'),sort_keys=True).encode()).hexdigest()

def inverse(B):
    n=len(B);A=[[F(int(x)) for x in row]+[F(i==j) for j in range(n)] for i,row in enumerate(B)]
    for j in range(n):
        k=next((i for i in range(j,n) if A[i][j]),None);require(k is not None,'singular independent Gram')
        A[j],A[k]=A[k],A[j];d=A[j][j];A[j]=[x/d for x in A[j]]
        for i in range(n):
            if i!=j:
                q=A[i][j];A[i]=[a-q*b for a,b in zip(A[i],A[j])]
    return [row[n:] for row in A]

def rank_psd(A):
    """Unbounded integer congruence; no determinant formula shared with generator."""
    A=[[int(x) for x in row] for row in A];n=len(A)
    if not n:return 0
    d=A[0][0]
    if d<0:return None
    if d==0:
        if any(A[0][1:]):return None
        return rank_psd([row[1:] for row in A[1:]])
    B=[[d*A[i][j]-A[i][0]*A[0][j] for j in range(1,n)] for i in range(1,n)]
    r=rank_psd(B)
    return None if r is None else r+1

def independent_anchor(n=13):
    C=[[5 if i==j else -1 for j in range(5)] for i in range(5)]
    B=[[5 if i==j else 1 for j in range(n)] for i in range(n)]
    for i in range(5):
        for j in range(5):B[i][j]=C[i][j]
        for j in range(4):B[i][5+j]=B[5+j][i]=1-2*(i==j)
    for j in range(9,n):
        neg={3,4} if j<13 else {2,4}
        for i in range(5):B[i][j]=B[j][i]=1-2*(i in neg)
        for i in range(4):B[5+i][j]=B[j][5+i]=1-2*(i==0)
    s=[1,-1,-1,-1,-1,-1]+[1]*(n-6)
    return np.array([[s[i]*s[j]*B[i][j] for j in range(n)] for i in range(n)],np.int64)

def check_core(K):
    n=len(K);require(np.array_equal(K[:9,:9],independent_anchor(9)),'anchor changed')
    require(np.array_equal(K,K.T),'asymmetric core')
    require(all(K[i,i]==5 and all(abs(int(K[i,j]))==1 for j in range(i)) for i in range(n)),'non-equiangular core')
    require(all(abs(int(K[0,j]-sum(K[i,j] for i in range(1,5))))==1 for j in range(9,n)),'non-main core point')
    piv=list(sp.Matrix(K.tolist()).rref()[1]);B=K[np.ix_(piv,piv)];R=inverse(B)
    # Positive definiteness checked via rational Schur pivots; spanning checked
    # separately by the exact factorization K=K_*B B^-1 K_B*.
    A=[list(row) for row in map(lambda r:[F(int(x)) for x in r],B)]
    for k in range(len(B)):
        d=A[k][k];require(d>0,'independent Gram not positive definite')
        for i in range(k+1,len(B)):
            for j in range(k+1,len(B)):A[i][j]-=A[i][k]*A[k][j]/d
    D=lcm(*(x.denominator for row in R for x in row));C=np.array([[int(x*D) for x in row] for row in R],np.int64)
    require(len(piv)<=18,'rank above18')
    require(len(piv)**2*5*5*max(abs(int(x)) for x in C.flat)<2**60,'factorization overflow')
    require(np.array_equal(K[:,piv]@C@K[piv,:],D*K),'wrong core spanning')
    return piv,C,D

def projections(K):
    basis,C,D=check_core(K);r=len(basis);m=np.arange(1<<(r-1),dtype=np.int64);g=m^(m>>1)
    V=np.column_stack([np.ones(len(g),np.int64)]+[1-2*((g>>(j-1))&1) for j in range(1,r)])
    require(r*r*max(abs(int(x)) for x in C.flat)<2**60,'quadratic overflow')
    Y=V@C;norm=(Y*V).sum(axis=1);d=5*D-norm
    good=(d==0) if r==18 else (d>=0);V=V[good];Y=Y[good];d=d[good];g=g[good]
    require(5*r*r*max(abs(int(x)) for x in C.flat)<2**60,'projection overflow')
    H=Y@K[basis,:]
    good=(abs(H)==D).all(axis=1)&(abs(H[:,0]-H[:,1:5].sum(axis=1))==D)
    V=V[good];d=d[good];H=H[good]//D;g=g[good];order=np.argsort(g)
    return {'rank':r,'V':V[order],'d':d[order],'H':H[order],'C':C,'D':D,'basis':basis,'raw':1<<(r-1)}

def cores(K):
    out=[]
    for I in combinations(range(len(K)),5):
        if all(K[a,b]*K[b,c]*K[c,a]==-1 for a,b,c in combinations(I,3)):
            out.append((I,(1,)+tuple(-int(K[I[0],j]) for j in I[1:])))
    return out

def counts(K,H):
    cs=cores(K);base=[];E=[];good=[True]*len(H)
    for I,s in cs:
        sums=[sum(int(K[k,I[j]])*s[j] for j in range(5)) for k in range(len(K))]
        base.append(sum(abs(v)==3 for v in sums));row=[]
        # Vectorized exact tiny integer sums, independent of generator's Z.
        v=sum(s[j]*H[:,I[j]] for j in range(5))
        E.append(abs(v)==3)
        for i in np.flatnonzero(abs(v)==5):good[int(i)]=False
    return cs,base,np.array(E,bool).T,np.array(good,bool)

def class_of(x):
    if x==0:return 0
    f=sp.factorint(int(x));return int(sp.prod(p for p,e in f.items() if e%2))

def graphs(P):
    V=P['V'];d=P['d'];H=P['H'];sg=np.ones(len(d),np.int64)
    if P['rank']==17:
        ids=np.flatnonzero(d>0);V=np.concatenate([V,V[ids]]);H=np.concatenate([H,H[ids]])
        sg=np.concatenate([sg,-np.ones(len(ids),np.int64)]);d=np.concatenate([d,d[ids]])
    cl=np.array([class_of(x) for x in d],np.int64)
    for c in ([0] if P['rank']==18 else sorted(set(map(int,cl))-{0})):
        I=np.flatnonzero((cl==0)|(cl==c));W=V[I]
        if c:
            a=np.array([int(s)*isqrt(int(x)//c) for x,s in zip(d[I],sg[I])],np.int64)
            require(all(c*int(y)**2==int(x) for x,y in zip(d[I],a)),'bad square-root coordinate')
        else:a=np.zeros(len(I),np.int64)
        norm_bound=18*18*max(abs(int(x)) for x in P['C'].flat)+int(c)*max([int(x)**2 for x in a]+[0])
        require(norm_bound<2**60,'inner-product overflow')
        # Direct common real residual coordinate, NOT squared-difference test.
        Q=W@P['C']@W.T+int(c)*a[:,None]*a[None,:]
        A=abs(Q)==P['D'];np.fill_diagonal(A,False)
        adj=[sum(1<<int(j) for j in np.flatnonzero(row)) for row in A]
        yield {'class':c,'H':H[I],'adj':adj,'A':A}

def verify_coloring(adj,P,values):
    require(isinstance(values,list),'missing color list');seen=0
    for v in values:
        require(type(v) is str and v.isdigit(),'invalid color bit set');x=int(v)
        require(x>0 and x&~P==0 and x&seen==0,'invalid color partition')
        S=x
        while S:
            b=S&-S;i=b.bit_length()-1;S^=b
            require(adj[i]&x==0,'color contains adjacent vertices')
        seen|=x
    require(seen==P,'coloring omits vertices')
    return len(values)
