"""Exact counting-function interlacing on a COMPLETE basic spectral catalog.

Descartes sign variation after rational translation is exact for an all-real
polynomial, with multiplicities. The table's reality and completeness must be
established by the separate replay, not inferred from its checksum alone.
"""
from pathlib import Path
from math import comb
import gzip,hashlib,json,time,sys,itertools
import numpy as np
import sympy as sp
X=sp.Symbol('x')
CATALOG_SHA='d4d6ff3565f300616834bf1cb5ad5b61721d9309141e4abef80040923dda5fa7'


def variations(a):
    last=0;v=0
    for c in a:
        s=(1 if c>0 else 0)-(1 if c<0 else 0)
        if s:
            v+=int(last!=0 and last!=s);last=s
    return v


def root_above(poly,threshold):
    p=sp.Poly.from_list(list(poly),X)
    return variations(sp.Poly(p.as_expr().subs(X,X+threshold),X).all_coeffs())


def sturm_above(poly,threshold):
    p=sp.Poly.from_list(list(poly),X);ans=0
    for q,m in p.sqf_list()[1]:
        ans+=m*(q.count_roots(threshold,sp.oo)-int(q.eval(threshold)==0))
    return int(ans)


def batch_above(A,t):
    n=A.shape[1]-1
    shift=[[comb(n-i,n-j)*t**(j-i) if j>=i else 0 for j in range(n+1)] for i in range(n+1)]
    # Every product and any partial sum are bounded before int64 arithmetic.
    mx=[int(x) for x in np.max(np.abs(A),axis=0)]
    if any(sum(mx[i]*abs(shift[i][j]) for i in range(n+1))>=2**62 for j in range(n+1)):
        raise OverflowError('Use unbounded arithmetic for this query')
    B=A@np.array(shift,dtype=np.int64);last=np.zeros(len(A),np.int8);v=np.zeros(len(A),np.int16)
    for j in range(n+1):
        s=np.sign(B[:,j]);v+=((s!=0)&(last!=0)&(s!=last));last=np.where(s!=0,s,last)
    return v


def query(profiles,thresholds,K,N=58,shift=8):
    M=sp.Matrix(K)
    if not M.is_symmetric():raise ValueError('Gram not symmetric')
    p=list(map(int,M.charpoly(X).all_coeffs()))
    k=len(K);counts=[];keep=np.ones(len(profiles),bool)
    for j,t in enumerate(thresholds):
        c=root_above(p,2*(t+shift));assert c==sturm_above(p,2*(t+shift));counts.append(c)
        keep&=(profiles[:,j]>=c)&(profiles[:,j]<=c+N-k)
    return keep,counts


def controls():
    checks=0
    for n in range(1,8):
        p=sp.Poly((X-2)**n*(X+1)**2*X,X);co=list(map(int,p.all_coeffs()))
        for t in (-2,-1,0,1,2,3):assert root_above(co,t)==sturm_above(co,t);checks+=1
    inter=0
    for bits in range(64):
        G=sp.eye(4)*5
        for b,(i,j) in enumerate(itertools.combinations(range(4),2)):G[i,j]=G[j,i]=1-2*((bits>>b)&1)
        co=list(map(int,G.charpoly(X).all_coeffs()))
        for th in (0,4,5,6,10):
            c=root_above(co,th);assert c==sturm_above(co,th);checks+=1
            for k in (1,2,3):
                for idx in itertools.combinations(range(4),k):
                    sub=G.extract(idx,idx);d=root_above(list(map(int,sub.charpoly(X).all_coeffs())),th)
                    assert d<=c<=d+4-k;inter+=1
    return {'translation_vs_sturm':checks,'actual_interlacing_cases':inter}


def run(catalog,out,construction_dir):
    start=time.monotonic();out=Path(out);out.mkdir(parents=True,exist_ok=True)
    raw=gzip.decompress(Path(catalog).read_bytes())
    if hashlib.sha256(raw).hexdigest()!=CATALOG_SHA:raise ValueError('Catalog bytes not frozen')
    polys=json.loads(raw);A=np.array(polys,dtype=np.int64)
    assert A.shape==(464205,19) and np.all(A[:,:3]==[1,-1,-10])
    ts=[-3,-2,-1,0,1,2,3];profile=np.stack([batch_above(A,t) for t in ts],axis=1)
    for i in (0,1,50,12345,234567,464204):
        for j,t in enumerate(ts):assert int(profile[i,j])==sturm_above(polys[i],t)
    sys.path.insert(0,str(construction_dir));import construction,exact,completion
    W,G=construction.build();rows=[]
    for name,K in [('positive18',[[4*int(i==j)+1 for j in range(18)] for i in range(18)]),('known24',exact.submatrix(G,construction.BASIS+construction.EXTRA_CORE)),('known57',G)]:
        assert exact.psd_rank(K)[0] and all(K[i][i]==5 for i in range(len(K))) and all(abs(K[i][j])==1 for i in range(len(K)) for j in range(i))
        keep,counts=query(profile,ts,K)
        r={'name':name,'core_size':len(K),'rank':exact.psd_rank(K)[1],'core_counts_above':[int(c) for c in counts],'basic_kept':int(keep.sum()),'basic_rejected':int((~keep).sum()),'scope':'only counting-function interlacing; not sufficient'}
        if keep.sum()<=64:r['kept_basic_polynomials']=[polys[i] for i in np.flatnonzero(keep)]
        if name=='known57':
            B=exact.submatrix(G,construction.BASIS);V,C,D,adj=completion.sphere(B);lookup={tuple(v):i for i,v in enumerate(V)};mask=(1<<len(V))-1
            for j in range(57):
                if j in construction.BASIS:continue
                v=[G[i][j] for i in construction.BASIS];v=[x*v[0] for x in v];mask &= adj[lookup[tuple(v)]]
            assert mask==0;r['exact_completion_vertices']=0;r['conditional_no_58']=True
        if name=='positive18':
            V,C,D,adj=completion.sphere(K);assert len(V)==0;r['exact_completion_vertices']=0;r['conditional_no_58']=True
        rows.append(r)
        print('PROFILE',r,flush=True)
    answer={'basic_count':len(A),'complete_catalog_sha256':CATALOG_SHA,'normalized_thresholds':ts,'gram_thresholds':[2*(t+8) for t in ts],'queries':rows,'controls':controls(),'spot_sturm_checks':42,'new_general_matrix_exclusions':0,'seconds':time.monotonic()-start}
    (out/'verification.json').write_text(json.dumps(answer,indent=2)+'\n');print('INTERFACE PASS',answer['seconds'],flush=True);return answer

if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser();a.add_argument('catalog',type=Path);a.add_argument('out',type=Path);a.add_argument('construction_dir',type=Path);v=a.parse_args();run(v.catalog,v.out,v.construction_dir)
