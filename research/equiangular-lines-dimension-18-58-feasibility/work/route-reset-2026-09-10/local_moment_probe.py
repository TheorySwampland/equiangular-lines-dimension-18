"""Independent switching-invariant rooted harmonic moment relaxation.

No characteristic-polynomial candidates, deletion decks, or old proof inputs.
Numerical LP/eigenvector cuts are exploratory, never a proof certificate.
"""
import argparse, json, time
from pathlib import Path
from collections import deque
from fractions import Fraction as F
import numpy as np
import sympy as sp
from scipy.optimize import linprog
from scipy.linalg import null_space


def edges(m): return [(i,j) for i in range(1,m) for j in range(i+1,m)]

def matrix(m, mask):
    S=np.ones((m,m),dtype=np.int64)-np.eye(m,dtype=np.int64)
    for k,(i,j) in enumerate(edges(m)):
        if mask>>k&1: S[i,j]=S[j,i]=-1
    return S

def encode(S):
    m=len(S); out=0
    for k,(i,j) in enumerate(edges(m)):
        if S[i,j]*S[0,i]*S[0,j]<0: out |=1<<k
    return out

def classes(m):
    """Orbits of normalized signs under all permutations, via generators."""
    es=edges(m); size=1<<len(es); ids=np.full(size,-1,dtype=np.int64)
    gens=[]
    def rawbit(i,j):
        if i==0 or j==0 or i==j:return 0
        return 1<<es.index(tuple(sorted((i,j))))
    for t in range(m-1):
        p=list(range(m));p[t],p[t+1]=p[t+1],p[t]
        rows=[rawbit(p[i],p[j])^rawbit(p[0],p[i])^rawbit(p[0],p[j]) for i,j in es]
        gens.append(rows)
    reps=[];sizes=[]
    for seed in range(size):
        if ids[seed]>=0:continue
        idx=len(reps);reps.append(seed);ids[seed]=idx;queue=deque([seed]);count=0
        while queue:
            x=queue.popleft();count+=1
            for rows in gens:
                y=sum(((x&r).bit_count()%2)<<i for i,r in enumerate(rows))
                if ids[y]<0:ids[y]=idx;queue.append(y)
        sizes.append(count)
    return {'m':m,'ids':ids,'reps':reps,'sizes':sizes}

def append(S,u,v=None,s=None):
    m=len(S); n=m+(1 if v is None else 2)
    T=np.zeros((n,n),dtype=np.int64);T[:m,:m]=S
    T[m,:m]=T[:m,m]=u
    if v is not None:
        T[m+1,:m]=T[:m,m+1]=v;T[m,m+1]=T[m+1,m]=s
    return T

def harmonic(D,k,t,a,b):
    q0=F(1)
    if k==0:return q0
    q1=t
    for j in range(1,k):
        q0,q1=q1,F(2*j+D-2,j+D-2)*t*q1-F(j,j+D-2)*a*b*q0
    return q1

