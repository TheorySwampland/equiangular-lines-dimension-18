"""Independent combinatorial, tensor, and actual-configuration controls."""
from itertools import combinations, permutations
from fractions import Fraction as F
from math import comb, factorial
from pathlib import Path
import json, tempfile, time
import numpy as np
from local_moment_probe import classes,matrix,encode,edges,harmonic
from verify_local_moment_witness import verify,psd_ldl
from global_triangle_probe import check as triangles
from global_tensor_probe import exact_check as tensor2
from global_harmonic4_probe import kernel_numerators,exact_check as tensor4

def fourth_tensor(vectors, indices, dim):
    # Independent ambient-tensor realization; does not use kernel pairings.
    T=np.zeros((dim,)*4,dtype=np.int64)
    for p in permutations(indices):
        a,b,c,d=[vectors[i] for i in p]
        T+=np.einsum('i,j,k,l->ijkl',a,b,c,d)
    U=np.einsum('iikl->kl',T);tr=int(np.trace(U));I=np.eye(dim,dtype=np.int64)
    trace_insert=(np.einsum('ij,kl->ijkl',I,U)+np.einsum('ik,jl->ijkl',I,U)+np.einsum('il,jk->ijkl',I,U)
        +np.einsum('jk,il->ijkl',I,U)+np.einsum('jl,ik->ijkl',I,U)+np.einsum('kl,ij->ijkl',I,U))
    two_insert=np.einsum('ij,kl->ijkl',I,I)+np.einsum('ik,jl->ijkl',I,I)+np.einsum('il,jk->ijkl',I,I)
    out=(dim+4)*(dim+2)*T-(dim+2)*trace_insert+tr*two_insert
    assert not np.any(np.einsum('iikl->kl',out))
    return out

def run():
    started=time.monotonic();cs={m:classes(m) for m in range(1,8)};canonical_checks=0
    for m in range(1,6):
        canonical={}
        for mask in range(1<<len(edges(m))):
            S=matrix(m,mask);rep=min(encode(S[np.ix_(p,p)]) for p in permutations(range(m)))
            key=int(cs[m]['ids'][mask]);canonical.setdefault(key,rep);assert canonical[key]==rep;canonical_checks+=1
        assert len(set(canonical.values()))==len(cs[m]['reps'])
    tensor_checks=0
    for d in (3,4,18):
        V=np.zeros((3,d),dtype=np.int64);V[0,:3]=[1,0,1];V[1,:3]=[0,1,1];V[2,:3]=[1,-1,0]
        H=(5*(V@V.T))[None,:,:]
        ats=np.array([(0,0,0,0),(0,0,0,1),(0,0,1,1),(0,0,1,2),(0,1,1,2)])
        K=kernel_numerators(H,ats,ats,d)[0]
        tensors=[fourth_tensor(V,A,d) for A in ats]
        for i,A in enumerate(tensors):
            for j,B in enumerate(tensors):
                bound=int(np.max(np.abs(A)))*int(np.max(np.abs(B)))*A.size
                assert bound<2**63
                independent=F(int(np.sum(A*B)),(24*(d+4)*(d+2))**2)
                evaluated=F(int(K[i,j]),24*625*(d+4)*(d+2))
                assert independent==evaluated;tensor_checks+=1
    controls=[]
    for mask in (0,1):
        S=matrix(7,mask);G=[[F(int(S[i,j]),5)+int(i==j) for j in range(7)] for i in range(7)]
        assert psd_ldl(G)[0]
        vals={}
        for m,cl in cs.items():
            counts=[0]*len(cl['reps'])
            for inds in combinations(range(7),m):counts[int(cl['ids'][encode(S[np.ix_(inds,inds)])])]+=1
            vals[m]=[F(n*(1<<len(edges(m))),comb(7,m)*size) for n,size in zip(counts,cl['sizes'])]
        v=verify(cs,vals,7,18,8)
        data={'N':7,'dimension':18,'relative_densities':{m:list(map(str,x)) for m,x in vals.items()}}
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'control.json';path.write_text(json.dumps(data))
            a,b,c=triangles(path),tensor2(path),tensor4(path)
        assert a['passes_global_triangle_variance'] and b['passes'] and c['passes']
        assert F(a['variance'])==0
        controls.append({'seven_point_mask':mask,'local_psd':v['psd_blocks'],'integer_checks':v['integer_inequalities_checked'],'triangle_variance':a['variance'],'tensor2':b['detail'],'tensor4':c['detail']})
    for D in range(13,19):
        for k in range(9):
            for a in (F(1),F(2,3)):assert harmonic(D,k,a,a,a)==a**k
    return {'passed':True,'canonical_masks_checked_all_permutations':canonical_checks,'fourth_tensor_inner_products_checked':tensor_checks,'class_counts':{m:len(c['reps']) for m,c in cs.items()},'actual_configuration_controls':controls,'seconds':time.monotonic()-started}

if __name__=='__main__':
    r=run();Path('independent_control.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
