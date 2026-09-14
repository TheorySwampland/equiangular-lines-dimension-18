"""Exact common-matrix leaves forced by the unit-cofactor a=1,m=3 case.

A putative 58-system with this profile has three orthogonal unit projection
axes, each carrying 18 lines, and four zero projections. One group has a
2-regular negative graph: kernel equations make every component even.
Residual rank <=15 leaves exactly four cycle partitions of 18.
"""
from pathlib import Path
from itertools import product
from math import lcm
import sys,json,time
import numpy as np
import sympy as sp
HERE=Path(__file__).resolve().parent
PARTITIONS=[(4,4,10),(4,6,8),(6,6,6),(4,4,4,6)]

def core(parts):
    n=sum(parts);G=4*np.eye(n,dtype=np.int64)+1;start=0
    for l in parts:
        for i in range(l):
            j=(i+1)%l
            G[start+i,start+j]-=2;G[start+j,start+i]-=2
        start+=l
    return G

def positions(parts,make_graph=False):
    K=core(parts);M=sp.Matrix(K);basis=list(M.rref()[1]);r=len(basis)
    R=M.extract(basis,basis).inv();D=lcm(*(int(x.q) for x in R));C=np.array((D*R).tolist(),np.int64)
    assert max(abs(int(x)) for x in C.flat)*r*r<2**50
    # Independent basis signatures: both signs for positive unit-axis types.
    mask=np.arange(1<<r,dtype=np.uint64)
    V=1-2*((mask[:,None]>>np.arange(r,dtype=np.uint64))&1).astype(np.int64)
    CK=C@K[basis,:];H=V@CK;keep=(abs(H)==D).all(axis=1)&(H.sum(axis=1)==0)
    V=V[keep];H=H[keep]//D;val=np.einsum('ij,ij->i',V@C,V)
    # The complete core span contains the first axis plus all cycle residuals.
    assert r in (15,16);codim=16-r
    allV=[];allH=[];delta=[];axis=[];orientation=[]
    for a,norm in [(1,4),(2,4),(0,5)]:
        valid=(val==norm*D) if codim==0 else (val<=norm*D)
        if a==0:valid &= (V[:,0]>0)
        for v,h,q in zip(V[valid],H[valid],val[valid]):
            d=norm*D-int(q)
            for e in ((1,) if d==0 else (1,-1)):
                allV.append(v);allH.append(h);delta.append(d);axis.append(a);orientation.append(e)
    V=np.array(allV,np.int64).reshape(-1,r);H=np.array(allH,np.int64).reshape(-1,len(K))
    ds=np.array(delta,np.int64);ax=np.array(axis,np.int64);ori=np.array(orientation,np.int64)
    if len(V)>20000:raise MemoryError('Graph resource guard; not an exclusion')
    data={'core':K,'basis':basis,'C':C,'D':D,'V':V,'H':H,'delta':ds,'axis':ax,'orientation':ori,'signature_count':1<<r}
    if make_graph:data['adj']=make_adjacency(data)
    return data

def make_adjacency(data,ids=None):
    if ids is None:ids=np.arange(len(data['V']))
    V=data['V'][ids];ax=data['axis'][ids];ds=data['delta'][ids];ori=data['orientation'][ids];C=data['C'];D=data['D'];n=len(V)
    A=np.zeros((n,n),bool)
    for start in range(0,n,128):
        stop=min(n,start+128);Q=V[start:stop]@C@V.T
        assert (2*D+max((abs(int(x)) for x in Q.flat),default=0))**2<2**61
        assert max((int(x) for x in ds),default=0)**2<2**61
        proj=(ax[start:stop,None]==ax[None,:])&(ax[start:stop,None]!=0)
        prod=ds[start:stop,None]*ds[None,:];orient=ori[start:stop,None]*ori[None,:]
        for s in (-1,1):
            z=(s-proj.astype(np.int64))*D-Q
            A[start:stop]|=(z*z==prod)&((prod==0)|(np.sign(z)==orient))
    np.fill_diagonal(A,False);assert np.array_equal(A,A.T)
    return A
