"""Independent arithmetic reconstruction and separate C++ clique decisions.

NumPy/SymPy are audit-only dependencies. This is implementation independence,
not a second mathematical proof of the same coloring bound or lattice lemma.
"""
from pathlib import Path
from itertools import product,combinations
from fractions import Fraction as F
from math import isqrt
import json,struct,subprocess,tempfile,time
import numpy as np
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form
from replay import run
from model import cores

HERE=Path(__file__).resolve().parent


def shell(G):
    M=sp.Matrix(G);Mi=M.inv()
    bounds=[isqrt(int(sp.floor(6*Mi[i,i])))for i in range(3)]
    vv=[]
    for v in product(*(range(-b,b+1)for b in bounds)):
        if sum(v[i]*G[i][j]*v[j]for i in range(3)for j in range(3))==6:
            vv.append(v)
    assert abs(int(hermite_normal_form(sp.Matrix(vv).T).det()))==1
    return vv


def direct_ordered(H,Q,vertices=None):
    H=np.array(H,dtype=np.int64);Q=np.array(Q,dtype=np.int64)
    if vertices is None:
        n,m=len(H),len(Q)
        A=(np.abs(H[:,None,:,None]+Q[None,:,None,:]).reshape(n*m,n*m)==3)
    else:
        p=np.array([a for a,b in vertices],dtype=np.int64)
        r=np.array([b for a,b in vertices],dtype=np.int64)
        A=(np.abs(H[np.ix_(p,p)]+Q[np.ix_(r,r)])==3)
    np.fill_diagonal(A,False)
    order=np.argsort(-A.sum(axis=1),kind='stable')
    A=A[np.ix_(order,order)]
    return A


def masks(A):
    return [sum(1<<int(j)for j in np.flatnonzero(row))for row in A]


def cpp_decide(A,target,exe,tmp):
    n=len(A)
    data=np.packbits(np.pad(A,((0,0),(0,(-n)%64))),axis=1,bitorder='little')
    file=tmp/'graph.bin';file.write_bytes(struct.pack('<i',n)+data.tobytes())
    p=subprocess.run([str(exe),str(file),'30',str(target)],capture_output=True,text=True,check=True,timeout=35)
    out=json.loads(p.stdout)
    assert out['exhausted'] and not out['found_target']
    return out


def run_audit():
    begin=time.monotonic();captured=[]
    main=run(lambda graph,target,label:captured.append((graph,target,label)))
    cyclic,other=cores();H=np.array(cyclic['scaled_projection_gram'],dtype=np.int64)
    all_signs=0
    for core in (cyclic,other):
        G=sp.Matrix(core['gram']);assert G.rank()==15 and G*G==12*G
        B=core['basis'];inverse=G.extract(B,B).inv()
        denominator=int(sp.ilcm(*[v.q for v in inverse]));C=np.array(inverse*denominator,dtype=np.int64)
        assert int(np.abs(C).sum())<2**63//36
        X=np.ones((1<<14,15),dtype=np.int64)
        X[:,1:]=1-2*((np.arange(1<<14)[:,None]>>np.arange(14))&1)
        GB=np.array(G.extract(B,list(range(36))),dtype=np.int64)
        assert int(np.abs(C).sum())*5 < 2**63
        pairs=X@C@GB
        accept=np.all(np.abs(pairs)==denominator,axis=1)
        WB=np.array([core['W'][i]for i in B],dtype=np.int64)
        Y=X[accept]@C@WB
        assert np.all(Y%denominator==0)
        projected=sorted(map(tuple,(Y//denominator).tolist()))
        assert projected==sorted(core['vectors'])
        all_signs+=len(X)
    # Alternate loop order recovers every possible shortest-basis Gram box.
    raw=[]
    for x,y,z in product(range(-3,4),repeat=3):
        for a,b,c in combinations((2,2,2,4,4,4,6,6,6),3):
            if not(a<=b<=c)or 2*abs(x)>a or 2*abs(y)>a or 2*abs(z)>b:
                continue
            G=((a,x,y),(x,b,z),(y,z,c))
            if G not in raw and sp.Matrix(G).is_positive_definite:
                raw.append(G)
    # The complete representative list is independently positive and generated.
    representatives=main['lattice_catalogue']['gram_representatives']
    shell_cache={}
    for G in representatives:
        G=tuple(map(tuple,G));S=shell(G)
        assert G in raw
        shell_cache[G]=S
        assert all(bil%2==0 for bil in [sum(v[i]*G[i][j]*v[j]for i in range(3)for j in range(3))for v in S])
    # A symmetric matrix on each exact shell is reconstructed directly.
    def Q_of(G):
        G=tuple(map(tuple,G));S=shell_cache[G];R=np.array(S,dtype=np.int64)
        return R@np.array(G,dtype=np.int64)@R.T
    independently_built=[]
    for rec in main['fifty_direct_shell_exclusions']:
        independently_built.append((direct_ordered(H,Q_of(rec['gram'])),22,'full_shell'))
    GD3=next(G for G in representatives if int(sp.Matrix(G).det())==108)
    QD3=Q_of(GD3)
    for rec in main['scaled_D3_cover']['decisions']:
        I=rec['types']
        independently_built.append((direct_ordered(H[np.ix_(I,I)],QD3),8,'scaled_D3_block'))
    GA2=next(G for G in representatives if int(sp.Matrix(G).det())==12)
    S=shell_cache[tuple(map(tuple,GA2))];QA2=Q_of(GA2)
    zero=[i for i in range(84)if np.all(H[i]%3==0)]
    qzero=[i for i,r in enumerate(S)if r[2]==0]
    V=[(p,q)for p in zero for q in qzero]+[(p,q)for p in range(84)if p not in zero for q in range(len(S))if q not in qzero]
    p=np.array([a for a,b in V]);q=np.array([b for a,b in V]);A=(abs(H[np.ix_(p,p)]+QA2[np.ix_(q,q)])==3);np.fill_diagonal(A,False)
    for rec in main['A2_plus_4_cover']['decisions']:
        ids=[V.index(tuple(v))for v in rec['anchor']]
        common=np.flatnonzero(np.all(A[ids],axis=0))
        AA=A[np.ix_(common,common)]
        order=np.argsort(-AA.sum(axis=1),kind='stable');AA=AA[np.ix_(order,order)]
        independently_built.append((AA,12,'A2_plus_4_anchor'))
    assert len(independently_built)==len(captured)==69
    results=[]
    with tempfile.TemporaryDirectory()as td:
        td=Path(td);exe=td/'decide'
        subprocess.run(['g++','-O3','-std=c++17',str(HERE/'decide.cpp'),'-o',str(exe)],check=True,timeout=30)
        for (A,target,label),(expected,t2,l2)in zip(independently_built,captured):
            assert (target,label)==(t2,l2) and masks(A)==expected
            result=cpp_decide(A,target,exe,td)
            results.append({'label':label,'vertices':len(A),**result})
    return {'verified':True,'scope':'Independent signature and graph arithmetic, HNF generation checks and separate C++ implementation of the same complete coloring search. Not general 58 nonexistence.',
            'natural_binary_signatures':all_signs,'projection_pool_sizes':[84,30],
            'positive_shortest_basis_boxes_alternate_order':len(raw),
            'lattice_representatives_checked_by_exact_HNF':len(representatives),
            'complete_graphs_rebuilt':len(results),'cpp_decisions':results,
            'cpp_search_nodes':sum(r['nodes']for r in results),'seconds':time.monotonic()-begin}

if __name__=='__main__':
    result=run_audit();(HERE/'independent-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items()if k!='cpp_decisions'},indent=2))
