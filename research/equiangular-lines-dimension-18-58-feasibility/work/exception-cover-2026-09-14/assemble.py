"""Assemble a disjoint necessary spectral cover from exception multiplicities.
A missing/unresolved residual is always retained as an OPEN product domain.
"""
from pathlib import Path
from collections import Counter
import gzip,hashlib,json,sys,time
import numpy as np
from global_cover import decompose,write
from polynomial import multiply,power,moments
HERE=Path(__file__).resolve().parent


def digest_rows(rows):
    return hashlib.sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest()


def assemble(result_path,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);start=time.monotonic()
    L,ds,_=decompose();rows=json.loads(Path(result_path).read_text());by={tuple(r['domain']):r for r in rows}
    expected={(d['domain'][0],abs(d['domain'][1]),d['domain'][2]) for d in ds}
    assert len(by)==len(rows) and set(by)<=expected
    pieces=[];open_products=[];catalog=[];count=0
    for d in ds:
        n,T,Q=d['domain'];key=n,abs(T),Q;r=by.get(key)
        coeff=r['polynomials'] if r else [];prefixes=r['open'] if r else ([[1,-abs(T),(T*T-Q)//2]] if n>=2 else [])
        if T<0:
            coeff=[[a*(-1)**i for i,a in enumerate(p)] for p in coeff]
            prefixes=[[a*(-1)**i for i,a in enumerate(p)] for p in prefixes]
        if coeff:
            R=np.array(coeff,dtype=np.int64);assert R.shape==(len(coeff),n+1)
        for mult in d['multiplicities']:
            f=[1]
            for item,e in zip(L,mult):f=multiply(f,power(item['polynomial'],e))
            assert len(f)+n==19
            if coeff:
                bound=max(abs(int(v)) for v in R.flat)*sum(abs(a) for a in f)
                if bound>=2**63:raise OverflowError('assembly int64 bound')
                A=np.zeros((len(coeff),19),dtype=np.int64)
                for j,a in enumerate(f):A[:,j:j+n+1]+=int(a)*R
                assert np.all(A[:,:3]==np.array([1,-1,-10]))
                pieces.append(A);count+=len(A)
            if prefixes or r is None:
                open_products.append({'multiplicities':mult,'residual_domain':[n,T,Q],'residual_prefixes':prefixes,'state':'OPEN'})
        catalog.append({'domain':[n,T,Q],'multiplicity_patterns':len(d['multiplicities']),'emitted_residual_count':len(coeff),'complete':bool(r and r['complete']),'residual_sha256':digest_rows(sorted(coeff)),'open_prefix_count':len(prefixes)})
    allp=np.concatenate(pieces,axis=0) if pieces else np.empty((0,19),dtype=np.int64)
    # Exact multiplicity extraction proves theoretical disjointness; check it too.
    unique=np.unique(allp,axis=0);assert len(unique)==count
    rowslist=unique.tolist();data=json.dumps(rowslist,separators=(',',':')).encode()
    with gzip.GzipFile(filename=str(out/'polynomials.json.gz'),mode='wb',mtime=0) as f:f.write(data)
    write(out/'open-products.json',open_products);write(out/'catalog.json',catalog)
    known=False;prior=HERE.parent/'resultant-lift-2026-09-14/evidence/frontier.json.gz'
    if prior.exists():
        old=json.loads(gzip.decompress(prior.read_bytes()));print('PRIOR KEYS',old.keys(),flush=True)
        # Cross-round checks are diagnostics, not completeness assumptions.
        priorpolys=old.get('emitted_polynomials',[])
        if priorpolys:
            arr={tuple(p) for p in rowslist};num_emitted=0;num_open=0
            bymult={tuple(p['multiplicities']):p for p in open_products}
            def divpoly(a,b):
                if len(a)<len(b):return None
                r=list(a);q=[]
                for i in range(len(a)-len(b)+1):
                    v=r[i];q.append(v)
                    for j,c in enumerate(b):r[i+j]-=v*c
                return q if not any(r) else None
            for p in priorpolys:
                if tuple(p) in arr:num_emitted+=1;continue
                rem=p;mult=[]
                for factor in L:
                    e=0
                    while True:
                        q=divpoly(rem,factor['polynomial'])
                        if q is None:break
                        rem=q;e+=1
                    mult.append(e)
                record=bymult.get(tuple(mult));assert record is not None,('uncovered old spectrum',p)
                assert any(rem[:len(a)]==a for a in record['residual_prefixes'])
                num_open+=1
            known={'emitted':num_emitted,'covered_by_open_prefix':num_open,'total':len(priorpolys)}
    result={'basic_domain':{'degree':18,'trace':1,'square_trace':21,'integer_monic':True,'all_roots_real':True},'headers':len(ds),'reflection_representatives':len(expected),'completed_computational_domains':sum(r['complete'] for r in rows),'emitted_polynomials':len(rowslist),'complete':not open_products and set(by)==expected,'open_product_domains':len(open_products),'unique_open_residual_headers':len({tuple(x['residual_domain']) for x in open_products}),'polynomials_sha256':hashlib.sha256(data).hexdigest(),'a3_histogram':dict(sorted(Counter(int(a) for a in unique[:,3]).items())),'previous_output_contained':known,'seconds':time.monotonic()-start,'actual_58_matrices':0,'general_problem_decided':False}
    write(out/'summary.json',result);print('ASSEMBLED',result,flush=True);return result

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('results',type=Path);ap.add_argument('out',type=Path);args=ap.parse_args();assemble(args.results,args.out)
