"""Independent coefficient-box low-factor audit, with catalog inclusion checks.
No derivative tree is used to generate the low-degree factor library.
"""
from pathlib import Path
from collections import defaultdict
import json,time,hashlib,argparse
from low_catalog import library
from auxiliary import library as exception_library
from polynomial import moments,multiply
from global_cover import decompose,write


def run(results_path,out):
    start=time.monotonic();out=Path(out);out.mkdir(parents=True,exist_ok=True);polys,boxes=library(21);counts=[sum(len(p)==d+1 for p in polys) for d in range(1,5)]
    assert counts==[9,61,574,4490]
    exc=exception_library();exset={tuple(f['polynomial']) for f in exc};fs=[]
    for f in polys:
        if tuple(f) in exset:continue
        s=moments(f,len(f)-1)
        if len(f)==2:s.append(s[1]**2)
        assert s[2]>=2*s[0]
        fs.append((s[2],s[0],s[1],f))
    fs.sort();by=defaultdict(list);calls=0
    def rec(first,n,T,Q,f):
        nonlocal calls
        calls+=1;by[n,T,Q].append(f)
        for i in range(first,len(fs)):
            q,d,t,p=fs[i]
            if Q+q>21:break
            rec(i,n+d,T+t,Q+q,multiply(f,p))
    rec(0,0,0,0,[1]);generated_headers=len(by);L,ds,_=decompose();idx=next(i for i,r in enumerate(L) if r['degree']==8)
    rows=json.loads(Path(results_path).read_text());actual={tuple(r['domain']):r for r in rows}
    assert len(actual)==len(rows)==326 and all(r['complete'] and not r['open'] for r in rows)
    checked=0;count=0
    for d in ds:
        n,T,Q=d['domain'];r=actual[n,abs(T),Q]
        got={tuple(a*(-1)**i if T<0 else a for i,a in enumerate(p)) for p in r['polynomials']}
        needed={tuple(p) for p in by[n,T,Q]};assert len(needed)==len(by[n,T,Q]) and needed<=got
        if n<=4:assert needed==got
        checked+=len(needed);count+=sum(m[idx]==0 for m in d['multiplicities'])*len(needed)
    assert count==44475
    result={'factor_counts':counts,'coefficient_boxes':boxes,'residual_products':calls,'independent_headers':generated_headers,'catalog_residual_inclusion_checks':checked,'complete_basic_all_factors_degree_le4':count,'derivative_generator_used_for_low_classification':False,'seconds':time.monotonic()-start}
    write(Path(out)/'verification.json',result);print('LOW INDEPENDENT PASS',result,flush=True);return result

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('results',type=Path);a.add_argument('out',type=Path);x=a.parse_args();x.out.mkdir(parents=True,exist_ok=True);run(x.results,x.out)
