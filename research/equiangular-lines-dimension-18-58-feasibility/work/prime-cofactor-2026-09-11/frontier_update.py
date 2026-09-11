"""Rebuild, rather than trust, the old complete two-high-factor frontier.

Completeness of the irreducible library is inherited from the independently
replayed previous stage. --with-prior in replay.py regenerates that library.
This file enumerates the complements in a different loop order and checks
all identities and all old/new exclusion labels using exact arithmetic.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import hashlib,json
from verify_prime import excludes as prime_excludes

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/'high-factor-frontier-2026-09-11'
BASELINE='d148a4e2d1e252a437555285bccd9ec12c9b1368'
FINGERPRINTS={'frontier.json':'f15ad6e26fd2c8ec066a1365f78d3d23235fb7c8f8515af96d1e85a342bc4413',
              'small-factor-library.json':'2b2df100cf032a19abf234ef31f297cf569aa7568a6132ca3ceb87499268389b'}


def mul(a,b):
    z=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):z[i+j]+=x*y
    return z


def strip(p,a):
    p=list(p);m=0
    while len(p)>1:
        q=[p[0]]
        for c in p[1:]:q.append(c+a*q[-1])
        if q[-1]:return m,q[-1]
        p=q[:-1];m+=1
    return m,p[0]


def old_gate(p):
    m,c=strip(p,0)
    if 1<=m<=17 and abs(c)==1 and (m,c) not in {(2,-1),(10,1),(12,-1),(12,1),(14,-1),(14,1)}:return 1
    for a in (-3,-1,1,3):
        m,c=strip(p,a)
        if m==1 and abs(c)==1 and a*c%4==3:return 2
    return 0


def validate_records(data,library):
    actual={};counts=Counter()
    for row in data['records']:
        a,b,i,j,m,u,v,g,c,flag=row
        assert (a,b) in ((5,5),(5,6))
        p=mul(library[str(a)][i],library[str(b)][j])
        for _ in range(u):p=mul(p,[1,-1])
        for _ in range(v):p=mul(p,[1,1])
        if g:
            assert g in (-1,1);p=mul(p,[1,-g,-1])
        p += [0]*m
        assert len(p)==19 and p[:3]==[1,-1,-10]
        assert strip(p,0)==(m,c) and old_gate(p)==flag
        key=tuple(p);assert key not in actual
        actual[key]=((a,b),flag);counts[a,b,flag]+=1
    # Complements first, then an ordered double factor loop, deduplicating
    # only full coefficient vectors. No stored exclusion count is consumed.
    independent={}
    for a,b in ((5,5),(5,6)):
        for m,u,v,g in product(range(19-a-b),range(4),range(4),(0,-1,1)):
            if m+u+v+2*bool(g)!=18-a-b or u+v+3*bool(g)>3:continue
            low=[1]
            for _ in range(u):low=mul(low,[1,-1])
            for _ in range(v):low=mul(low,[1,1])
            if g:low=mul(low,[1,-g,-1])
            low += [0]*m
            for f in library[str(a)]:
                for h in library[str(b)]:
                    if -f[1]-h[1]+u-v+g!=1:continue
                    if f[1]**2-2*f[2]+h[1]**2-2*h[2]+u+v+3*bool(g)!=21:continue
                    p=tuple(mul(mul(f,h),low));independent[p]=((a,b),old_gate(p))
    assert actual==independent
    assert len(actual)==369
    assert sum(deg==(5,5) for deg,flag in actual.values())==323
    assert sum(deg==(5,6) for deg,flag in actual.values())==46
    return actual


def global_endpoints():
    # log(2) > 2(1/3+1/(3*3^3)); log(5)>2log(2)+2/9.
    l2=F(56,81);l5=2*l2+F(2,9)
    bounds=[F(77,4)+F(61,50)*l2,
            F(77,4)+F(61,50)*l5,
            F(77,4)+F(127,50)*l2]
    assert bounds[0]>20 and bounds[1]>21 and bounds[2]>21
    # Complement budget zero means t^7; budget one means t^6(t +/-1).
    # Prior unit theorem closes m=6,7, for either cofactor sign.
    assert all((m,c) not in {(2,-1),(10,1),(12,-1),(12,1),(14,-1),(14,1)}
               for m in (6,7) for c in (-1,1))
    assert all(prime_excludes(7,c) for c in (-3,-2,2,3))
    return {'verified':True,'log2_strict_lower':str(l2),'log5_strict_lower':str(l5),
       'trace20_norm_at_least2_lower':str(bounds[0]),
       'trace21_norm_at_least5_lower':str(bounds[1]),
       'trace21_norm4_even_resultant_lower':str(bounds[2]),
       'degree11_high_part_cases_exhausted':True,
       'seidel_high_part_total_degree_at_most':10,
       'basic_moment_high_part_bound_remains':11}


def run(write=True):
    loaded={}
    for name,sha in FINGERPRINTS.items():
        raw=(PRIOR/name).read_bytes();assert hashlib.sha256(raw).hexdigest()==sha
        loaded[name]=json.loads(raw)
    lib=loaded['small-factor-library.json'];assert len(lib['5'])==130 and len(lib['6'])==30
    domain=validate_records(loaded['frontier.json'],lib)
    counts={label:Counter() for label in ('5+5','5+6')};records=[]
    for p,(degrees,old) in sorted(domain.items()):
        m,c=strip(p,0);new=(not old and prime_excludes(m,c));label='+'.join(map(str,degrees))
        status='previously_excluded' if old else 'new_small_cofactor_exclusion' if new else 'unresolved'
        counts[label][status]+=1
        records.append({'polynomial_descending':list(p),'degrees':list(degrees),'zero_multiplicity':m,
            'nonzero_cofactor_constant':c,'old_code':old,'status':status})
    assert dict(counts['5+5'])=={'previously_excluded':264,'unresolved':55,'new_small_cofactor_exclusion':4}
    assert dict(counts['5+6'])=={'previously_excluded':42,'new_small_cofactor_exclusion':4}
    assert len([r for r in records if r['status']=='unresolved'])==55
    assert all(r['degrees']==[5,5] for r in records if r['status']=='unresolved')
    bad=json.loads(json.dumps(loaded['frontier.json']));bad['records'].pop()
    try:validate_records(bad,lib)
    except AssertionError:omission_rejected=True
    else:raise AssertionError('incomplete frontier accepted')
    bad=json.loads(json.dumps(loaded['frontier.json']));bad['records'][0][-1]=99
    try:validate_records(bad,lib)
    except AssertionError:label_change_rejected=True
    else:raise AssertionError('corrupt exclusion accepted')
    out={'verified':True,'baseline':BASELINE,'prior_inputs_sha256':FINGERPRINTS,
         'scope':'Complete old two-high-factor basic layer, updated by uniformly proved Seidel necessities; 55 remains a subset count, not global 58 candidates',
         'summary':{k:dict(v) for k,v in counts.items()},'total_basic':369,'previous_exclusions':306,
         'additional_exclusions':8,'total_excluded':314,'remaining':55,
         'remaining_multiplicity_norm_histogram':[[m,d,n] for (m,d),n in sorted(Counter((r['zero_multiplicity'],abs(r['nonzero_cofactor_constant'])) for r in records if r['status']=='unresolved').items())],
         'global_endpoint_check':global_endpoints(),
         'corruption_controls':{'omitted_candidate_rejected':omission_rejected,'corrupt_old_exclusion_rejected':label_change_rejected},
         'records':records}
    if write:(HERE/'frontier-update.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    return out

if __name__=='__main__':
    r=run();print(json.dumps({k:v for k,v in r.items() if k!='records'},ensure_ascii=False,indent=2))
