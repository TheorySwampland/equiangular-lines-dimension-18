"""Exact verification of a finite rooted-moment feasibility certificate.

This does not certify a line configuration; it certifies inability of this
explicit finite relaxation to exclude N. Uses exact Fraction arithmetic.
"""
import argparse,json,time,hashlib
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import numpy as np
import sympy as sp
from local_moment_probe import classes,matrix,edges,encode,append,harmonic

def psd_ldl(A):
    B=[r[:] for r in A];n=len(B);piv=[]
    for k in range(n):
        q=B[k][k]
        if q<0:return False,{'negative_pivot':k,'pivot':str(q)}
        if not q:
            if any(B[k][j] for j in range(k+1,n)):return False,{'zero_pivot_nonzero_row':k}
        else:
            piv.append(q)
            for i in range(k+1,n):
                for j in range(i,n):
                    B[j][i]=B[i][j]=B[i][j]-B[k][i]*B[k][j]/q
    return True,{'rank':len(piv),'pivot_signs':'all strictly positive; zero-pivot rows verified zero'}

def rationalize(js,denominator):
    order=js['order'];cs={m:classes(m) for m in range(1,order+1)}
    ids={};ys=[]
    for m,c in cs.items():
        for i,r in enumerate(c['reps']):ids[m,i]=len(ys);ys.append(js['density_relative_uniform'][str(m)][i])
    n=len(ys);rows=[]
    def idx(m,mask):return ids[m,int(cs[m]['ids'][mask])]
    for m,c in cs.items():
        row=[F(0)]*(n+1)
        for i,count in enumerate(c['sizes']):row[ids[m,i]]=F(count,1<<len(edges(m)))
        row[-1]=1;rows.append(row)
        if m<order:
            for r in c['reps']:
                row=[F(0)]*(n+1);row[idx(m,r)]=F(1,1<<len(edges(m)));S=matrix(m,r)
                for mask in range(1<<(m-1)):
                    u=np.array([1]+[1-2*((mask>>(j-1))&1) for j in range(1,m)])
                    row[idx(m+1,encode(append(S,u)))]-=F(1,1<<len(edges(m+1)))
                rows.append(row)
    for i,x in enumerate(ys):
        if abs(x)<1e-9:
            row=[F(0)]*(n+1);row[i]=1;rows.append(row)
    R,pivots=sp.Matrix(rows).rref();assert n not in pivots
    x=[F(round(y*denominator),denominator) for y in ys]
    for row,p in enumerate(pivots):x[p]=F(R[row,n])-sum(F(R[row,j])*x[j] for j in range(n) if j not in pivots)
    assert all(y>=0 for y in x)
    assert all(sum(r[i]*x[i] for i in range(n))==r[-1] for r in rows)
    return cs,{m:[x[ids[m,i]] for i in range(len(c['reps']))] for m,c in cs.items()},len(rows),len(pivots)

