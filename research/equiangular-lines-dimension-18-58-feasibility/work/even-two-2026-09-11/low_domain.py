"""Complete degree<=4 factor subdomain for P=t^8 R, |R(0)|=2.

Unlike an archived full list, this generates the only possible factor norms
1 and 2 from exact coefficient bounds. The result counts a *basic moment
subdomain*, not matrices and not additional exclusions beyond all old rules.
"""
from fractions import Fraction as F
from itertools import product
from math import isqrt
from collections import Counter
from pathlib import Path
import hashlib,json

def det(A):
    A=[list(map(int,row)) for row in A];n=len(A);sgn=1;last=1
    for k in range(n-1):
        q=next((j for j in range(k,n) if A[j][k]),None)
        if q is None:return 0
        if q!=k:A[k],A[q]=A[q],A[k];sgn=-sgn
        pivot=A[k][k]
        for i in range(k+1,n):
            for j in range(k+1,n):
                v=A[i][j]*pivot-A[i][k]*A[k][j]
                assert v%last==0;A[i][j]=v//last
            A[i][k]=0
        last=pivot
    return sgn*A[-1][-1] if n else 1

def newton(p,K):
    n=len(p)-1;m=[n]
    for k in range(1,K+1):m.append(-sum(p[j]*(j if j==k else m[k-j]) for j in range(1,min(n,k)+1)))
    return m

def value(p,x):
    out=0
    for a in p:out=out*x+a
    return out

def irreducible(p,Q):
    n=len(p)-1;c=p[-1]
    if n==1:return True
    if any(value(p,a)==0 for a in (-2,-1,1,2) if c%a==0):return False
    if n<=3:return True
    # Any proper quadratic factors have real roots; each trace^2 <=2Q.
    a,b,cc,e=p[1:]
    for v in (-2,-1,1,2):
        if e%v:continue
        w=e//v
        for u in range(-isqrt(2*Q),isqrt(2*Q)+1):
            if u*(a-u)+v+w==b and u*w+(a-u)*v==cc:return False
    return True

def factor_library():
    out=[];boxes=Counter();real=Counter()
    for c in (-2,-1,1,2):out.append(([1,c],1,-c,c*c))
    for n in (2,3,4):
        for Q in range(1,22):
            for a in range(-isqrt(n*Q-1),isqrt(n*Q-1)+1):
                if (a*a-Q)%2:continue
                b=(a*a-Q)//2
                tails=[()] if n==2 else [(c,) for c in (-2,-1,1,2)] if n==3 else product(range(-isqrt(Q**3//4),isqrt(Q**3//4)+1),(-2,-1,1,2))
                for tail in tails:
                    p=[1,a,b]+list(tail)
                    if abs(p[-1]) not in (1,2):continue
                    boxes[n]+=1
                    moments=newton(p,2*n-2);H=[[moments[i+j] for j in range(n)] for i in range(n)]
                    if not all(det([r[:k] for r in H[:k]])>0 for k in range(1,n+1)):continue
                    real[n]+=1
                    if irreducible(p,Q):out.append((p,n,-a,Q))
    out.sort(key=lambda row:(row[1],row[3],row[2],row[0]))
    assert len(out)==len({tuple(row[0]) for row in out})
    return out,dict(boxes),dict(real)

def count_domain(fs):
    dp={(0,0,0,1):1}
    for p,d,t,q in fs:
        nxt=dict(dp)
        for (D,T,Q,C),n in dp.items():
            cc=C
            for k in range(1,(10-D)//d+1):
                dd=D+k*d;tt=T+k*t;qq=Q+k*q;cc*=p[-1]
                if qq>21 or abs(cc)>2:break
                if (1-tt)**2>(10-dd)*(21-qq):continue
                key=(dd,tt,qq,cc);nxt[key]=nxt.get(key,0)+n
        dp=nxt
    return {c:dp.get((10,1,21,c),0) for c in (-2,2)}

def run(write=False):
    fs,boxes,real=factor_library();counts=count_domain(fs)
    raw=json.dumps(fs,separators=(',',':')).encode()
    result={'verified':True,'scope':'Complete basic-moment subdomain P=t^8 R, deg R=10, tr R=1, tr2 R=21, abs R(0)=2, all irreducible degrees<=4; not whole remaining Seidel domain',
      'factor_count_by_degree':dict(Counter(r[1] for r in fs)), 'coefficient_boxes':boxes,'simple_real_polynomials':real,
      'factor_library_sha256':hashlib.sha256(raw).hexdigest(),'cofactor_constant_counts':counts,'total_excluded_by_new_theorem':sum(counts.values()),
      'prior_filter_overlap_not_fully_audited':True,'factor_library':fs}
    if write:Path(__file__).with_name('low-domain.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n')
    return result
if __name__=='__main__':
    import time
    t=__import__('time').monotonic();r=run(True);print({k:v for k,v in r.items() if k!='factor_library'});print('seconds',time.monotonic()-t)
