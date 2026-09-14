"""Verified signed anchor symmetries and the repeated-exception witness."""
import itertools
import numpy as np
import kernel as g

def double_exception(K):
    K=np.asarray(K,dtype=np.int64)
    for I,s in g.negative_cores(K):
        h=K[list(I),:]*np.array(s)[:,None]; sm=h.sum(axis=0); labs={}
        for k in np.flatnonzero(abs(sm)==3):
            lab=int(np.flatnonzero(h[:,k]*sm[k]<0)[0])
            if lab in labs:return {'core':list(I),'signs':list(s),'vertices':[labs[lab],int(k)],'label':lab}
            labs[lab]=int(k)
    return None

def signed_autos(K):
    K=np.asarray(K,dtype=np.int64);n=len(K);out=[]
    for perm in itertools.permutations(range(4)):
        a=list(perm)+[4]+[5+i for i in perm]
        s0=np.array([1]+[int(K[a[0],j]) for j in a[1:]],np.int64)
        assert np.array_equal(s0[:,None]*K[np.ix_(a,a)]*s0[None,:],K[:9,:9])
        choices=[]
        for i in range(9,n):
            choices.append([j for j in range(9,n) if np.array_equal(s0*K[a,j]*K[a[0],j],K[:9,i])])
        if any(not c for c in choices):continue
        def dfs(p,sg):
            i=len(p)
            if i==n:
                out.append((p[:],sg[:]));return
            for j in choices[i-9]:
                if j in p:continue
                t=int(K[p[0],j])
                if all(K[i,k]==t*sg[k]*K[j,p[k]] for k in range(i)):
                    dfs(p+[j],sg+[t])
        dfs(a,s0.tolist())
    for p,s in out:
        assert np.array_equal(np.array(s)[:,None]*K[np.ix_(p,p)]*np.array(s)[None,:],K)
    return out

def canon_block(K,M,autos):
    n=len(K);l=len(M)-n;ans=None;best=None
    for p,s in autos:
        # Sign of each new vector must restore its first-pairing positive.
        newsg=np.array([int(M[p[0],n+j]) for j in range(l)],np.int64)
        cross=np.array(s)[:,None]*M[np.ix_(p,range(n,n+l))]*newsg[None,:]
        inner=newsg[:,None]*M[n:,n:]*newsg[None,:]
        for q in itertools.permutations(range(l)):
            key=tuple(map(int,cross[:,q].flat))+tuple(map(int,inner[np.ix_(q,q)].flat))
            if ans is None or key<ans:ans=key;best=(p,s,list(q),newsg.tolist())
    return ans,best
