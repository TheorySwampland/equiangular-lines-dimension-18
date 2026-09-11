"""Independent Fraction replay of the 109-branch occupancy certificates.

No optimizer or discovery code is imported. The two whole-parent exclusions
and one boundary reduction in verify_short.py independently reconstruct their
finite deletion domains.
"""
from pathlib import Path
from fractions import Fraction as F
from math import prod
from collections import Counter
import json,hashlib,time,tarfile,io
HERE=Path(__file__).resolve().parent;OLD=HERE.parent/'integer-structure-2026-09-11'

def pmul(a,b):
    c=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):c[i+j]+=x*y
    return c

def polynomial(roots):
    a=[1]
    for r in roots:a=pmul(a,[1,-r])
    return a

def evalp(p,x):
    v=0
    for a in p:v=v*x+a
    return v

def parent(row):
    ts=[-8]+[t for t,m in zip(range(-4,5),row['multiplicities']) if m]
    ms=[40]+[m for m in row['multiplicities'] if m];e=len(ts)
    basis=[polynomial([t for j,t in enumerate(ts) if j!=i]) for i in range(e)]
    den=[2*prod(t-u for u in ts if u!=t) for t in ts]
    w=[[F(evalp(p,t),d) for t,d in zip(ts,den)] for p in row['types']]
    g=[[F(16+2*t)*a for t,a in zip(ts[1:],q[1:])] for q in w]
    A=[[1]*len(w)]+[[p[k] for p in row['types']] for k in range(3,e)]
    b=[58]+[2*sum(m*p[k] for m,p in zip(ms,basis)) for k in range(3,e)]
    assert all(sum(q)==1 and min(q)>=0 for q in w)
    assert all(sum(q)==5 for q in g)
    return ts,ms,w,g,A,b

def capacity(c,ms,g,allowed):
    if c['side']=='all_components':
        j=c['type_index'];q=g[j]
        assert list(map(str,q))==c['physical_norms']
        gamma=sum(v*v/m for v,m in zip(q,ms))-1
        coeff=[int(i==j) for i in allowed]
    else:
        inds=[j-1 for j in c['eigenspace_indices']];d=sum(ms[j] for j in inds);assert d==c['dimension']
        t=F(c['threshold']);assert 0<=t<=5
        gamma=t*t/d+(5-t)**2/(18-d)-1
        if c['side']=='at_least':
            assert t>=F(5*d,18);coeff=[int(sum(g[i][j] for j in inds)>=t) for i in allowed]
        else:
            assert c['side']=='at_most' and t<=F(5*d,18);coeff=[int(sum(g[i][j] for j in inds)<=t) for i in allowed]
    assert str(gamma)==c['gamma'] and gamma>0 and c['maximum']==24//gamma
    return coeff,c['maximum']

def all_feasibility_bounds(ms,gg,nn):
    # Between occupied projection levels, the tightest bound is at an occupied
    # endpoint: this checks every threshold, including those of zero-count types.
    occupied=[(q,n) for q,n in zip(gg,nn) if n];checks=0
    for q,n in occupied:
        gamma=sum(a*a/d for a,d in zip(q,ms))-1
        assert n<=24//gamma;checks+=1
    for mask in range(1,(1<<len(ms))-1):
        inds=[j for j in range(len(ms)) if mask>>j&1];d=sum(ms[j] for j in inds);mid=F(5*d,18)
        entries=[(sum(q[j] for j in inds),n) for q,n in occupied]
        for t in {v for v,_ in entries}:
            total=sum(n for v,n in entries if (v>=t if t>=mid else v<=t))
            gamma=t*t/d+(5-t)**2/(18-d)-1
            assert total<=24//gamma;checks+=1
    return checks

