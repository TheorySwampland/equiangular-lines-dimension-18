"""Independent arithmetic audit of the projection sieve.
No discovery row-reduction/min-plus routine is imported. Rejected profiles use
plain unbounded-integer dynamic programming; retained profiles have explicit
scalar histograms. Neither kind of scalar evidence asserts realizability.
"""
from pathlib import Path
from itertools import product,combinations
from math import comb,isqrt,gcd
from collections import Counter
import gzip,hashlib,json,random,time
import numpy as np
import sympy as sp
X=sp.Symbol('x');N=58
CATALOG_SHA='d4d6ff3565f300616834bf1cb5ad5b61721d9309141e4abef80040923dda5fa7'

def square_class(k):
    for d in range(1,k+1):
        q,r=divmod(k,d)
        if r==0 and isqrt(q)**2==q and all(d%(p*p) for p in range(2,isqrt(d)+1)):return d
    raise AssertionError

def prime_list(n):
    out=[];p=2
    while p*p<=n:
        if n%p==0:
            if p>2:out.append(p)
            while n%p==0:n//=p
        p+=1
    if n>2:out.append(n)
    return out

def residues(a,m):
    out=set();f=[comb(m-1,i)*(-a)**(m-1-i)%4 for i in range(m)] # ascending
    for bits in product((0,1),repeat=8):
        v=list(bits)+[1];q=[0]*19
        for i in range(9):
            for j in range(9):q[i+j+2]+=2*v[i]*v[j];q[i+j+1]-=v[i]*v[j]
        q=[x%4 for x in q];quot=[0]*(20-m)
        for i in range(18,m-2,-1):
            b=q[i];at=i-(m-1);quot[at]=b
            for j,c in enumerate(f):q[at+j]=(q[at+j]-b*c)%4
        if not any(q):out.add(sum(c*a**i for i,c in enumerate(quot))%4)
    return sorted(out)

def product_values(d,k,allowed,modulus,one):
    out=[]
    for x in range(-5*d,5*d+1):
        if any(x*x<=k*l and (not one or x*x==k*l) and (d-x)**2<=(5*d-k)*(5*d-l) and (x*x-k*l)%modulus==0 for l in allowed):out.append(x)
    return out

def rejected_row(xs,A,B):
    if not xs:return True
    lo,hi=min(xs),max(xs)
    if not 57*lo<=A<=57*hi:return True
    g=0
    for x in xs:g=gcd(g,x-lo)
    if g and (A-57*lo)%g:return True
    if B<0:return True
    if B>(lo+hi)*A-57*lo*hi:return True
    u=max(x for x in xs if 57*x<=A);v=min(x for x in xs if 57*x>=A)
    # Direct check that the chosen quadratic is nonnegative at EVERY allowed x.
    assert all((x-u)*(x-v)>=0 for x in xs)
    return B-(u+v)*A+57*u*v<0

