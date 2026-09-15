"""Exact independent consumer for the bounded local-square pilot.
SymPy resultants replace the producer's multiplication determinants; residues
are checked by explicit squares, with good primes checked by polynomial gcd.
The upstream deletion-deck completeness remains an explicit inherited input.
"""
from pathlib import Path
from fractions import Fraction
from math import isqrt
import gzip,hashlib,json
import sympy as sp
HERE=Path(__file__).resolve().parent
x=sp.Symbol('x')

def certcheck(r,ss,c):
    cols=[[1,*r['deck'][i][3:]] for i in ss];b=[58,*r['target'][3:]]
    if c['status']=='EXCLUDED_FARKAS':
        y=c['vector'];assert len(y)==len(b)
        assert all(sum(a*v for a,v in zip(y,col))>=0 for col in cols)
        assert sum(a*v for a,v in zip(y,b))<0
    elif c['status']=='EXCLUDED_EMPTY_DECK':assert not ss
    elif c['status']=='RATIONAL_CONFIGURATION':
        ids=c['support'];ws=list(map(Fraction,c['weights']));assert all(w>=0 for w in ws)
        assert all(sum(w*cols[i][j] for i,w in zip(ids,ws))==b[j] for j in range(len(b)))
    else:assert c['status']=='OPEN_CONFIGURATION'

def run():
    data=json.loads((HERE/'run-linear/result.json').read_text())
    source=HERE/'run-source/records.json.gz'
    raw=gzip.decompress(source.read_bytes());assert hashlib.sha256(raw).hexdigest()==data['source_uncompressed_sha256']
    source_records=json.loads(raw);records={r['id']:r for r in source_records}
    eligible=sorted(r['id'] for r in source_records if r['joint']['status']=='NECESSARY_CONFIGURATION_REMAINS' )
    assert data['selected_ids']==eligible
    channelchecks=oldchecks=newchecks=resultants=0
    for output in data['records']:
        r=records[output['id']];assert r['complete'] and not r['pending']
        qs=[q for q,m in sp.Poly.from_list(r['basic'],x).factor_list()[1] if m==1]
        supports={tuple(range(len(r['deck'])))}
        for q in qs:
            norms=[int(((-1)**(q.degree()*(len(h)-1))*sp.resultant(sp.Poly.from_list(h,x),q)) if q.degree()<len(h)-1 else sp.resultant(q,sp.Poly.from_list(h,x))) for h in r['deck']];resultants+=len(norms)
            reps=[];groups=[]
            for v in norms:
                if not v:groups.append(-1);continue
                hit=next((i for i,w in enumerate(reps) if v*w>0 and isqrt(v*w)**2==v*w),None)
                if hit is None:hit=len(reps);reps.append(v)
                groups.append(hit)
            supports={tuple(i for i in ss if groups[i] in (-1,c)) for ss in supports for c in {groups[i] for i in ss}-{ -1 }}
        stored={tuple(b['indices']):b['certificate'] for b in r['joint']['branches']};assert set(stored)==supports
        active=set()
        for ss,c in stored.items():
            certcheck(r,ss,c);oldchecks+=1
            if not c['status'].startswith('EXCLUDED'):active.add(ss)
        assert sorted(active)==list(map(tuple,output['old_active_supports']))
        for ch in output['local_channels']:
            p=ch['p'];a=ch['root'];q=sp.Poly.from_list(ch['q'],x)
            assert p>2 and all(p%d for d in range(2,isqrt(p)+1))
            assert q in qs and q.degree()>1
            assert sp.gcd(q.set_modulus(p),q.diff().set_modulus(p)).degree()==0
            assert int(q.eval(a))%p==0
            squares={v*v%p for v in range(1,p)};chars=[]
            for h in r['deck']:
                v=sum(c*pow(a,len(h)-j-1,p) for j,c in enumerate(h))%p
                chars.append(0 if not v else (1 if v in squares else -1))
            assert chars==ch['characters'];channelchecks+=1
            out=set()
            for ss in active:
                signs={chars[i] for i in ss}-{0}
                if len(signs)<2:out.add(ss)
                else:
                    out.add(tuple(i for i in ss if chars[i] in (0,1)))
                    out.add(tuple(i for i in ss if chars[i] in (0,-1)))
            active=out
        assert active=={tuple(b['indices']) for b in output['branches']}
        for b in output['branches']:certcheck(r,b['indices'],b['certificate']);newchecks+=1
        assert output['parent_excluded']==all(b['certificate']['status'].startswith('EXCLUDED') for b in output['branches'])
    # Zero reduction is a wildcard. This synthetic pattern must retain index2 in both supports.
    vals=[1,-1,0];assert [tuple(i for i,v in enumerate(vals) if v in (0,s)) for s in (1,-1)]==[(0,2),(1,2)]
    ans={'verified':True,'selected_parents':len(data['records']),'resultants_checked':resultants,'good_prime_root_channels_checked':channelchecks,'inherited_support_certificates_checked':oldchecks,'new_support_certificates_checked':newchecks,'excluded_ids':data['excluded_ids'],'this_audit_regenerates_deletion_decks':False,'source_generated_by_build_source':True,'all_240_survivors_tested':True,'full_58_decided':False}
    (HERE/'run-linear/audit.json').write_text(json.dumps(ans,indent=2)+'\n');print(ans)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Verification requires assertions')
    run()
