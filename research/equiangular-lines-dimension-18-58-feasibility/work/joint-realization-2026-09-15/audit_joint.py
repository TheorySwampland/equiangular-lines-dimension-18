"""Independent integer/rational consumer for E2 and E3. No optimizer imported.

Residue characters use Euclidean resultants, not extension-field powering.
Physical moments use a companion matrix, not Newton's recurrence.
Diagonal operator values use resolvent series, not polynomial remainders.
PSD uses all principal minors, not the producer's congruence elimination.
"""
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations
from math import isqrt
import gzip,hashlib,json,time
import sympy as sp
HERE=Path(__file__).resolve().parent
x=sp.Symbol('x')
PRIMES=[3,5,7,11,13,17,19,23,29,31,37,41,43,47]
MATHEMATICAL_SOURCE_SHA='d4a338d139a907c89f194ad44fd20510f297ce59c33be3412e3c64c973e5e4be'

def need(v,msg):
    if not v:raise ValueError(msg)

def trim(v):
    v=list(v)
    while v and v[0]==0:v.pop(0)
    return v

def rem(f,g,p):
    a=trim([z%p for z in f]);g=trim([z%p for z in g]);need(bool(g),'zero divisor')
    while len(a)>=len(g):
        t=a[0]*pow(g[0],-1,p)%p
        for j in range(len(g)):a[j]=(a[j]-t*g[j])%p
        a=trim(a)
    return a

def resultant_mod(f,g,p):
    f=trim([z%p for z in f]);g=trim([z%p for z in g]);ans=1
    if not f or not g:return 0
    while len(g)>1:
        n,m=len(f)-1,len(g)-1
        if n<m:
            ans=ans*((-1)**(n*m))%p;f,g=g,f;continue
        r=rem(f,g,p)
        if not r:return 0
        k=len(r)-1;ans=ans*((-1)**(n*m))*pow(g[0],n-k,p)%p;f,g=g,r
    return ans*pow(g[0],len(f)-1,p)%p

def character(v,p):
    if v%p==0:return 0
    return 1 if v%p in {z*z%p for z in range(1,p)} else -1

def ordinary(rec,ss,c):
    need(len(ss)==len(set(ss)) and all(type(i)==int and 0<=i<len(rec['deck']) for i in ss),'invalid support')
    C=[rec['deck'][i] for i in ss];target=rec['target'];status=c['status']
    if status=='EXCLUDED_EMPTY_DECK':need(not C,'false empty support')
    elif status=='EXCLUDED_FARKAS':
        cols=[[1,*z[3:]] for z in C];b=[58,*target[3:]];v=c['vector']
        need(len(v)==len(b) and all(type(z)==int for z in v),'invalid ordinary dual')
        need(sum(a*b for a,b in zip(v,b))<0,'nonnegative ordinary target')
        need(all(sum(a*b for a,b in zip(v,z))>=0 for z in cols),'negative ordinary column')
    elif status=='RATIONAL_CONFIGURATION':
        ii=c['support'];ww=list(map(F,c['weights']))
        need(len(ii)==len(ww) and len(ii)==len(set(ii)) and all(type(i)==int and 0<=i<len(C) for i in ii) and all(w>=0 for w in ww),'invalid rational count support')
        need(all(sum(w*C[i][j] for i,w in zip(ii,ww))==target[j] for j in range(len(target))),'wrong full ordinary target')
    else:need(status=='OPEN_CONFIGURATION','unknown ordinary status')