def build(order=6, degree=6, N=59, dim=18, global_level="tensor4", triangle_count=None):
    if order not in (6,7) or dim < 8 or N < order:
        raise ValueError("This prototype supports order 6 or 7, dimension >=8 and N>=order only")
    started=time.monotonic();cs={m:classes(m) for m in range(1,order+1)}
    offsets={};nv=0
    for m in cs:offsets[m]=nv;nv+=len(cs[m]['reps'])
    def var(m, mask):return offsets[m]+int(cs[m]['ids'][mask])
    def density(m,mask):return var(m,mask),F(1,1<<len(edges(m)))
    equal=[];rhs=[];bounds=[(0,None)]*nv
    for m in cs:
        norm=np.zeros(nv)
        for j,r in enumerate(cs[m]['reps']):
            i=var(m,r);norm[i]=cs[m]['sizes'][j]/(1<<len(edges(m)))
            G=sp.eye(m)+sp.Matrix(matrix(m,r))/5
            # Sylvester's nonnegative eigenvalue test is numerical here;
            # all masks declared impossible are rechecked exactly below.
            if min(np.linalg.eigvalsh(np.array(G,dtype=float)))<-1e-9:
                ev=G.eigenvals();assert any(sp.re(v).is_negative for v in ev)
                bounds[i]=(0,0)
        equal.append(norm);rhs.append(1)
        if m==order:continue
        for r in cs[m]['reps']:
            S=matrix(m,r);row=np.zeros(nv);i,c=density(m,r);row[i]=float(c)
            for mask in range(1<<(m-1)):
                u=np.array([1]+[1-2*((mask>>(j-1))&1) for j in range(1,m)])
                i,c=density(m+1,encode(append(S,u)));row[i]-=float(c)
            equal.append(row);rhs.append(0)
    blocks=[]; names=[]
    # Unrooted (projective) Delsarte constraints for even harmonic degrees.
    for k in range(2,degree+1,2):
        val=F(1)+(N-1)*harmonic(dim,k,F(1,5),F(1),F(1))
        B=np.zeros((nv,1,1));B[0,0,0]=float(val);blocks.append(B);names.append(['unrooted',k])
    for m in range(1,order-1):
        for rid,r in enumerate(cs[m]['reps']):
            if bounds[var(m,r)]==(0,0):continue
            S=matrix(m,r);G=sp.eye(m)+sp.Matrix(S)/5
            inv=G.inv() # order<=7 uses nonsingular anchors m<=5
            us=[];norms=[];mus=[]
            for mask in range(1<<(m-1)):
                u=np.array([1]+[1-2*((mask>>(j-1))&1) for j in range(1,m)])
                U=sp.Matrix(u)/5
                a=F(1)-F((U.T*inv*U)[0])
                if a<0:continue
                us.append(u);norms.append(a);mus.append(density(m+1,encode(append(S,u))))
            d=len(us);pair={}
            for i,u in enumerate(us):
                for j,v in enumerate(us):
                    proj=F(((sp.Matrix(u)/5).T*inv*(sp.Matrix(v)/5))[0])
                    pair[i,j]=[(density(m+2,encode(append(S,u,v,s))),F(s,5)-proj) for s in (1,-1)]
            for k in range(degree+1):
                aug=(k==0);B=np.zeros((nv,d+int(aug),d+int(aug)))
                if aug:
                    idx,coef=density(m,r);B[idx,0,0]=float(coef)
                    for i,(idx,coef) in enumerate(mus):B[idx,0,i+1]=B[idx,i+1,0]=float(coef)
                for i,(idx,coef) in enumerate(mus):
                    ii=i+int(aug)
                    B[idx,ii,ii]+=float(coef*norms[i]**k/F(N-m))
                    for j in range(d):
                        jj=j+int(aug)
                        for (l,c),t in pair[i,j]:
                            B[l,ii,jj]+=float(c*F(N-m-1,N-m)*harmonic(dim-m,k,t,norms[i],norms[j]))
                # Positive diagonal congruence improves conditioning.
                scl=np.array(([1.] if aug else [])+[float(a)**(-k/2) if a else 1. for a in norms])
                B*=scl[None,:,None]*scl[None,None,:]
                B*=1<<len(edges(m))
                assert np.max(np.abs(B-B.transpose(0,2,1)))<1e-10
                blocks.append(B);names.append([m,rid,k])
    # Joint (not rooted) covariance of global positive-triangle counts.
    if order>=6 and global_level != "none":
        from math import comb
        B=np.zeros((nv,2,2));B[0,0,0]=1
        i,c=density(3,0);B[i,0,1]=B[i,1,0]=float(c)
        for r in range(4):
            m=6-r;A=(0,1,2);C=tuple(range(r))+tuple(range(3,6-r))
            w=F(comb(3,r)*comb(N-3,3-r),comb(N,3))
            for mask in range(1<<len(edges(m))):
                S=matrix(m,mask)
                def sign(ind):
                    i,j,k=ind;return S[i,j]*S[j,k]*S[k,i]
                if sign(A)==1 and sign(C)==1:
                    i,c=density(m,mask);B[i,1,1]+=float(w*c)
        blocks.append(B);names.append(['global_triangle',0])
        if triangle_count is not None:
            z=F(triangle_count,comb(N,3))
            equal.extend([B[:,0,1],B[:,1,1]]);rhs.extend([float(z),float(z*z)])
    if order>=6 and global_level in ("tensor2", "tensor4"):
        from global_tensor_probe import coefficient_block
        blocks.append(coefficient_block(N,dim,cs,offsets,nv));names.append(['global_harmonic_2',0])
    if order>=6 and global_level == "tensor4":
        from global_harmonic4_probe import coefficient_block as fourth_block
        blocks.append(fourth_block(N,dim,cs,offsets,nv));names.append(["global_harmonic_4",0])
    return cs,offsets,np.array(equal),np.array(rhs),bounds,blocks,names,time.monotonic()-started

