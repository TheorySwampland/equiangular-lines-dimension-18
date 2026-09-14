"""Explicit remaining anchored roots, without applying the minimum-four sieve.

The structural cover uses inherited negative-five forcing, five-exception
 descent, and the old 59 theorem for the zero/one-exception existence reduction.
Counts below are complete single-point projection counts, not feasible systems.
"""
from pathlib import Path
from math import lcm
import json
import numpy as np
import sympy as sp
import kernel


def root(labels):
    e=len(labels);n=5+e;K=np.ones((n,n),np.int64);np.fill_diagonal(K,5);K[:5,:5]=6*np.eye(5,dtype=np.int64)-1
    for j,a in enumerate(labels):
        for i in range(5):K[i,5+j]=K[5+j,i]=1-2*(i==a)
    sg=np.r_[1,K[0,1:]];return sg[:,None]*K*sg[None,:]


def probe(K):
    I=kernel.psd_basis(K);assert I is not None
    r=len(I);B=sp.Matrix(K[np.ix_(I,I)].tolist());R=B.inv();D=lcm(*(int(x.q) for x in R));C=np.array((D*R).tolist(),np.int64)
    assert r*r*25*max(abs(int(x)) for x in C.flat)<2**60
    ids=np.arange(1<<(r-1),dtype=np.int64);V=np.column_stack([np.ones(len(ids),np.int64)]+[1-2*((ids>>(j-1))&1) for j in range(1,r)])
    d=5*D-(V@C*V).sum(axis=1);H=V@C@K[I,:];keep=(d>=0)&(abs(H)==D).all(axis=1)&(abs(H[:,0]-H[:,1:5].sum(axis=1))==D)
    return {'points':len(K),'rank':r,'raw_basis_signatures':len(V),'admissible_main_projections':int(keep.sum()),'remaining_lines_required':58-len(K),'state':'OPEN','minimum_four_pruning_applied':False}


def run(out=None):
    rows=[]
    for name,labels in [('2',[0,0]),('1,1',[0,1]),('3',[0,0,0]),('2,1',[0,0,1]),('1,1,1',[0,1,2])]:
        K=root(labels);rows.append({'shape':name,'labels':labels,'gram':K.tolist(),**probe(K)})
    ans={'schema':'post-singleton-cover-frontier-v1','general_58_decided':False,'basic_spectral_generation_open_prefixes':0,'spectral_generation_status':'inherited complete basic domain of 464205; not reexecuted here','remote_sieve_survivors':215590,'prior_attachment_96971_ids_not_merged':True,'global_rank4_basis_prefixes':{'count':8,'state':'OPEN'},'minimum_four_exception_branch':{'state':'CLOSED','dependency':'minimum-(2,1,1) theorem plus the new complete singleton cover'},'negative_six_without_C12':{'state':'OPEN'},'remaining_non_six_roots':rows,'zero_one_exception_reduction':'inherited existence reduction to the negative-six branch using the old 59 theorem','59_optimization':'pending'}
    if out:Path(out).write_text(json.dumps(ans,indent=2)+'\n')
    return ans

if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser();a.add_argument('--out',type=Path,required=True);q=a.parse_args();print(json.dumps(run(q.out),indent=2))
