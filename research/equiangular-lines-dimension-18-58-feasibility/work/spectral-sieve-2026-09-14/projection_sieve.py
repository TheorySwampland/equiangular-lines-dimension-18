"""Exact necessary eigenspace-projection sieve for the complete basic catalog.

Discovery may use vectorized min-plus arithmetic; every arithmetic bound is
checked before use. A scalar count witness is NOT a common Gram matrix.
"""
from __future__ import annotations
from pathlib import Path
from math import isqrt,gcd
from collections import defaultdict,Counter
from itertools import product
import gzip,hashlib,json,time
import numpy as np

CATALOG_SHA='d4d6ff3565f300616834bf1cb5ad5b61721d9309141e4abef80040923dda5fa7'
N=58
INF=10**12

def multiply(p,q,mod=None):
    ans=[0]*(len(p)+len(q)-1)
    for i,a in enumerate(p):
        for j,b in enumerate(q):ans[i+j]+=a*b
    return [a%mod for a in ans] if mod else ans

def value(p,a):
    z=0
    for c in p:z=z*a+c
    return z

def divide(p,a,mod=None):
    q=[p[0]]
    for x in p[1:]:q.append(x+a*q[-1])
    if mod:q=[v%mod for v in q]
    return q[:-1] if q[-1]==0 else None

def linear_profiles(p):
    row=[]
    for a in range(-4,5):
        q=p;m=0
        while len(q)>1:
            r=divide(q,a)
            if r is None:break
            m+=1;q=r
        if m:row.append((a,m,value(q,a)))
    return row

def deletion_residues():
    # 2 P_i = t(2t-1) v^2 (mod 4), with v monic of degree 8 over F_2.
    polys=[multiply([2,-1,0],multiply([1]+[(bits>>j)&1 for j in range(8)],
                                          [1]+[(bits>>j)&1 for j in range(8)]),4)
           for bits in range(256)]
    assert all(p[:3]==[2,3,0] for p in polys)
    out={}
    for a in range(-4,5):
        for m in range(1,19):
            vals=set()
            for p in polys:
                r=p
                for _ in range(m-1):
                    r=divide(r,a,4)
                    if r is None:break
                if r is not None:vals.add(value(r,a)%4)
            out[a,m]=tuple(sorted(vals))
    return out

def squarefree_part(k):
    s=1;p=2
    while p*p<=k:
        e=0
        while k%p==0:k//=p;e+=1
        if e%2:s*=p
        p+=1
    return s*k

def subset_bound(r):
    if not 0<=r<25:raise ValueError('Relative bound outside positive denominator')
    return 24*r//(25-r)

def minplus(allowed,max_sum):
    """dp[c,s] = minimum sum k_i^2 for c internal lengths summing to s."""
    dp=np.full((N+1,max_sum+1),INF,dtype=np.int64);dp[0,0]=0
    for c in range(1,N+1):
        for v in allowed:
            if v<=max_sum:
                np.minimum(dp[c,v:],dp[c-1,:max_sum+1-v]+v*v,out=dp[c,v:])
    return dp

def possible_products(d,k,l,rank_one=False,modulus=4):
    # x = S_ij * d * <E v_i,E v_j> is invariant under line switching.
    b=isqrt(k*l)
    return tuple(x for x in range(-b,b+1)
                 if (not rank_one or x*x==k*l)
                 and (d-x)**2<=(5*d-k)*(5*d-l)
                 and (x*x-k*l)%modulus==0)

def row_test(xs,A,B,count=57):
    if not xs:return 'no_pair'
    lo,hi=xs[0],xs[-1]
    if not count*lo<=A<=count*hi:return 'row_sum_range'
    g=0
    for x in xs:g=gcd(g,x-lo)
    if (g and (A-count*lo)%g) or (g==0 and A!=count*lo):return 'row_sum_congruence'
    if B<0:return 'negative_row_energy'
    if lo==hi:
        return None if B==count*lo*lo else 'constant_row_energy'
    # Upper chord through the extreme points of the parabola.
    if B>(lo+hi)*A-count*lo*hi:return 'row_energy_upper'
    u=max(x for x in xs if count*x<=A)
    v=min(x for x in xs if count*x>=A)
    if u==v:
        if B<count*u*u:return 'row_energy_lower'
    elif B<(u+v)*A-count*u*v:return 'row_energy_lower'
    return None

