"""Regenerate the fixed 240 parent decks and all norm-support certificates.
The parent list is a fixed experiment domain, not the full 58-line spectrum.
"""
from pathlib import Path
from fractions import Fraction as F
from math import lcm,gcd
from functools import reduce
import gzip,json,time,sys,hashlib
import sympy as sp
HERE=Path(__file__).resolve().parent
import deletion,norm_support as joint
from deletion import X
COUNTS={'span':0,'LP':0}

def config(rec):
    ss=rec['deck'];b=[58,*rec['target'][3:]];cols=[[1,*h[3:]] for h in ss];d=len(b)
    if not cols:return {'status':'EXCLUDED_EMPTY_DECK'}
    # A row relation separating b from the column span is already a Farkas ray.
    A=[[F(c[i]) for c in cols]+[F(b[i])]+[F(i==j) for j in range(d)] for i in range(d)];rank=0
    for j in range(len(cols)):
        z=next((i for i in range(rank,d) if A[i][j]),None)
        if z is None:continue
        A[z],A[rank]=A[rank],A[z];v=A[rank][j];A[rank]=[x/v for x in A[rank]]
        for i in range(d):
            if i!=rank and A[i][j]:
                v=A[i][j];A[i]=[x-v*y for x,y in zip(A[i],A[rank])]
        rank+=1
        if rank==d:break
    for row in A[rank:]:
        if row[len(cols)]:
            sign=-1 if row[len(cols)]>0 else 1;y=[sign*x for x in row[len(cols)+1:]];D=lcm(*(x.denominator for x in y));v=[int(x*D) for x in y];g=reduce(gcd,map(abs,v));v=[x//g for x in v]
            if any(sum(a*z for a,z in zip(v,c)) for c in cols) or sum(a*z for a,z in zip(v,b))>=0:raise ValueError('Bad span separator')
            COUNTS['span']+=1;return {'status':'EXCLUDED_FARKAS','vector':v}
    COUNTS['LP']+=1;return deletion.configuration(rec)

def run():
    st=time.monotonic();seed=(HERE/'input/parents.json').read_bytes();
    if hashlib.sha256(seed).hexdigest()!='9ac6b45f0b2f80fd271aa5a195922a75f7dcf72f7f1360deb7b4bd3ac7c1c320':raise ValueError('Unreviewed parent selection')
    parents=json.loads(seed);out=HERE/'run-source';out.mkdir(exist_ok=True)
    joint.configuration=config;records=[]
    for ent in parents:
        P=sp.Poly.from_list(ent['basic'],X)
        r=deletion.enumerate_deck(P*sp.Poly(X+8,X)**40,early_mod4=True,budget=1000000,seconds=60)
        if not r['complete'] or r['pending']:raise ValueError(('OPEN source deck',ent['id']))
        r.update(ent);r['configuration']=config(r);r['joint']=joint.joint_configuration(r,r['basic'])
        if r['joint']['status']!='NECESSARY_CONFIGURATION_REMAINS':raise ValueError(('Source survivor state changed; investigate before continuing',r['id']))
        r.pop('seconds',None);records.append(r)
        if len(records)%20==0:print('BUILT',len(records),'seconds',time.monotonic()-st,COUNTS,flush=True)
    raw=json.dumps(records,separators=(',',':')).encode();(out/'records.json.gz').write_bytes(gzip.compress(raw,mtime=0))
    result={'parents':len(records),'decks':sum(len(r['deck']) for r in records),'source_sha256':hashlib.sha256(raw).hexdigest(),'support_certificates':sum(len(r['joint']['branches']) for r in records),'discovery':COUNTS,'seconds':time.monotonic()-st}
    (out/'summary.json').write_text(json.dumps(result,indent=2)+'\n');print(result,flush=True)
if __name__=='__main__':run()
