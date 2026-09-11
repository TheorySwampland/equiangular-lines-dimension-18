"""Apply the uniform norm-two theorem to all four frozen complete layers.

An input ledger may contain inherited exclusions. Newly excluded means the
old exclusion list was empty and the new theorem's hypotheses hold. Complete
layer generation and the old inequalities are separately replayed upstream.
"""
from pathlib import Path
from math import prod
from functools import lru_cache
from collections import Counter
import argparse,gzip,hashlib,json,sys,time

HERE=Path(__file__).resolve().parent
NAMES=('low-ledger','single-high-5-ledger','single-high-6-ledger','single-high-7-ledger')

def normalize(p):
    assert len(p)==19 and p[:3]==[1,-1,-10]
    m=0
    for x in reversed(p):
        if x:return m,x
        m+=1
    raise AssertionError('The zero polynomial is not a parent.')

def multiply(p,q):
    out=[0]*(len(p)+len(q)-1)
    for i,a in enumerate(p):
        for j,b in enumerate(q):out[i+j]+=a*b
    return out

def inspect(w):
    manifest=json.loads((HERE/'ledger-input.json').read_text())['files']
    for name,expected in manifest.items():
        if hashlib.sha256((w/name).read_bytes()).hexdigest()!=expected:
            raise AssertionError(('changed frozen ledger input',name))
    result={};sources={};counted=[]
    for name in NAMES:
        f=w/(name+'.json.gz');raw=f.read_bytes();sources[name+'.json.gz']=hashlib.sha256(raw).hexdigest()
        rows=json.loads(gzip.decompress(raw));seen=set();base=Counter();new=Counter();old=0
        for row in rows:
            p=row['polynomial'];m,c=normalize(p)
            assert tuple(p)not in seen;seen.add(tuple(p))
            if name=='low-ledger':
                independent_m=0;independent_c=1;expanded=[1]
                for factor,k in row['factors']:
                    assert 1<=len(factor)-1<=4
                    if factor==[1,0]:independent_m+=k
                    else:independent_c*=factor[-1]**k
                    for _ in range(k):expanded=multiply(expanded,factor)
                assert expanded==p and (m,c)==(independent_m,independent_c)
            else:
                high=row['high_factor'];comp=row['complement']
                assert len(high)==int(name.split('-')[2])+1 and high[-1]!=0
                assert multiply(high,comp)==p
                assert (m,c)==(row['zero_multiplicity'],row['cofactor_value'])
            old+=not row['exclusion_reasons']
            hit=m>0 and abs(c)==2 and m not in (2,3,4,6)
            if hit:
                base[m,c]+=1
                if not row['exclusion_reasons']:new[m,c]+=1
        result[name]={'basic':len(rows),'old_remaining':old,'basic_covered_by_combined_norm_two_rule':sum(base.values()),
                     'new_exclusions':sum(new.values()),'remaining':old-sum(new.values()),
                     'new_by_m_and_constant':[[m,c,n] for (m,c),n in sorted(new.items())],
                     'basic_by_m_and_constant':[[m,c,n] for (m,c),n in sorted(base.items())]}
        counted.append(seen)
    # Degrees distinguish the four layers; also check actual disjointness.
    allp=set()
    for values in counted:assert not(allp&values);allp|=values
    assert len(allp)==307149
    assert [result[n]['new_exclusions'] for n in NAMES]==[4567,7048,13405,20196]
    assert [result[n]['remaining'] for n in NAMES]==[20214,18920,31118,29912]
    out={'verified':True,'scope':'All four disjoint frozen complete layers, with inherited exclusion lists retained; not all 58 candidates',
         'layers':result,'source_sha256':sources,'old_remaining':sum(r['old_remaining'] for r in result.values()),
         'new_exclusions':sum(r['new_exclusions'] for r in result.values()),'remaining':sum(r['remaining'] for r in result.values()),
         'basic_covered_by_rule':sum(r['basic_covered_by_combined_norm_two_rule'] for r in result.values())}
    assert(out['old_remaining'],out['new_exclusions'],out['remaining'],out['basic_covered_by_rule'])==(145380,45216,100164,65800)
    return out

def independent_unit_count(w):
    """Independent multiplication-count route: exactly one norm-two factor.

Use a multiset generating function for low unit factors, then insert the
unique norm-two factor; high factors are inserted separately and only once.
No parent ledger polynomial enters this count.
"""
    sys.path.insert(0,str(w));from low_exact import library
    lib,_=library()
    low=[(tuple(p),len(p)-1,-p[1],p[1]**2-(2*p[2] if len(p)>2 else 0)) for p in lib if p[-1]and abs(p[-1])<=2]
    units=Counter((d,t,q,p[-1]) for p,d,t,q in low if abs(p[-1])==1)
    twos=[(d,t,q,p[-1]) for p,d,t,q in low if abs(p[-1])==2]
    from math import comb
    dp={(0,0,0,1):1}
    for (d,t,q,c),L in sorted(units.items(),reverse=True):
        nxt={}
        for (D,T,Q,C),n in dp.items():
            for k in range(min((16-D)//d,(20-Q)//q)+1):
                key=(D+k*d,T+k*t,Q+k*q,C*c**k)
                nxt[key]=nxt.get(key,0)+n*comb(L+k-1,k)
        dp=nxt
    ms=[m for m in range(1,18) if m not in (2,3,4,6)]
    @lru_cache(None)
    def unit_complement(D,T,Q,c):
        if min(D,Q)<0:return 0
        return sum(dp.get((D,T,Q,sign),0) for sign in (-1,1))
    counts={'low-ledger':sum(unit_complement(18-m-d,1-t,21-q,c) for m in ms for d,t,q,c in twos)}
    raw=(w/'input/factor-library-5-7.json.gz').read_bytes()
    highlib=json.loads(gzip.decompress(raw));high={d:set() for d in (5,6,7)}
    for row in highlib:
        assert row['complete'] and not any(row['tree']['deferred'])
        for p in row['irreducibles']:
            high[row['degree']].add(tuple(p));high[row['degree']].add(tuple(v*(-1)**i for i,v in enumerate(p)))
    for d,ps in high.items():
        total=0
        groups=Counter((-p[1],p[1]**2-2*p[2],abs(p[-1])) for p in ps if abs(p[-1])<=2)
        for (t,q,c),copies in groups.items():
            if c==2:
                total+=copies*sum(unit_complement(18-m-d,1-t,21-q,2) for m in ms)
            else:
                total+=copies*sum(unit_complement(18-m-d-d1,1-t-t1,21-q-q1,2)
                                 for m in ms for d1,t1,q1,c1 in twos)
        counts[f'single-high-{d}-ledger']=total
    assert counts==dict(zip(NAMES,(8817,11234,19105,26644)))
    return {'verified':True,'basic_covered_counts':counts,'unit_groups':len(units),'norm_two_low_factors':len(twos),
            'no_parent_ledger_used':True,'high_library_sha256':hashlib.sha256(raw).hexdigest()}

def run(w,independent=False):
    start=time.monotonic();out=inspect(w)
    if independent:out['independent_factor_count']=independent_unit_count(w)
    out['seconds']=time.monotonic()-start
    (HERE/'impact-verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k not in ('layers','source_sha256')},indent=2));return out

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('ledger_directory',type=Path);p.add_argument('--independent-count',action='store_true');a=p.parse_args();run(a.ledger_directory,a.independent_count)
