"""All unramified higher residue fields at the fixed primes <=47.
This refines E1 supports; a rational count witness remains only necessary data.
"""
from pathlib import Path
import gzip, hashlib, json, sys, time, warnings
from functools import lru_cache
import sympy as sp
HERE=Path(__file__).resolve().parent
from deletion import X, configuration
from local_screen import PRIMES, check_certificate

def mul(a,b,g,p):
    d=len(g)-1;c=[0]*(2*d-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):c[i+j]=(c[i+j]+x*y)%p
    for k in range(2*d-2,d-1,-1):
        v=c[k]
        for j in range(d):c[k-d+j]=(c[k-d+j]-v*g[j])%p
    return c[:d]

def remainder(h,g,p):
    d=len(g)-1;a=[0]*d
    for v in h:
        top=a[-1];a=[int(v)%p,*a[:-1]]
        for j in range(d):a[j]=(a[j]-top*g[j])%p
    return a

def power(a,n,g,p):
    z=[1]+[0]*(len(g)-2)
    while n:
        if n&1:z=mul(z,a,g,p)
        a=mul(a,a,g,p);n//=2
    return z

def field_char(h,g,p):
    a=remainder(h,g,p)
    if not any(a):return 0
    z=power(a,(p**(len(g)-1)-1)//2,g,p)
    if any(z[1:]) or z[0] not in (1,p-1):raise ValueError('Non-field or Euler failure')
    return 1 if z[0]==1 else -1

@lru_cache(None)
def factors(q):
    Q=sp.Poly.from_list(q,X);disc=int(Q.discriminant());out=[]
    if Q.degree()<2:return out
    for p in PRIMES:
        if disc%p==0:continue
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            unit,parts=sp.factor_list(Q,modulus=p)
        gs=[]
        for g,m in parts:
            if m!=1:raise ValueError('Bad reduction entered the experiment')
            gs.append([int(x)%p for x in g.monic().all_coeffs()])
        prod=sp.Poly(1,X,modulus=p)
        for g in gs:prod*=sp.Poly.from_list(g,X,modulus=p)
        if prod!=Q.set_modulus(p):raise ValueError('Incomplete mod-p factorization')
        out.append({'p':p,'q':list(q),'factors':gs})
    return out

def run():
    start=time.monotonic();out=HERE/'run-extension';out.mkdir(exist_ok=True)
    source=HERE/'run-source/records.json.gz'
    raw=gzip.decompress(source.read_bytes());rs={r['id']:r for r in json.loads(raw)}
    linear=json.loads((HERE/'run-linear/result.json').read_text())
    selected=[r['id'] for r in linear['records'] if not r['parent_excluded']]
    result={'scope':'all E1 survivors; every higher irreducible residue factor at the same fourteen unramified primes','selected_ids':selected,'source_sha256':hashlib.sha256(raw).hexdigest(),'primes':list(PRIMES),'records':[]}
    for prev in linear['records']:
        if prev['parent_excluded']:continue
        r=rs[prev['id']];active=set()
        for b in prev['branches']:
            ss=tuple(b['indices']);check_certificate(r,ss,b['certificate'])
            if not b['certificate']['status'].startswith('EXCLUDED'):active.add(ss)
        initial=sorted(active);qs=[tuple(map(int,q.all_coeffs())) for q,m in sp.Poly.from_list(r['basic'],X).factor_list()[1] if m==1 and q.degree()>1]
        decompositions=[fact for q in qs for fact in factors(q)];channels=[];changes=[]
        for dec in decompositions:
            for g in dec['factors']:
                if len(g)<=2:continue
                p=dec['p'];ascending=list(reversed(g));chars=[field_char(h,ascending,p) for h in r['deck']]
                channels.append({'q':dec['q'],'p':p,'g':g,'characters':chars})
                follow=set()
                for ss in active:
                    if len({chars[i] for i in ss}-{0})<=1:follow.add(ss)
                    else:
                        for e in (-1,1):follow.add(tuple(i for i in ss if chars[i] in (0,e)))
                if active!=follow:changes.append(len(channels)-1)
                active=follow
                if len(active)>10000:raise RuntimeError('OPEN support guard; no exclusion may be emitted')
        branches=[]
        for ss in sorted(active):
            cert=configuration(dict(r,deck=[r['deck'][i] for i in ss]));check_certificate(r,ss,cert)
            branches.append({'indices':list(ss),'certificate':cert})
        row={'id':r['id'],'initial_supports':list(map(list,initial)),'decompositions':decompositions,'channels':channels,'changed_channels':changes,'branches':branches,'excluded':all(b['certificate']['status'].startswith('EXCLUDED') for b in branches)}
        result['records'].append(row)
        if len(result['records'])%20==0:print('done',len(result['records']),'excluded',sum(x['excluded'] for x in result['records']),flush=True)
    result['summary']={'parents':len(selected),'excluded_ids':[r['id'] for r in result['records'] if r['excluded']],'initial_supports':sum(len(r['initial_supports']) for r in result['records']),'final_supports':sum(len(r['branches']) for r in result['records']),'channels':sum(len(r['channels']) for r in result['records']),'parents_changed':sum(bool(r['changed_channels']) for r in result['records']),'seconds':time.monotonic()-start}
    (out/'result.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
    (out/'summary.json').write_text(json.dumps(result['summary'],indent=2)+'\n');print(result['summary'],flush=True)
    return result
if __name__=='__main__':run()