def independent_minimum(vals,d,m,mu):
    T=d*m*mu;mid=[k for k in vals if k!=0 and k!=5*d];dp=[{0:0}]
    for c in range(1,59):
        row={}
        for s,b in dp[-1].items():
            for k in mid:
                if s+k<=T:
                    v=b+k*k
                    if v<row.get(s+k,10**50):row[s+k]=v
        dp.append(row)
    candidates=[]
    b0=min(58,24*(18-m)//(7+m));b5=min(58,24*m//(25-m))
    for n0 in (range(b0+1) if 0 in vals else (0,)):
        for n5 in (range(b5+1) if 5*d in vals else (0,)):
            c=58-n0-n5;s=T-5*d*n5
            if 0<=c<=58 and s in dp[c]:candidates.append(dp[c][s]+n5*(5*d)**2)
    return min(candidates) if candidates else None

def check_hist(hist,vals,d,m,mu,bound):
    if hist is None:return False
    if any(k not in vals or not isinstance(n,int) or n<0 for k,n in hist):raise ValueError('Bad histogram')
    if len({k for k,n in hist})!=len(hist):raise ValueError('Duplicate length')
    assert sum(n for k,n in hist)==58 and sum(k*n for k,n in hist)==d*mu*m
    assert sum(n for k,n in hist if k==0)<=24*(18-m)//(7+m)
    assert sum(n for k,n in hist if k==5*d)<=24*m//(25-m)
    return 82*sum(k*k*n for k,n in hist)<=bound

def check_certificate(row):
    a,m,R=row['a'],row['multiplicity'],row['cofactor_value'];d=abs(R);mu=2*(a+8)
    allowed_res=residues(a,m);assert allowed_res==row['residue_mod4']
    ps=[p for p in prime_list(d) if mu%p];qr={p:{i*i%p for i in range(1,p)} for p in ps}
    expected={tuple((p,e) for p,e in choices) for choices in product(*[[(p,1),(p,next(x for x in range(1,p) if x not in qr[p]))] for p in ps])}
    assert {tuple(map(tuple,b['prime_choices'])) for b in row['branches']}==expected and len(row['branches'])==len(expected)
    cuts=0;has_hist=False;count_audits=0;bound=24*m*d*d*82+(d*mu*m)**2
    assert bound==row['bound_numerator_over_82'] and d*mu*m==row['integer_length_sum']
    for b in row['branches']:
        choices=b['prime_choices'];mod=4
        for p,e in choices:mod*=p
        initial={k for k in range(5*d+1) if ((1 if R>0 else -1)*k)%4 in allowed_res and all(k%p==0 or k*pow(e,-1,p)%p in qr[p] for p,e in choices)}
        proved=set()
        for step in b['row_type_exclusions']:
            k=step['k'];before=set(step['allowed_before'])
            assert before<=initial and initial-before<=proved and k in before and k not in proved
            xs=product_values(d,k,before,mod,m==1)
            assert xs==step['products'] and step['row_sum']==(mu-5)*k and step['row_square_sum']==mu*d*k-k*k
            if not rejected_row(xs,(mu-5)*k,mu*d*k-k*k):raise ValueError('Unjustified row deletion')
            proved.add(k);cuts+=1
        allowed=sorted(initial-proved);assert allowed==b['allowed_after_row_cuts']
        cs=sorted({square_class(k) for k in allowed if k}) if m==1 else [None]
        assert [c['square_class'] for c in b['classes']]==cs
        for c in b['classes']:
            vals=[k for k in allowed if k==0 or m!=1 or square_class(k)==c['square_class']]
            valid=check_hist(c['scalar_histogram'],vals,d,m,mu,bound);has_hist|=valid
            if row['excluded']:
                got=independent_minimum(vals,d,m,mu);count_audits+=1
                assert got==c['minimum_square_sum'] and (got is None or 82*got>bound)
    assert bool(row['excluded'])== (not has_hist)
    return cuts,count_audits

def catalog_map(A,certs):
    keys={(r['a'],r['multiplicity'],r['cofactor_value']):r['excluded'] for r in certs};freq=Counter();rejected=np.zeros(len(A),bool);terminal=np.zeros(len(A),bool)
    n=A.shape[1]-1
    for a in range(-4,5):
        # Different decoder: all Taylor coefficients at a by binomial expansion.
        coeff=np.array([[comb(n-i,k)*a**(n-i-k) if n-i>=k else 0 for k in range(n+1)] for i in range(n+1)],dtype=np.int64)
        mx=[int(v) for v in np.max(abs(A),axis=0)]
        assert all(sum(mx[i]*abs(int(coeff[i,k])) for i in range(n+1))<2**62 for k in range(n+1))
        T=A@coeff;m=np.argmax(T!=0,axis=1)
        for i in np.flatnonzero(m):
            k=(a,int(m[i]),int(T[i,m[i]]))
            if abs(k[2])<=32:
                if k not in keys:raise ValueError('Missing in-scope spectral profile')
                freq[k]+=1;rejected[i]|=keys[k]
            if k==(1,3,1):terminal[i]=True
    assert freq==Counter({(r['a'],r['multiplicity'],r['cofactor_value']):r['spectra_with_profile'] for r in certs})
    return rejected,terminal

def rank_mod(A,p):
    a=[[int(v)%p for v in row] for row in A];r=0
    for j in range(len(a[0])):
        k=next((i for i in range(r,len(a)) if a[i][j]),None)
        if k is None:continue
        a[r],a[k]=a[k],a[r];v=pow(a[r][j],-1,p);a[r]=[v*x%p for x in a[r]]
        for i in range(r+1,len(a)):
            v=a[i][j];a[i]=[(x-v*y)%p for x,y in zip(a[i],a[r])]
        r+=1
    return r

def matrix_controls():
    rng=random.Random(58180914);odd=0;projection=0;prime_checks=0
    for n,num in [(1,1),(3,8),(5,32),(7,32),(9,16)]:
        possibilities=set()
        for bits in product((0,1),repeat=(n-1)//2):
            q=sp.Poly.from_list([1]+list(bits),X)
            possibilities.add(tuple(int(c)%4 for c in sp.Poly((2*X-(-1)**((n-1)//2))*q.as_expr()**2,X).all_coeffs()))
        for k in range(num):
            S=sp.zeros(n)
            for b,(i,j) in enumerate(combinations(range(n),2)):
                S[i,j]=S[j,i]=1-2*((k>>b)&1) if n==3 else rng.choice((-1,1))
            co=sp.Poly(2*((S-11*sp.eye(n))/2).charpoly(X).as_expr(),X).all_coeffs();assert all(c.q==1 for c in co)
            assert tuple(int(c)%4 for c in co) in possibilities;odd+=1
    matrices=[]
    for n in (2,4,6,8,12):matrices.append(4*sp.eye(n)+sp.ones(n))
    for n in (4,6):
        for k in range(16):
            G=sp.eye(n)*5
            for i,j in combinations(range(n),2):G[i,j]=G[j,i]=rng.choice((-1,1))
            matrices.append(G)
    for G in matrices:
        n=G.rows;p=sp.Poly(G.charpoly(X).as_expr(),X);r=n
        while p.eval(0)==0:p=sp.exquo(p,sp.Poly(X,X));r-=1
        P=sp.Poly(sp.expand(p.as_expr().subs(X,2*(X+8))/2**r),X);assert all(c.q==1 for c in P.all_coeffs())
        for f,m in P.factor_list()[1]:
            if f.degree()!=1:continue
            a=-f.nth(0);mu=2*(a+8)
            if mu<=0:continue
            R=sp.exquo(P,f**m);d=abs(int(R.eval(a)));U=sp.exquo(sp.Poly(G.charpoly(X).as_expr(),X),sp.Poly((X-mu)**m,X));B=sp.zeros(n)
            for c in U.all_coeffs():B=B*G+c*sp.eye(n)
            K=mu*B/U.eval(mu);H=d*K;assert all(v.q==1 for v in H);projection+=1
            assert K*K==mu*K and G*K==mu*K
            for i in range(n):
                ki=H[i,i];assert 0<=ki<=5*d
                vals=[G[i,j]*H[i,j] for j in range(n) if j!=i]
                assert sum(vals)==(mu-5)*ki and sum(v*v for v in vals)==mu*d*ki-ki*ki
                for j in range(i):
                    x=G[i,j]*H[i,j];kj=H[j,j]
                    assert (x*x-ki*kj)%4==0 and x*x<=ki*kj and (d-x)**2<=(5*d-ki)*(5*d-kj)
            for q in prime_list(d):
                if mu%q:assert rank_mod(H.tolist(),q)<=1;prime_checks+=1
    return {'odd_seidel_mod4':odd,'actual_projection_controls':projection,'odd_prime_rank_controls':prime_checks}

def run(catalog,evidence,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);start=time.monotonic();raw=gzip.decompress(Path(catalog).read_bytes());assert hashlib.sha256(raw).hexdigest()==CATALOG_SHA
    A=np.array(json.loads(raw),dtype=np.int64);assert A.shape==(464205,19)
    rows=json.loads((Path(evidence)/'profile-certificates.json').read_text());keys=[(r['a'],r['multiplicity'],r['cofactor_value']) for r in rows];assert len(set(keys))==len(keys)
    cuts=counts=0
    for i,r in enumerate(rows):
        c,d=check_certificate(r);cuts+=c;counts+=d
        if (i+1)%200==0:print('AUDIT PROFILE',i+1,flush=True)
    rejected,terminal=catalog_map(A,rows);sur=json.loads((Path(evidence)/'survivor-ids.json').read_text());assert sur==np.flatnonzero(~rejected).tolist()
    combined=rejected|terminal;ids=np.flatnonzero(~combined).tolist();(out/'survivor-ids.json').write_text(json.dumps(ids,separators=(',',':'))+'\n')
    checks=matrix_controls();ans={'input_count':len(A),'profile_count':len(rows),'rejected_profiles':sum(r['excluded'] for r in rows),'row_type_deletions_checked':cuts,'independent_count_dp_branches':counts,'projection_sieve_rejected':int(rejected.sum()),'unit_terminal_profile_total':int(terminal.sum()),'unit_terminal_net_addition':int((terminal&~rejected).sum()),'combined_rejected':int(combined.sum()),'remaining':len(ids),'survivor_ids_sha256':hashlib.sha256(json.dumps(ids,separators=(',',':')).encode()).hexdigest(),'matrix_controls':checks,'seconds':time.monotonic()-start}
    (out/'verification.json').write_text(json.dumps(ans,indent=2)+'\n');print('INDEPENDENT SIEVE PASS',ans,flush=True);return ans
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser();a.add_argument('catalog',type=Path);a.add_argument('evidence',type=Path);a.add_argument('out',type=Path);v=a.parse_args();run(v.catalog,v.evidence,v.out)
