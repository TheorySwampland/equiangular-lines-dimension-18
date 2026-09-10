"""Joint rank-two harmonic tensors over subsets of at most three lines.

The tensors are globally summed before the Gram matrix is taken. Thus these
constraints include disjoint-anchor correlations, unlike rooted k-point cones.
"""
from math import comb
from fractions import Fraction as F
import json
from pathlib import Path
import numpy as np
from local_moment_probe import classes,edges,matrix

FEATURES=[(1,0,'D'),(2,0,'D'),(2,0,'E'),(3,1,'D'),(3,1,'E'),(3,-1,'D'),(3,-1,'E')]

def tensor(S,inds,sigma,kind):
    m=len(S); C=np.zeros((m,m),dtype=np.int64)
    if sigma:
        a,b,c=inds
        if S[a,b]*S[b,c]*S[c,a]!=sigma:return C
    if kind=='D':
        for i in inds:C[i,i]=2
    else:
        for i in inds:
            for j in inds:
                if i!=j:C[i,j]=S[i,j]
    return C

def events(N,dim,cs):
    out=[]
    for i,(a,siga,ka) in enumerate(FEATURES):
        for j,(b,sigb,kb) in enumerate(FEATURES[i:],i):
            for r in range(min(a,b)+1):
                m=a+b-r;A=tuple(range(a));B=tuple(range(r))+tuple(range(a,m))
                hist=[0]*len(cs[m]['reps'])
                for mask in range(1<<len(edges(m))):
                    S=matrix(m,mask);H=S+5*np.eye(m,dtype=np.int64)
                    C=tensor(S,A,siga,ka);D=tensor(S,B,sigb,kb)
                    num=dim*int(np.trace(C@H@D@H))-int(np.trace(C@H))*int(np.trace(D@H))
                    hist[int(cs[m]['ids'][mask])]+=num
                w=F(comb(a,r)*comb(N-a,b-r),comb(N,b)*(1<<len(edges(m)))*100*dim)
                out.append((i,j,m,w,hist))
    return out

def coefficient_block(N,dim,cs,offsets,nv):
    B=np.zeros((nv,len(FEATURES),len(FEATURES)))
    for i,j,m,w,hist in events(N,dim,cs):
        for h,v in enumerate(hist):
            B[offsets[m]+h,i,j]+=float(w*v)
    for i in range(len(FEATURES)):
        for j in range(i+1,len(FEATURES)):B[:,j,i]=B[:,i,j]
    return B

def exact_check(path):
    from verify_local_moment_witness import psd_ldl
    js=json.loads(Path(path).read_text());N=js['N'];dim=js['dimension']
    vals={int(m):list(map(F,v)) for m,v in js['relative_densities'].items()};cs={m:classes(m) for m in range(1,7)}
    B=[[F(0)]*len(FEATURES) for _ in FEATURES]
    for i,j,m,w,hist in events(N,dim,cs):B[i][j]+=w*sum(v*x for v,x in zip(hist,vals[m]))
    for i in range(len(B)):
        for j in range(i+1,len(B)):B[j][i]=B[i][j]
    ok,detail=psd_ldl(B)
    return {'passes':ok,'detail':detail,'min_float_eigenvalue':float(np.linalg.eigvalsh(np.array(B,dtype=float))[0]),'matrix':[list(map(str,row)) for row in B],'features':FEATURES}

if __name__=='__main__':
    result=exact_check('local_moment_witness_exact.json');Path('global_tensor_probe.json').write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k!='matrix'})
