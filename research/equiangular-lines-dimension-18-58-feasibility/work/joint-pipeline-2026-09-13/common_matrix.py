"""Exact common-matrix completion, adapted from the pinned route-review and
pillar-kernel implementations. No spectral list is assumed complete.
"""
from __future__ import annotations
from pathlib import Path
from collections import Counter
import sys
from math import lcm,isqrt
import numpy as np
import sympy as sp

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'route-review-2026-09-12'))
from exact import psd_rank,submatrix

def cycle_core(n: int=12) -> list[list[int]]:
    """Negative six-system with a balanced pillar whose negative graph is C_n."""
    G=np.zeros((6+n,6+n),dtype=np.int64)
    G[:6,:6]=6*np.eye(6,dtype=np.int64)-1
    s=np.array([1,1,1,-1,-1,-1],dtype=np.int64)
    G[:6,6:]=s[:,None];G[6:,:6]=s[None,:]
    for i in range(n):
        for j in range(n):
            G[6+i,6+j]=4*int(i==j)+1-2*int((i-j)%n in (1,n-1))
    return G.tolist()

def bound_int64(*a: int) -> None:
    p=1
    for x in a:p*=int(x)
    if p>=2**61:raise OverflowError('Exact int64 product bound exceeded; no exclusion certified')

def positions(G: list[list[int]],dimension: int=18, norm: int=5) -> dict:
    """Enumerate every signed column compatible with a fixed core.

    A returned column carries the exact squared residual d/D. Residual
    directions are NOT independently selected until a common Gram is built.
    """
    ok,r=psd_rank(G)
    if not ok or r>dimension:raise ValueError('Core is not PSD of admissible rank')
    n=len(G)
    if r<1 or r>22:raise ValueError('Rank outside the declared enumeration resource guard')
    if any(G[i][i]!=norm for i in range(n)) or any(abs(G[i][j])!=1 for i in range(n) for j in range(i)):
        raise ValueError('Not an equiangular scaled Gram')
    S=sp.Matrix(G);basis=list(S.rref()[1]);assert len(basis)==r
    B=S.extract(basis,basis);R=B.inv();D=lcm(*(int(x.q) for x in R));Cr=D*R
    C=np.array(Cr.tolist(),dtype=np.int64)
    assert B*sp.Matrix(C.tolist())==D*sp.eye(r)
    cb=max(abs(int(x)) for x in C.flat);bound_int64(r,r,cb)
    ids=np.arange(1<<(r-1),dtype=np.uint64)
    V=np.c_[np.ones(len(ids),np.int64),1-2*((ids[:,None]>>np.arange(r-1,dtype=np.uint64))&1).astype(np.int64)]
    Y=V@C;q=np.einsum('ij,ij->i',Y,V)
    keep=(q==norm*D) if r==dimension else (q<=norm*D)
    V=V[keep];q=q[keep];ids=ids[keep]
    K=np.array(S.extract(basis,range(n)).tolist(),np.int64)
    bound_int64(r,cb,norm);CK=C@K
    bound_int64(r,max(abs(int(x)) for x in CK.flat))
    H=V@CK;keep=(abs(H)==D).all(axis=1)
    V=V[keep];q=q[keep];ids=ids[keep];H=H[keep]//D
    assert (H[:,basis]==V).all()
    return dict(basis=basis,rank=r,D=D,C=C,V=V,d=norm*D-q,H=H,ids=ids,total_signs=1<<(r-1),norm=norm,dimension=dimension)

