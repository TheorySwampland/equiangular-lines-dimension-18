"""Finite controls; never applies a 58-point minimum-four axiom to a 57 seed."""
from pathlib import Path
from itertools import combinations,product,permutations
from fractions import Fraction as F
from collections import Counter
import copy,gzip,json,random,sys,time
import numpy as np
import sympy as sp
import kernel,clique,producer,verify,audit_kernel as ar
HERE=Path(__file__).resolve().parent


def generic_check(adj,P,marks,target,c,S=()):
    tag=c['kind']
    if tag=='color':
        assert len(S)+ar.verify_coloring(adj,P,c['classes'])<target;return
    if tag in ('force','marked_color'):
        M,need,k=next(x for x in marks if x[2]==c['core']);need-=sum(bool(M>>v&1) for v in S);assert need>0;R=P&M
        if tag=='marked_color':assert ar.verify_coloring(adj,R,c['classes'])<need;return
        I=[v for v in range(len(adj)) if R>>v&1];ts=[T for T in combinations(I,need) if all(adj[a]>>b&1 for a,b in combinations(T,2))]
        assert ts==[tuple(t['vertices']) for t in c['children']]
        for T,x in zip(ts,c['children']):
            R=P
            for v in T:R&=adj[v]
            generic_check(adj,R,marks,target,x['proof'],S+T)
        return
    if tag=='branch':
        v=c['vertex'];assert P>>v&1
        generic_check(adj,P&adj[v],marks,target,c['include'],S+(v,));generic_check(adj,P&~(1<<v),marks,target,c['exclude'],S);return
    raise ValueError('not a closed generic proof')


def graphs():
    rng=random.Random(914584);positive=0;tested=0;packing=0
    for n in range(1,11):
        for _ in range(12):
            A=np.zeros((n,n),bool)
            for i,j in combinations(range(n),2):A[i,j]=A[j,i]=rng.random()<.65
            adj=[sum(1<<j for j in np.flatnonzero(row).tolist()) for row in A]
            marks=[(rng.randrange(1<<n),rng.randrange(4),k) for k in range(3)];target=rng.randrange(1,n+1)
            valid=[]
            for mask in range(1<<n):
                I=[i for i in range(n) if mask>>i&1]
                if len(I)>=target and all(A[i,j] for i,j in combinations(I,2)) and all((mask&M).bit_count()>=need for M,need,k in marks):valid.append(mask)
            proof,stats=clique.graph_certificate(adj,(1<<n)-1,marks,target,100000)
            if valid:
                assert proof['kind']=='witness';S=proof['vertices'];assert len(set(S))==len(S);assert sum(1<<i for i in S) in valid;positive+=1
            else:generic_check(adj,(1<<n)-1,marks,target,proof)
            tested+=1
            # Independent set-packing check of occupied-cell and edge deletion.
            lab=np.array([[rng.randrange(-1,5) for k in range(3)] for i in range(n)])
            fixed=[{rng.randrange(5)} for k in range(3)]
            good=[all(lab[i,k] not in fixed[k] for k in range(3)) for i in range(n)]
            B=A.copy()
            for i,j in combinations(range(n),2):
                if any(lab[i,k]>=0 and lab[i,k]==lab[j,k] for k in range(3)):B[i,j]=B[j,i]=False
            for mask in range(1<<n):
                I=[i for i in range(n) if mask>>i&1]
                truth=all(A[i,j] for i,j in combinations(I,2)) and all(good[i] for i in I) and all(len([lab[i,k] for i in I if lab[i,k]>=0])==len({lab[i,k] for i in I if lab[i,k]>=0}) for k in range(3))
                answer=all(good[i] for i in I) and all(B[i,j] for i,j in combinations(I,2));assert truth==answer;packing+=1
    c,_=clique.graph_certificate([0],1,[],1,0);assert c['kind']=='OPEN'
    return {'graphs':tested,'positive':positive,'negative':tested-positive,'set_packing_subsets':packing,'node_budget_zero_retained_open':True}