def audit_extension(source,linear,out):
    selected=[r['id'] for r in linear['records'] if not r['parent_excluded']]
    need(out['selected_ids']==selected and [r['id'] for r in out['records']]==selected,'wrong E2 coverage')
    need(out['source_sha256']==linear['source_uncompressed_sha256'] and out['primes']==PRIMES,'wrong E2 source or scope')
    old={r['id']:r for r in linear['records']};channels=norms=certs=0
    for row in out['records']:
        rec=source[row['id']];active=set()
        for b in old[row['id']]['branches']:
            ordinary(rec,b['indices'],b['certificate'])
            if not b['certificate']['status'].startswith('EXCLUDED'):active.add(tuple(b['indices']))
        need(sorted(active)==list(map(tuple,row['initial_supports'])),'wrong starting E2 support')
        qs=[q for q,m in sp.Poly.from_list(rec['basic'],x).factor_list()[1] if m==1 and q.degree()>1]
        expected={(tuple(map(int,q.all_coeffs())),p) for q in qs for p in PRIMES if int(q.discriminant())%p}
        seen=set();expected_channels=[]
        for d in row['decompositions']:
            q=tuple(d['q']);p=d['p'];need((q,p) in expected and (q,p) not in seen,'invalid residue decomposition')
            seen.add((q,p));product=sp.Poly(1,x,modulus=p)
            for g in d['factors']:
                need(g[0]==1,'nonmonic residue factor');G=sp.Poly.from_list(g,x,modulus=p)
                need(G.is_irreducible,'residue factor not irreducible');product*=G
                if G.degree()>1:expected_channels.append((q,p,tuple(g)))
            need(product==sp.Poly.from_list(q,x,modulus=p),'incomplete residue factorization')
        need(seen==expected,'missing residue decomposition')
        need([(tuple(c['q']),c['p'],tuple(c['g'])) for c in row['channels']]==expected_channels,'missing or extra residue channel')
        for c in row['channels']:
            p=c['p'];g=c['g'];chars=[character(resultant_mod(g,h,p),p) for h in rec['deck']];norms+=len(chars)
            need(chars==c['characters'],'false residue character');channels+=1
            nxt=set()
            for ss in active:
                if len({chars[i] for i in ss}-{0})<2:nxt.add(ss)
                else:
                    for sign in (-1,1):nxt.add(tuple(i for i in ss if chars[i] in (0,sign)))
            active=nxt
        need(active=={tuple(b['indices']) for b in row['branches']},'incomplete final E2 support')
        for b in row['branches']:ordinary(rec,b['indices'],b['certificate']);certs+=1
        need(row['excluded']==all(b['certificate']['status'].startswith('EXCLUDED') for b in row['branches']),'false E2 parent conclusion')
    return {'parents':len(selected),'channels':channels,'field_norm_characters':norms,'support_certificates':certs,'excluded_ids':[r['id'] for r in out['records'] if r['excluded']]}

def det(M):
    a=[[F(v) for v in r] for r in M];v=F(1)
    for j in range(len(a)):
        z=next((i for i in range(j,len(a)) if a[i][j]),None)
        if z is None:return F(0)
        if z!=j:a[j],a[z]=a[z],a[j];v=-v
        c=a[j][j];v*=c
        for i in range(j+1,len(a)):
            t=a[i][j]/c
            for k in range(j+1,len(a)):a[i][k]-=t*a[j][k]
    return v

def psd(M):
    n=len(M)
    return all(det([[M[i][j] for j in ids] for i in ids])>=0 for k in range(1,n+1) for ids in combinations(range(n),k))

def physical_data(rec):
    P=sp.Poly.from_list(rec['basic'],x);d=P.degree();need(d==18,'wrong physical dimension')
    f=list(map(int,((sp.Poly(x+8,x))*P.sqf_part()).all_coeffs()));e=len(f)-1;degrees=[0]+list(range(2,e-1))
    A=[[int(i==j) for j in range(d)] for i in range(d)];trace=[]
    for k in range(2*(e-2)+2):
        trace.append(sum(A[i][i] for i in range(d)))
        A=[[(A[i-1][j] if i else 0)-rec['basic'][d-i]*A[-1][j] for j in range(d)] for i in range(d)]
    need(trace[:3]==[18,1,21],'wrong basic moments')
    Q=[[trace[i+j] for j in degrees] for i in degrees];t=[2*(trace[j+1]+8*trace[j]) for j in degrees]
    C=[[24*82*Q[i][j]+t[i]*t[j] for j in range(len(degrees))] for i in range(len(degrees))]
    G=[]
    for h in rec['deck']:
        a=[]
        for k in range(e):a.append((h[k] if k<len(h) else 0)-sum(f[j]*a[k-j] for j in range(1,k+1)))
        gs=[a[j+1]+8*a[j] for j in degrees];need(gs[0]==5,'wrong diagonal physical norm');G.append(gs)
    return degrees,C,G

