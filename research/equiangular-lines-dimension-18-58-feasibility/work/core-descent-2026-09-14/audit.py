"""Independent Fraction inverse and full physical-signature verification.

Unlike descent.py, enumerate the 22 root signatures times all added signs,
not the independent-basis sign cube. Integer arithmetic is unbounded.
"""
from fractions import Fraction as F
from itertools import product
from math import lcm
from pathlib import Path
import json
HERE=Path(__file__).resolve().parent

def build(rec):
    n=8+len(rec['labels']);M=[[5 if i==j else 1 for j in range(n)] for i in range(n)]
    for i in range(1,5):
        for j in range(1,5):
            if i!=j:M[i][j]=-1
    for j,l in enumerate(rec['labels'],8):
        if l not in (-3,-2,-1,1,2,3):raise ValueError('bad label')
        minus={1,abs(l)+1}
        if l<0:minus=set(range(1,5))-minus
        for i in range(8):M[i][j]=M[j][i]=-1 if i in minus or i in (5,6) else 1
    for a,b in rec['edges']:M[a+8][b+8]=M[b+8][a+8]=-1
    return M

def basis(M):
    n=len(M);A=[[F(x) for x in row] for row in M];I=[]
    for k in range(n):
        t=A[k][k]
        if t<0:raise ValueError('non-PSD template')
        if not t:
            if any(A[k][j] for j in range(k+1,n)):raise ValueError('nonzero kernel row')
        else:
            I.append(k)
            for i in range(k+1,n):
                for j in range(i,n):A[j][i]=A[i][j]=A[i][j]-A[i][k]*A[k][j]/t
    return I

def inv(M):
    n=len(M);A=[[F(x) for x in r]+[F(i==j) for j in range(n)] for i,r in enumerate(M)]
    for k in range(n):
        j=next((i for i in range(k,n) if A[i][k]),None)
        if j is None:raise ValueError('singular basis')
        A[k],A[j]=A[j],A[k];v=A[k][k];A[k]=[x/v for x in A[k]]
        for i in range(n):
            if i!=k:
                v=A[i][k];A[i]=[x-v*y for x,y in zip(A[i],A[k])]
    return [r[n:] for r in A]

def root_signatures():
    c=(1,-2,-2,-2,-2,1,1,1)
    out=[(1,*h) for h in product((-1,1),repeat=7) if sum(a*b for a,b in zip(c,(1,*h)))==0]
    if len(out)!=22 or any(abs(h[0]-sum(h[1:5]))!=1 for h in out):raise ValueError('wrong root alphabet')
    return out

def check(rec):
    M=build(rec);N=len(M);I=basis(M);B=[[M[i][j] for j in I] for i in I];R=inv(B);den=lcm(*(x.denominator for row in R for x in row));C=[[int(x*den) for x in row] for row in R]
    J=rec['core'];s=[1]+[-M[J[0]][i] for i in J[1:]]
    if len(set(J))!=5 or any(s[a]*s[b]*M[J[a]][J[b]]!=-1 for a in range(5) for b in range(a)):raise ValueError('bad marked core')
    z=[0]*N
    for i,t in zip(J,s):z[i]=t
    fixed=[i for i in range(N) if abs(sum(M[i][j]*z[j] for j in range(N)))==3]
    if len(fixed)!=2:raise ValueError('wrong fixed count')
    rel=(1,-2,-2,-2,-2,1,1,1)
    if any(sum(M[i][j]*rel[j] for j in range(8)) for i in range(N)):raise ValueError('root dependence lost')
    raw=image=potential=valid=0;mins=[];outside=[]
    for root in root_signatures():
        for tail in product((-1,1),repeat=N-8):
            h=root+tail;raw+=1;b=[h[i] for i in I];y=[sum(b[j]*C[j][i] for j in range(len(I))) for i in range(len(I))]
            exc=abs(sum(a*t for a,t in zip(h,z)))==3
            if exc:potential+=1
            if any(sum(y[i]*M[I[i]][j] for i in range(len(I)))!=den*h[j] for j in range(N)):continue
            q=sum(x*t for x,t in zip(b,y))
            if q<=5*den:valid+=1;outside.append(h)
            if exc:
                image+=1;mins.append(F(q,den))
                if q<=5*den:raise ValueError('third exception not excluded')
    result={'id':rec['id'],'size':N,'rank':len(I),'physical_signatures':raw,'candidate_third_exception_signatures':potential,'third_exception_signatures_in_image':image,'minimum_image_projection_norm':str(min(mins)) if mins else None,'compatible_external_signatures':valid,'fixed_exception_indices':fixed}
    if rec['id']==0:
        # 4z = c0+x0+x1-3x2+2a2-2a3, verified as an actual vector relation.
        t=[0]*N;t[0]=t[5]=t[6]=1;t[7]=-3;t[10]=2;t[11]=-2
        if any(sum(M[i][j]*(4*z[j]-t[j]) for j in range(N)) for i in range(N)):raise ValueError('short identity is false')
        if any(abs(F(h[0]+h[5]+h[6]-3*h[7],4))>1 for h in root_signatures()):raise ValueError('short alphabet bound is false')
        result['short_vector_identity_verified']=True
    return result

def run(out):
    data=json.loads((HERE/'templates.json').read_text());rows=[check(r) for r in data['templates']]
    Path(out).write_text(json.dumps({'verified':True,'results':rows},indent=2)+'\n');return rows
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=HERE/'audit.json');a=p.parse_args();print(run(a.out))


def cover_rank(A,L):
    """Full ten-dimensional residual Bareiss check, independent of the
    inherited cover producer's ternary columns and 3x3 Schur-complement test.
    """
    n=len(A);M=[[6*int(i==j)-3*A[i][j]-sum(x*y for x,y in zip(L[i],L[j])) for j in range(n)] for i in range(n)]
    previous=1;r=0
    for k in range(n):
        p=M[k][k]
        if p<0:raise ValueError('non-PSD cover residual')
        if not p:
            if any(M[k][j] for j in range(k+1,n)):raise ValueError('nonzero residual kernel row')
            continue
        r+=1
        for i in range(k+1,n):
            for j in range(i,n):
                q,rem=divmod(p*M[i][j]-M[i][k]*M[k][j],previous)
                if rem:raise ValueError('nonexact residual Bareiss division')
                M[j][i]=M[i][j]=q
        previous=p
    return r