def algebra():
    rng=random.Random(5804)
    for _ in range(600):
        n=rng.randrange(1,4);A=np.zeros((n,n),np.int64)
        for i in range(n):
            for j in range(i+1):A[i,j]=A[j,i]=rng.randrange(-4,8)
        M=sp.Matrix(A.tolist());ok=all(M.extract(I,I).det()>=0 for k in range(1,n+1) for I in combinations(range(n),k));rank=int(M.rank()) if ok else None
        assert kernel.small_rank(A)==ar.rank_psd(A)==rank
    # Exact exception-shape bound, including the boundary (2,2) unit witness.
    shapes=[]
    for v in product(range(4),repeat=5):
        if sum(v) not in (4,5):continue
        if sum(F(k,6-k) for k in v)<=1:shapes.append(tuple(sorted((k for k in v if k),reverse=True)))
    assert set(shapes)=={(2,2),(2,1,1),(1,1,1,1),(1,1,1,1,1)}
    K=np.ones((9,9),np.int64);np.fill_diagonal(K,5);K[:5,:5]=6*np.eye(5,dtype=np.int64)-1
    for i in range(5):
        for j,a in enumerate([0,0,1,1]):K[i,5+j]=K[5+j,i]=1-2*(i==a)
    u=np.array([2,2,3,3,3,-1,-1,-1,-1]);assert int(u@K@u)==1 and int(sum(u))==9
    assert 2*58>3*17
    K=kernel.root_gram(9);assert sp.Matrix(K.tolist()).det()==32000
    a=kernel.positions(K);b=ar.projections(K)
    assert len(a['H'])==104 and np.array_equal(a['H'],b['H'])
    return {'integer_psd_cases':600,'exception_shapes':list(map(list,sorted(set(shapes)))),'odd_unit_norm':1,'nine_anchor_signatures':256,'nine_anchor_positions':104}


def negative_inputs(path):
    c=json.loads(gzip.decompress(Path(path).read_bytes()));cases=[]
    def add(label,modify):
        z=copy.deepcopy(c);modify(z);cases.append((label,z))
    add('minimum changed',lambda z:z.update(minimum_exceptions=3))
    add('dependency removed',lambda z:z.update(requires_minimum_211_exclusion=False))
    add('dimension changed',lambda z:z.update(dimension=19))
    add('root changed',lambda z:z['root'][0].__setitem__(1,-1))
    add('lost signature',lambda z:z['proof']['choice']['group'].pop())
    add('quota reduced',lambda z:z['proof']['choice'].__setitem__('need',2))
    add('lost completion',lambda z:z['proof']['mapping'].pop())
    add('bad orbit',lambda z:z['proof']['mapping'].__setitem__(0,999))
    add('incomplete child list',lambda z:z['proof']['children'].pop())
    add('forged completion total',lambda z:z['proof'].__setitem__('raw_count',18))
    add('unknown OPEN label',lambda z:z['proof'].update(kind='OPEN'))
    tmp=HERE/'_test-invalid.json.gz';rejected=[]
    try:
        for label,z in cases:
            tmp.write_bytes(gzip.compress(clique.compact(z),mtime=0))
            try:verify.run(tmp)
            except (ValueError,KeyError,IndexError,AssertionError):rejected.append(label)
            else:raise AssertionError('corrupt proof accepted: '+label)
    finally:tmp.unlink(missing_ok=True)
    assert len(rejected)==len(cases)
    for colors in [['3'],['1'],['1','1'],['0','1','2']]:
        try:ar.verify_coloring([2,1],3,colors)
        except ValueError:pass
        else:raise AssertionError('bad coloring accepted')
    return {'rejected':rejected,'bad_colorings_rejected':4}


def real_control():
    folder=HERE.parent/'route-review-2026-09-12';sys.path.insert(0,str(folder))
    import construction,completion,exact
    W,G=construction.build();V,C,D,adj=completion.sphere(exact.submatrix(G,construction.BASIS));lookup={tuple(v):i for i,v in enumerate(V)}
    ids={}
    for j in range(57):
        if j in construction.BASIS:continue
        v=[G[i][j] for i in construction.BASIS];ids[j]=lookup[tuple(x*v[0] for x in v)]
    P=(1<<len(V))-1
    for j in construction.EXTRA_CORE:P&=adj[ids[j]]
    rows,order=completion.reorder(adj,[i for i in range(len(V)) if P>>i&1]);seed=[order.index(v) for j,v in ids.items() if j not in construction.EXTRA_CORE]
    best,nodes=completion.maximum_clique(rows,seed);assert len(V)==548 and len(rows)==99 and len(best)==33
    return {'real_lines':57,'rank':18,'basis_positions':548,'fixed_core':24,'extension':33,'nodes':nodes,'minimum_four_not_assumed_for_control':True}


def run(out=None,certificate=None):
    start=time.monotonic();ans={'algebra':algebra(),'graph':graphs(),'negative':negative_inputs(certificate or HERE/'evidence/certificate.json.gz'),'known':real_control()};ans['seconds']=time.monotonic()-start
    if out:Path(out).write_text(json.dumps(ans,indent=2)+'\n')
    print('CONTROLS',json.dumps(ans),flush=True);return ans
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser();a.add_argument('--out');a.add_argument('--certificate',required=True);q=a.parse_args();run(q.out,q.certificate)