def check_mixed_branch(rec,branch,cs,C,G):
    ss=branch['indices'];cert=branch['certificate'];b=[58,*rec['target'][3:]];q=len(b);state=branch['state']
    need(len(ss)==len(set(ss)) and all(0<=i<len(rec['deck']) for i in ss),'bad mixed support')
    n=len(C);need(all(len(v)==n and all(type(z)==int for z in v) for v in cs),'bad cut vector')
    rhs=[sum(v[i]*v[j]*C[i][j] for i in range(n) for j in range(n)) for v in cs]
    columns=[[1,*rec['deck'][i][3:],*[82*sum(v[j]*G[i][j] for j in range(n))**2 for v in cs]] for i in ss]
    target=b+rhs
    if state=='EXCLUDED':
        need(cert['status']=='EXCLUDED_FARKAS','missing mixed Farkas certificate');y=cert['vector']
        need(len(y)==len(target) and all(type(z)==int for z in y) and all(z>=0 for z in y[q:]),'negative inequality weight or malformed dual')
        need(sum(a*z for a,z in zip(y,target))<0,'nonnegative mixed target')
        need(all(sum(a*z for a,z in zip(y,col))>=0 for col in columns),'negative mixed column')
    elif state in ('PSD_RELAXATION_WITNESS','OPEN_CUT_BUDGET'):
        need(cert['status']=='RATIONAL_CONFIGURATION','bad primal status');ordinary(rec,ss,cert)
        ii=cert['support'];ws=list(map(F,cert['weights']))
        need(all(sum(w*columns[i][j] for i,w in zip(ii,ws))<=target[j] for j in range(q,len(target))),'primal violates a cut')
        M=[[F(v) for v in r] for r in C]
        for i,w in zip(ii,ws):
            g=G[ss[i]]
            for a in range(n):
                for z in range(n):M[a][z]-=82*w*g[a]*g[z]
        if state=='PSD_RELAXATION_WITNESS':need(psd(M),'false PSD witness')
        else:need(not psd(M),'incorrect cutoff diagnostic')
    else:
        need(state=='OPEN_PROPOSAL' and cert['status']=='OPEN_NUMERICAL_PROPOSAL','unrecognized OPEN status')
    return len(columns),len(cs)

def audit_mixed(source,extension,out):
    expected=[r['id'] for r in extension['records'] if not r['excluded']]
    need([r['id'] for r in out['records']]==expected,'incomplete mixed parent coverage')
    previous={r['id']:r for r in extension['records']};columns=0;directions=0;states={}
    for row in out['records']:
        r=source[row['id']];degrees,C,G=physical_data(r);need(row['degrees']==degrees,'wrong mixed basis')
        supports={tuple(b['indices']) for b in previous[r['id']]['branches'] if not b['certificate']['status'].startswith('EXCLUDED')}
        need(supports=={tuple(b['indices']) for b in row['branches']} and len(supports)==len(row['branches']),'missing mixed support')
        for b in row['branches']:
            k=b['cuts_used'];need(0<=k<=len(row['cut_vectors']),'invalid cut prefix')
            a,c=check_mixed_branch(r,b,row['cut_vectors'][:k],C,G);columns+=a;directions+=c;states[b['state']]=states.get(b['state'],0)+1
        need(row['parent_excluded']==(bool(row['branches']) and all(b['state']=='EXCLUDED' for b in row['branches'])),'false mixed conclusion')
    return {'parents':len(expected),'support_states':states,'type_columns_checked':columns,'direction_uses':directions,'excluded_ids':[r['id'] for r in out['records'] if r['parent_excluded']]}

def main():
    start=time.monotonic();raw=gzip.decompress((HERE/'run-source/records.json.gz').read_bytes());mathematical=json.dumps([{k:r[k] for k in ['id','basic','deck','target']} for r in json.loads(raw)],separators=(',',':')).encode();need(hashlib.sha256(mathematical).hexdigest()==MATHEMATICAL_SOURCE_SHA,'wrong mathematical source')
    source={r['id']:r for r in json.loads(raw)};linear=json.loads((HERE/'run-linear/result.json').read_text());extension=json.loads((HERE/'run-extension/result.json').read_text());mixed=json.loads((HERE/'run-mixed/result.json').read_text())
    a=audit_extension(source,linear,extension);print('E2',a,flush=True)
    b=audit_mixed(source,extension,mixed);print('E3',b,flush=True)
    ans={'verified':True,'extension':a,'mixed':b,'seconds':time.monotonic()-start,'optimizer_used':False}
    (HERE/'joint-audit.json').write_text(json.dumps(ans,indent=2)+'\n')
if __name__=='__main__':main()