def prime_data(d,mu):
    ps=[];p=3
    while p<=d:
        if d%p==0 and mu%p and all(p%q for q in range(2,isqrt(p)+1)):ps.append(p)
        p+=2
    return [(p,{x*x%p for x in range(1,p)},next(e for e in range(1,p) if e not in {x*x%p for x in range(1,p)})) for p in ps]

def reduce_types(a,m,R,residue,pair_cache,prime_choices=()):
    d=abs(R);mu=2*(a+8);sgn=1 if R>0 else -1;modulus=4
    for p,e in prime_choices:modulus*=p
    initial=tuple(k for k in range(5*d+1) if (sgn*k)%4 in residue
                  and all(k%p==0 or pow((k*pow(e,-1,p))%p,(p-1)//2,p)==1 for p,e in prime_choices))
    key=(d,initial,m==1,modulus)
    if key not in pair_cache:
        pair_cache[key]={(k,l):possible_products(d,k,l,m==1,modulus) for k in initial for l in initial}
    pairs=pair_cache[key];allowed=set(initial);steps=[]
    while True:
        removed=[]
        for k in sorted(allowed):
            xs=sorted({x for l in allowed for x in pairs[k,l]})
            A=(mu-5)*k;B=mu*d*k-k*k;why=row_test(xs,A,B)
            if why:removed.append(k);steps.append({'k':k,'reason':why,'row_sum':A,'row_square_sum':B,'allowed_before':sorted(allowed),'products':xs})
        if not removed:break
        allowed.difference_update(removed)
    return sorted(allowed),steps

def minimum_counts(a,m,d,vals,dp_cache):
    mu=2*(a+8);target=d*mu*m;mid=tuple(k for k in vals if 0<k<5*d);key=(d,mid)
    maxsum=5*d*N
    if key not in dp_cache:dp_cache[key]=minplus(mid,maxsum)
    dp=dp_cache[key];best=INF;arg=None
    ns0=range(min(N,subset_bound(18-m))+1) if 0 in vals else [0]
    ns5=range(min(N,subset_bound(m))+1) if 5*d in vals else [0]
    for n0 in ns0:
        for n5 in ns5:
            c=N-n0-n5;s=target-5*d*n5
            if c<0 or not 0<=s<=maxsum:continue
            cost=int(dp[c,s])+n5*(5*d)**2
            if cost<best:best=cost;arg=(n0,n5,c,s)
    hist=None
    if arg is not None:
        n0,n5,c,s=arg;counts=Counter({0:n0,5*d:n5})
        while c:
            k=next(v for v in mid if s>=v and int(dp[c-1,s-v])+v*v==int(dp[c,s]))
            counts[k]+=1;c-=1;s-=k
        assert s==0;hist=[[k,n] for k,n in sorted(counts.items()) if n]
    return best,hist

def solve_profile(a,m,R,residue,dp_cache,pair_cache=None):
    d=abs(R);sgn=1 if R>0 else -1;mu=2*(a+8);target=d*mu*m
    if d==0:raise ValueError('Cofactor value must be nonzero')
    if pair_cache is None:pair_cache={}
    pd=prime_data(d,mu);records=[];best=INF;best_witness=None;best_branch=None
    for choices in product(*[[(p,1),(p,e)] for p,qr,e in pd]):
        allowed,local_steps=reduce_types(a,m,R,residue,pair_cache,choices)
        classes=sorted({squarefree_part(k) for k in allowed if k>0}) if m==1 else [None]
        class_results=[]
        for cls in classes:
            vals=allowed if cls is None else [k for k in allowed if k==0 or squarefree_part(k)==cls]
            current,hist=minimum_counts(a,m,d,vals,dp_cache)
            class_results.append({'square_class':cls,'minimum_square_sum':None if current>=INF else current,'scalar_histogram':hist})
            if current<best:best=current;best_witness=hist;best_branch={'prime_choices':choices,'square_class':cls}
        records.append({'prime_choices':choices,'allowed_after_row_cuts':allowed,'row_type_exclusions':local_steps,'classes':class_results})
    rhs=24*m*d*d*(N+24)+target*target;excluded=(best>=INF or (N+24)*best>rhs)
    if best_witness is not None:
        assert sum(n for k,n in best_witness)==N
        assert sum(k*n for k,n in best_witness)==target
        assert sum(k*k*n for k,n in best_witness)==best
        assert all((sgn*k)%4 in residue for k,n in best_witness)
        assert sum(n for k,n in best_witness if k==0)<=subset_bound(18-m)
        assert sum(n for k,n in best_witness if k==5*d)<=subset_bound(m)
        if m==1:assert len({squarefree_part(k) for k,n in best_witness if k})==1
    return {'a':a,'multiplicity':m,'cofactor_value':R,'residue_mod4':list(residue),
            'physical_eigenvalue':mu,'integer_length_sum':target,'bound_numerator_over_82':rhs,
            'branches':records,'minimum_square_sum':None if best>=INF else best,
            'minimizing_branch':best_branch,'minimizing_scalar_histogram':best_witness,'excluded':excluded}

def run(catalog,out,max_den=32):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);start=time.monotonic()
    raw=gzip.decompress(Path(catalog).read_bytes())
    if hashlib.sha256(raw).hexdigest()!=CATALOG_SHA:raise ValueError('Catalog hash mismatch')
    polys=json.loads(raw);assert len(polys)==464205
    profiles=[linear_profiles(p) for p in polys];used=Counter(v for row in profiles for v in row if abs(v[2])<=max_den)
    residues=deletion_residues();cache={};pair_cache={};results={};lastd=None
    for key in sorted(used,key=lambda x:(abs(x[2]),x)):
        a,m,R=key
        if abs(R)!=lastd:cache.clear();pair_cache.clear();lastd=abs(R)
        results[key]=solve_profile(a,m,R,residues[a,m],cache,pair_cache)
        if len(results)%100==0:print('PROFILE',len(results),'/',len(used),'seconds',round(time.monotonic()-start,2),flush=True)
    rows=[];survive=[];reasons=Counter()
    for i,row in enumerate(profiles):
        failures=[list(v) for v in row if v in results and results[v]['excluded']]
        if failures:rows.append([i,failures]);reasons[tuple(failures[0])]+=1
        else:survive.append(i)
    def write(name,v):
        (out/name).write_text(json.dumps(v,separators=(',',':'))+'\n')
    write('profile-certificates.json',[results[k]|{'spectra_with_profile':used[k]} for k in sorted(results)])
    with gzip.GzipFile(filename=str(out/'exclusions.json.gz'),mode='wb',mtime=0) as f:f.write(json.dumps(rows,separators=(',',':')).encode())
    write('survivor-ids.json',survive)
    ans={'baseline':'67f3db08ceb0ba8b0ff4d672a8a8d25ec4c5234a','input_sha256':CATALOG_SHA,'basic_count':len(polys),'max_cofactor_absolute_value':max_den,'profiles_checked':len(results),'profiles_excluded':sum(v['excluded'] for v in results.values()),'excluded':len(rows),'remaining':len(survive),'actual_constructions':0,'not_full_seidel_sieve':True,'seconds':time.monotonic()-start}
    write('summary.json',ans);print('RESULT',ans,flush=True)
    return ans

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);p.add_argument('--max-den',type=int,default=32);a=p.parse_args();run(a.catalog,a.out,a.max_den)