def run():
    start=time.monotonic()
    # Publication changes transport only: retain the complete original byte streams.
    manifest=json.loads((HERE/'input-manifest.json').read_text())
    archive_info=json.loads((HERE/'archive-manifest.json').read_text())
    pieces=[]
    for entry in archive_info['parts']:
        piece=(HERE/entry['name']).read_bytes()
        assert len(piece)==entry['size'] and hashlib.sha256(piece).hexdigest()==entry['sha256']
        pieces.append(piece)
    packed=b''.join(pieces)
    assert len(packed)==archive_info['combined_size']
    assert hashlib.sha256(packed).hexdigest()==archive_info['combined_sha256']
    with tarfile.open(fileobj=io.BytesIO(packed), mode='r:xz') as archive:
        assert set(archive.getnames())==set(manifest)
        payload={name:archive.extractfile(name).read() for name in manifest}
    for name,raw_bytes in payload.items():
        assert len(raw_bytes)==manifest[name]['size']
        assert hashlib.sha256(raw_bytes).hexdigest()==manifest[name]['sha256']
    raw=payload['integer_strong.json'];rows=json.loads(raw)['rows']
    prior=json.loads(payload['integer-branches.json'])['rows']
    data=json.loads(payload['occupancy-certificates.json'])
    assert hashlib.sha256(raw).hexdigest()==data['input_sha256']
    expected={(row['id'],b['branch']) for row in prior if row['id'] not in (5,6,12,20,27) for b in row['branches'] if b['status']=='integer_feasible'}
    got={(row['id'],b['branch']) for row in data['rows'] for b in row['branches']};assert got==expected and len(got)==109
    total=Counter();summary=[];checks=0
    for row in data['rows']:
        ts,ms,w,g,A,b=parent(rows[row['id']]);assert row['spectrum']==[[11+2*t,m] for t,m in zip(ts,ms)]
        excluded=0
        for br in row['branches']:
            allowed=br['allowed'];old=next(r for r in prior[row['id']]['branches'] if r['branch']==br['branch']);assert old['allowed']==allowed
            if br['status']=='excluded_farkas':
                y=br['equality_dual'];assert len(y)==len(A)
                slack=[sum(z*r[i] for z,r in zip(y,A)) for i in allowed];target=sum(yj*bj for yj,bj in zip(y,b))
                for c in br['capacity_terms']:
                    z=c['coefficient'];assert isinstance(z,int) and z>0
                    col,bound=capacity(c,ms[1:],g,allowed);slack=[s+z*a for s,a in zip(slack,col)];target+=z*bound
                assert min(slack,default=0)>=0 and target<0 and target==br['target_dot'];excluded+=1
            else:
                assert br['status']=='rational_feasible';nn=list(map(F,br['counts']));assert len(nn)==len(allowed) and min(nn)>=0 and sum(nn)==58
                assert all(sum(n*w[i][j] for n,i in zip(nn,allowed))==m for j,m in enumerate(ms))
                checks+=all_feasibility_bounds(ms[1:],[g[i] for i in allowed],nn)
            total[br['status']]+=1
        assert row['whole_parent_excluded']==(excluded==len(row['branches']))
        summary.append({'id':row['id'],'input_branches':len(row['branches']),'excluded':excluded,'not_excluded':len(row['branches'])-excluded})
    assert total==Counter(excluded_farkas=39,rational_feasible=70)
    whole=[r['id'] for r in data['rows'] if r['whole_parent_excluded']];assert whole==[3,18]
    return {'verified':True,'input_sha256':data['input_sha256'],'branch_coverage':109,'excluded_branches':39,'rational_feasible_branches':70,'rational_witness_threshold_checks':checks,'new_parent_exclusions':whole,'remaining_integer_parent_ids':[i for i in range(28) if i not in (3,5,6,12,18,20,27)],'scope':'All indicated branch linear relaxations; 70 surviving branches are not newly certified integer feasible or realizable','by_parent':summary,'seconds':time.monotonic()-start}
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Do not use -O')
    print(json.dumps(run(),indent=2))
