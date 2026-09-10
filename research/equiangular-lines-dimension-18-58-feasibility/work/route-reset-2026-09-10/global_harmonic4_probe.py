"""Joint degree-four traceless symmetric tensors on subsets of <=3 lines.

All coefficient numerators are enumerated in int64; final weights are rational.
This is a single symmetric-tensor sector, not the full Lasserre hierarchy.
"""
from itertools import combinations, permutations
from math import comb
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import json
import numpy as np
from local_moment_probe import matrix, edges, classes

FEATURES=[(1,0,'4'),(2,0,'4'),(2,0,'31'),(2,0,'22')]+[(3,s,k) for s in (1,-1) for k in ('4','31','22','211')]
PERMS=list(permutations(range(4)))
PAIRS=[(p,tuple(i for i in range(4) if i not in p)) for p in combinations(range(4),2)]
MATCHINGS=[((0,1),(2,3)),((0,2),(1,3)),((0,3),(1,2))]

def terms(S, inds, sigma, kind):
    # S has a batch dimension. Return tensor monomials and their integer weights.
    n=len(S);atoms=[];weights=[]
    event=np.ones(n,dtype=np.int64)
    if sigma:
        i,j,k=inds;event=(S[:,i,j]*S[:,j,k]*S[:,k,i]==sigma).astype(np.int64)
    if kind=='4':
        for i in inds:atoms.append((i,)*4);weights.append(event)
    elif kind=='31':
        for i in inds:
            for j in inds:
                if i!=j:atoms.append((i,i,i,j));weights.append(event*S[:,i,j])
    elif kind=='22':
        for i,j in combinations(inds,2):atoms.append((i,i,j,j));weights.append(event)
    else:
        assert kind=='211'
        for i in inds:
            j,k=[z for z in inds if z!=i];atoms.append((i,i,j,k));weights.append(event*S[:,j,k])
    return np.array(atoms,dtype=int),np.array(weights,dtype=np.int64).T

def kernel_numerators(H,A,B,dim):
    # <Harm_4(sym v_A),Harm_4(sym v_B)> times 24*5^4*(d+4)*(d+2).
    nb=len(H);na=len(A);nc=len(B)
    K=np.zeros((nb,na,nc),dtype=np.int64)
    def cross(i,j):return H[:,A[:,i,None],B[None,:,j]]
    for p in PERMS:
        z=np.ones_like(K)
        for i in range(4):z*=cross(i,p[i])
        K+=(dim+4)*(dim+2)*z
    for (ai,aj),ar in PAIRS:
        aa=H[:,A[:,ai],A[:,aj]][:,:,None]
        for (bi,bj),br in PAIRS:
            bb=H[:,B[:,bi],B[:,bj]][:,None,:]
            z=cross(ar[0],br[0])*cross(ar[1],br[1])+cross(ar[0],br[1])*cross(ar[1],br[0])
            K-=2*(dim+2)*aa*bb*z
    wa=np.zeros((nb,na),dtype=np.int64);wb=np.zeros((nb,nc),dtype=np.int64)
    for (i,j),(k,l) in MATCHINGS:
        wa+=H[:,A[:,i],A[:,j]]*H[:,A[:,k],A[:,l]]
        wb+=H[:,B[:,i],B[:,j]]*H[:,B[:,k],B[:,l]]
    K+=8*wa[:,:,None]*wb[:,None,:]
    return K

@lru_cache(None)
def histograms(dim=18):
    ans=[];cs={m:classes(m) for m in range(1,7)}
    cache={}
    for i,(a,sa,ka) in enumerate(FEATURES):
        for j,(b,sb,kb) in enumerate(FEATURES[i:],i):
            for r in range(min(a,b)+1):
                m=a+b-r;A=tuple(range(a));B=tuple(range(r))+tuple(range(a,m))
                if m not in cache:
                    S=np.stack([matrix(m,mask) for mask in range(1<<len(edges(m)))]);cache[m]=(S,S+5*np.eye(m,dtype=np.int64))
                S,H=cache[m]
                ats,aw=terms(S,A,sa,ka);bts,bw=terms(S,B,sb,kb)
                K=kernel_numerators(H,ats,bts,dim)
                num=np.einsum('na,nab,nb->n',aw,K,bw,optimize=True)
                hist=np.zeros(len(cs[m]['reps']),dtype=np.int64);np.add.at(hist,cs[m]['ids'],num)
                ans.append((i,j,a,b,r,m,hist.tolist()))
    return ans

def events(N,dim):
    den=24*625*(dim+4)*(dim+2)
    for i,j,a,b,r,m,h in histograms(dim):
        w=F(comb(a,r)*comb(N-a,b-r),comb(N,b)*(1<<len(edges(m)))*den)
        yield i,j,m,w,h

def coefficient_block(N,dim,cs,offsets,nv):
    B=np.zeros((nv,len(FEATURES),len(FEATURES)))
    for i,j,m,w,h in events(N,dim):
        for c,v in enumerate(h):B[offsets[m]+c,i,j]+=float(w*v)
    for i in range(len(FEATURES)):
        for j in range(i+1,len(FEATURES)):B[:,j,i]=B[:,i,j]
    return B

def exact_check(path):
    from verify_local_moment_witness import psd_ldl
    js=json.loads(Path(path).read_text());N=js['N'];dim=js['dimension']
    vals={int(m):list(map(F,v)) for m,v in js['relative_densities'].items()}
    B=[[F(0)]*len(FEATURES) for _ in FEATURES]
    for i,j,m,w,h in events(N,dim):B[i][j]+=w*sum(v*x for v,x in zip(h,vals[m]))
    for i in range(len(B)):
        for j in range(i+1,len(B)):B[j][i]=B[i][j]
    ok,detail=psd_ldl(B)
    return {'passes':ok,'detail':detail,'min_float_eigenvalue':float(np.linalg.eigvalsh(np.array(B,dtype=float))[0]),'matrix':[list(map(str,row)) for row in B],'features':FEATURES}

if __name__=='__main__':
    import argparse,time
    ap=argparse.ArgumentParser();ap.add_argument('witness');ap.add_argument('--out',default='harmonic4_check.json');a=ap.parse_args();t=time.monotonic()
    result=exact_check(a.witness);result['seconds']=time.monotonic()-t
    Path(a.out).write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k not in ('matrix','features')})
