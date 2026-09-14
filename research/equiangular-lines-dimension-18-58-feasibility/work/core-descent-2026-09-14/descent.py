"""Certificate derivation for small marked cosine-1/5 templates.

The theorem concerns actual Gram matrices in arbitrary dimension. No finite
signature list is described as a complete line configuration.
"""
from __future__ import annotations
import itertools,json,hashlib
from pathlib import Path
import sympy as sp
HERE=Path(__file__).resolve().parent

def root():
    return sp.Matrix(8,8,lambda i,j:5 if i==j else -1 if 1<=i<=4 and 1<=j<=4 else 1)

def column(label):
    if label not in (-3,-2,-1,1,2,3):raise ValueError('invalid signed label')
    b=[-1,1,1,1];b[abs(label)]=-1
    if label<0:b=[-x for x in b]
    return [1,*b,-1,-1,1]

def gram(rec):
    labels=rec['labels'];n=len(labels);K=sp.ones(8+n);K[:8,:8]=root()
    for i in range(8+n):K[i,i]=5
    for i,a in enumerate(labels):
        h=column(a)
        for j in range(8):K[j,8+i]=K[8+i,j]=h[j]
    edges={tuple(x) for x in rec['edges']}
    if len(edges)!=len(rec['edges']) or any(not 0<=a<b<n for a,b in edges):raise ValueError('invalid simple graph')
    for a,b in edges:K[8+a,8+b]=K[8+b,8+a]=-1
    return K

def derive(rec):
    K=gram(rec);N=len(K.col(0));I=list(K.rref()[1]);B=K.extract(I,I);R=B.inv()
    if any(B[:j,:j].det()<=0 for j in range(1,len(I)+1)):raise ValueError('basis is not positive definite')
    if K[:,I]*R*K[I,:]!=K:raise ValueError('core is not the represented PSD Gram')
    J=rec['core'];s=[1]+[-int(K[J[0],j]) for j in J[1:]]
    if len(J)!=5 or len(set(J))!=5 or any(s[i]*s[j]*K[J[i],J[j]]!=-1 for i in range(5) for j in range(i)):
        raise ValueError('not a negative five-core')
    z=sp.zeros(N,1)
    for j,a in zip(J,s):z[j]=a
    fixed=[i for i,a in enumerate(K*z) if abs(a)==3]
    if len(fixed)!=2:raise ValueError('fixed exception count is not two')
    D=sp.ilcm(*(a.q for a in R));C=[[int(a*D) for a in row] for row in R.tolist()];D=int(D)
    KI=[[int(K[i,j]) for j in range(N)] for i in I]
    Z=[int(x) for x in z];count=0;valid=0;impossible=0
    for tail in itertools.product((-1,1),repeat=len(I)-1):
        b=(1,*tail);y=[sum(b[j]*C[j][i] for j in range(len(I))) for i in range(len(I))]
        q=sum(a*c for a,c in zip(y,b))
        if q>5*D:continue
        h=[sum(y[i]*KI[i][j] for i in range(len(I))) for j in range(N)]
        if any(abs(a)!=D for a in h):continue
        count+=1
        if abs(h[0]-sum(h[1:5]))!=D:raise ValueError('root relation did not force a main signature')
        valid+=1
        if abs(sum(a*b for a,b in zip(h,Z)))==3*D:impossible+=1
    if impossible:raise ValueError('a potential third exception remains')
    return {'id':rec['id'],'size':N,'rank':len(I),'basis':I,'inverse_denominator':D,'raw_basis_signatures':2**(len(I)-1),'compatible_external_signatures':valid,'fixed_exception_indices':fixed,'negative_core':J,'negative_core_signs':s,'third_exception_signatures':impossible,'gram':[[int(a) for a in row] for row in K.tolist()]}

def run(out):
    data=json.loads((HERE/'templates.json').read_text());result=[derive(r) for r in data['templates']]
    Path(out).write_text(json.dumps({'scope':data['scope'],'results':result},indent=2)+'\n')
    return result
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=HERE/'derived.json');a=p.parse_args();r=run(a.out);print([(x['id'],x['rank'],x['compatible_external_signatures']) for x in r])