def verify(cs,values,N,dim,degree):
    started=time.monotonic();order=max(cs);assert all(v>=0 for row in values.values() for v in row);blocks=[];integer_count=0;integer_min=None;population_groups=0
    def density(m,S):return values[m][int(cs[m]['ids'][encode(S)])]/(1<<len(edges(m)))
    def densmask(m,mask):return values[m][int(cs[m]['ids'][mask])]/(1<<len(edges(m)))
    # Verify all normalizations and consistency independently of floating model.
    for m,cl in cs.items():
        assert sum(F(s,1<<len(edges(m)))*v for s,v in zip(cl['sizes'],values[m]))==1
        for r in cl['reps']:
            S=matrix(m,r);G=sp.eye(m)+sp.Matrix(S)/5
            valid,_=psd_ldl([[F(z) for z in row] for row in G.tolist()])
            if not valid:assert densmask(m,r)==0
            if m<order:
                total=F(0)
                for mask in range(1<<(m-1)):
                    u=np.array([1]+[1-2*((mask>>(j-1))&1) for j in range(1,m)])
                    total+=density(m+1,append(S,u))
                assert total==densmask(m,r)
    for k in range(2,degree+1,2):
        v=F(1)+(N-1)*harmonic(dim,k,F(1,5),F(1),F(1));assert v>=0
        blocks.append({'anchor':0,'degree':k,'value':str(v),'rank':int(bool(v))})
    for m in range(1,order-1):
        for rid,r in enumerate(cs[m]['reps']):
            mass=densmask(m,r)
            if not mass:continue
            S=matrix(m,r);G=sp.eye(m)+sp.Matrix(S)/5;inv=G.inv();us=[];norms=[];mus=[]
            for mask in range(1<<(m-1)):
                u=np.array([1]+[1-2*((mask>>(j-1))&1) for j in range(1,m)])
                U=sp.Matrix(u)/5;a=F(1)-F((U.T*inv*U)[0])
                if a<0:
                    assert density(m+1,append(S,u))==0;continue
                us.append(u);norms.append(a);mus.append(density(m+1,append(S,u)))
            d=len(us);pair={};c=N-m
            for i,u in enumerate(us):
                for j,v in enumerate(us):
                    proj=F(((sp.Matrix(u)/5).T*inv*(sp.Matrix(v)/5))[0])
                    pair[i,j]=[(density(m+2,append(S,u,v,s)),F(s,5)-proj) for s in (1,-1)]
            for k in range(degree+1):
                aug=int(k==0);B=[[F(0) for _ in range(d+aug)] for _ in range(d+aug)]
                if aug:
                    B[0][0]=mass
                    for i in range(d):B[0][i+1]=B[i+1][0]=mus[i]
                for i in range(d):
                    B[i+aug][i+aug]+=mus[i]*norms[i]**k/c
                    for j in range(d):
                        B[i+aug][j+aug]+=F(c-1,c)*sum(p*harmonic(dim-m,k,t,norms[i],norms[j]) for p,t in pair[i,j])
                ok,detail=psd_ldl(B)
                if not ok:raise AssertionError((m,rid,k,detail))
                blocks.append({'anchor':m,'type':rid,'degree':k,'size':len(B),**detail})
                if k==0:
                    for sz in range(1,min(3,d//2)+1):
                        for group in combinations(range(d),sz):
                            population_groups+=1
                            first=sum(mus[i] for i in group)
                            second=sum(B[i+1][j+1] for i in group for j in group)
                            # Every integer j checked, not only the cuts used by LP.
                            for j in range(c):
                                val=second-F(2*j+1,c)*first+F(j*(j+1),c*c)*mass
                                if val<0:raise AssertionError(('integer',m,rid,group,j,str(val)))
                                integer_count+=1
                                if integer_min is None or val<integer_min:integer_min=val
    return {'verified':True,'meaning':'feasible pseudo-moments, NOT a line configuration','psd_blocks':len(blocks),'psd_checks':blocks,'population_groups':population_groups,'integer_inequalities_checked':integer_count,'smallest_integer_slack':str(integer_min),'seconds':time.monotonic()-started}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('--denominator',type=int,default=100000000);p.add_argument('--out',default='local_moment_witness_exact.json');a=p.parse_args()
    raw=Path(a.source).read_bytes();js=json.loads(raw);cs,values,eq,rank=rationalize(js,a.denominator)
    result=verify(cs,values,js['N'],js['dimension'],js['harmonic_degree'])
    result.update({'input_sha256':hashlib.sha256(raw).hexdigest(),'N':js['N'],'dimension':js['dimension'],'max_points':js['order'],'harmonic_degree':js['harmonic_degree'],'equalities':eq,'equality_rank':rank,'class_representatives':{m:c['reps'] for m,c in cs.items()},'relative_densities':{m:list(map(str,v)) for m,v in values.items()}})
    Path(a.out).write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k not in ['psd_checks','relative_densities','class_representatives']})