def graph(P: dict) -> dict:
    """Exact graph in residual dimension zero or one, including radical signs.

    In codimension one, two orientations are generated for each positive
    residual. Every clique has a simultaneous vector realization.
    """
    r=P['rank'];codim=P['dimension']-r
    if codim not in (0,1):raise ValueError('More than one residual dimension needs a basis-extension branch')
    V=P['V'];d=P['d'];C=P['C'];D=P['D'];H=P['H'];base=np.arange(len(V));orient=np.ones(len(V),np.int64)
    if codim:
        pos=np.flatnonzero(d>0);V=np.r_[V,V[pos]];H=np.r_[H,H[pos]];base=np.r_[base,base[pos]]
        d=np.r_[d,d[pos]];orient=np.r_[orient,-np.ones(len(pos),np.int64)]
    n=len(V)
    if n>10000:raise MemoryError('Declared graph guard reached; branch remains OPEN')
    if n==0:return dict(adj=np.zeros((0,0),bool),V=V,H=H,d=d,orient=orient,base=base,D=D)
    bound_int64(r,r,max(abs(int(x)) for x in C.flat));Q=V@C@V.T
    if codim==0:adj=abs(Q)==D
    else:
        mx=D+max(abs(int(x)) for x in Q.flat);bound_int64(mx,mx)
        md=max(int(x) for x in d);bound_int64(md,md)
        prod=d[:,None]*d[None,:];sign=orient[:,None]*orient[None,:];adj=np.zeros((n,n),bool)
        for s in (-1,1):
            diff=s*D-Q
            adj|=(diff*diff==prod)&((prod==0)|(np.sign(diff)==sign))
    np.fill_diagonal(adj,False);assert np.array_equal(adj,adj.T)
    return dict(adj=adj,V=V,H=H,d=d,orient=orient,base=base,D=D)

def greedy_coloring(adj: np.ndarray) -> list[int]:
    n=len(adj);colors=[-1]*n;uncolored=set(range(n));seen=[set() for _ in range(n)]
    neighbors=[np.flatnonzero(row).tolist() for row in adj]
    while uncolored:
        v=max(uncolored,key=lambda i:(len(seen[i]),len(neighbors[i]),-i))
        colors[v]=next(c for c in range(n) if c not in seen[v]);uncolored.remove(v)
        for j in neighbors[v]:
            if j in uncolored:seen[j].add(colors[v])
    assert all(colors[i]!=colors[j] for i in range(n) for j in neighbors[i])
    return colors

def extend(G: list[list[int]],h: list[int],norm:int=5) -> list[list[int]]:
    return [list(row)+[int(x)] for row,x in zip(G,h)]+[[int(x) for x in h]+[norm]]

def witness(K,P,Q,clique):
    """Materialize a real common Gram and independently audit signs, PSD, rank."""
    ids=list(map(int,clique))
    if len(ids)!=len(set(ids)) or any(not Q['adj'][i,j] for i in ids for j in ids if i!=j):
        raise ValueError('Not a clique')
    G=[list(row)+[int(Q['H'][i,k]) for i in ids] for k,row in enumerate(K)]
    for i in ids:
        row=Q['H'][i].tolist()
        for j in ids:
            q=int(Q['V'][i]@P['C']@Q['V'][j]);d=int(Q['d'][i])*int(Q['d'][j]);a=isqrt(d)
            assert a*a==d
            num=q+int(Q['orient'][i])*int(Q['orient'][j])*a
            assert num%P['D']==0
            row.append(num//P['D'])
        G.append(row)
    assert all(G[i][i]==5 for i in range(len(G)))
    assert all(abs(G[i][j])==1 for i in range(len(G)) for j in range(i))
    ok,r=psd_rank(G);assert ok and r<=P['dimension']
    return G

def basis_frontier(rank_cap: int=4,dimension:int=18) -> list[list[list[int]]]:
    """Complete independent-basis cover up to a declared rank, not a feasible
    global enumeration cost claim. Dependent lines are postponed, never lost:
    every rank-dimension configuration admits a basis extension to full rank.
    """
    if not 1<=rank_cap<=dimension:raise ValueError('Invalid basis rank cap')
    frontier=[[[5]]]
    for r in range(1,rank_cap):
        nxt=[]
        for B in frontier:
            P=positions(B,dimension=dimension)
            nxt.extend(extend(B,h) for h,d in zip(P['H'],P['d']) if d>0)
        frontier=nxt
    return frontier

if __name__=='__main__':
    import time,json
    t=time.monotonic();G=cycle_core();P=positions(G)
    print(json.dumps({'core_size':len(G),'rank':P['rank'],'D':P['D'],'signs':P['total_signs'],'positions':len(P['V']),'residuals':dict(Counter(map(int,P['d']))),'seconds':time.monotonic()-t}),flush=True)
    if len(P['V']):
        i=next(i for i,d in enumerate(P['d']) if d>0);G1=extend(G,P['H'][i]);P1=positions(G1);Q=graph(P1);col=greedy_coloring(Q['adj'])
        print(json.dumps({'anchor':i,'rank':P1['rank'],'vertices':len(col),'edges':int(Q['adj'].sum())//2,'colors':max(col,default=-1)+1,'seconds':time.monotonic()-t}),flush=True)