def solve(order=6,degree=6,N=59,dim=18,maxiter=1000,out=None,global_level="tensor4", triangle_count=None):
    cs,offs,E,b,bounds,blocks,names,setup=build(order,degree,N,dim,global_level,triangle_count)
    nv=E.shape[1];cuts=[];labels=[]
    from itertools import combinations
    integer_families=[];integer_seen=set()
    for name,B in zip(names,blocks):
        if isinstance(name[0],int) and name[-1]==0:
            c=N-name[0];d=B.shape[1]-1
            groups=[]
            for r in range(1,min(3,d//2)+1):groups.extend(combinations(range(d),r))
            for group in groups:
                inds=[i+1 for i in group]
                first=B[:,0,inds].sum(axis=1)
                second=B[:,inds,:][:,:,inds].sum(axis=(1,2))
                integer_families.append((name,group,c,B[:,0,0],first,second))
    for i,z in enumerate(bounds):
        if z==(0,0):
            row=np.zeros(nv);row[i]=1;E=np.vstack([E,row]);b=np.r_[b,0.]
    # Remove only nullspaces universal on the full affine equality space.
    Z=null_space(E);x0=np.linalg.lstsq(E,b,rcond=None)[0]
    reduced=[];newnames=[]
    for name,B in zip(names,blocks):
        mats=np.concatenate([np.einsum('v,vij->ij',x0,B)[None,:,:],np.einsum('vz,vij->zij',Z,B)])
        cov=np.einsum('kij,kjl->il',mats,mats)
        va,ve=np.linalg.eigh(cov);U=ve[:,va>max(1e-16,1e-10*max(va))]
        if not U.shape[1]:continue
        reduced.append(np.einsum('ia,vij,jb->vab',U,B,U));newnames.append(name)
    blocks,names=reduced,newnames
    # Initial diagonal nonnegativity; subsequent rank-one cuts are necessary.
    for h,B in enumerate(blocks):
        for i in range(B.shape[1]):
            cuts.append(-B[:,i,i]);labels.append((h,'diagonal',i))
    started=time.monotonic();last=None
    for it in range(maxiter):
        # Search the most central feasible point in all current eigenvector cuts.
        A=np.column_stack([np.array(cuts),np.ones(len(cuts))])
        obj=np.zeros(nv+1);obj[-1]=-1
        res=linprog(obj,A_ub=A,b_ub=np.zeros(len(cuts)),A_eq=np.column_stack([E,np.zeros(len(E))]),b_eq=b,bounds=bounds+[(None,None)],method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
        if not res.success:raise RuntimeError(res.message)
        x=res.x[:-1];margin=res.x[-1];mineig=1e100;new=0
        for h,B in enumerate(blocks):
            M=np.einsum('v,vij->ij',x,B);vals,vecs=np.linalg.eigh(M)
            mineig=min(mineig,float(vals[0]))
            for i,val in enumerate(vals):
                if val < margin-1e-9 or val<-1e-8:
                    v=vecs[:,i];cuts.append(-np.einsum('i,vij,j->v',v,B,v));labels.append((h,'eigen',float(val)));new+=1
        new_integer=0
        for name,group,c,zeroth,first,second in integer_families:
            mass=zeroth@x
            if mass<1e-12:continue
            mean=c*(first@x)/mass;j=int(np.floor(mean))
            j=max(0,min(c-1,j))
            row=second-(2*j+1)/c*first+j*(j+1)/(c*c)*zeroth
            key=(tuple(name),tuple(group),j)
            if row@x<-1e-10 and key not in integer_seen:
                integer_seen.add(key);cuts.append(-row);labels.append((name,'integer',j,group));new+=1;new_integer+=1
        last={'integer_cut_count':len(integer_seen),'iteration':it,'margin':float(margin),'min_eigenvalue':mineig,'new_cuts':new,'cut_count':len(cuts)}
        if it%10==0:print(order,degree,N,last,flush=True)
        if margin<-1e-7 or (mineig>1e-7 and new_integer==0) or (mineig>=-1e-8 and new==0):break
    ans={'triangle_count':triangle_count,'global_level':global_level,'scope':'switching-invariant rooted harmonic moment relaxation; numerical exploration only','order':order,'harmonic_degree':degree,'N':N,'dimension':dim,'class_counts':{m:len(c['reps']) for m,c in cs.items()},'variable_count':nv,'psd_block_count':len(blocks),'setup_seconds':setup,'solve_seconds':time.monotonic()-started,'last':last,'density_relative_uniform':{m:[float(z) for z in x[offs[m]:offs[m]+len(c['reps'])]] for m,c in cs.items()},'reps':{m:c['reps'] for m,c in cs.items()},'blocks':[{'name':name,'size':B.shape[1],'min_eigenvalue':float(np.linalg.eigvalsh(np.einsum('v,vij->ij',x,B))[0])} for name,B in zip(names,blocks)]}
    if out:Path(out).write_text(json.dumps(ans,indent=2)+'\n')
    return ans

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--order',type=int,default=6);ap.add_argument('--degree',type=int,default=6);ap.add_argument('--N',type=int,default=59);ap.add_argument('--dim',type=int,default=18);ap.add_argument('--iterations',type=int,default=500);ap.add_argument('--out',default='local_moment_probe.json');ap.add_argument('--global-level',choices=['none','triangle','tensor2','tensor4'],default='tensor4');ap.add_argument('--triangle-count',type=int);a=ap.parse_args()
    print(solve(a.order,a.degree,a.N,a.dim,a.iterations,a.out,a.global_level,a.triangle_count)['last'])
