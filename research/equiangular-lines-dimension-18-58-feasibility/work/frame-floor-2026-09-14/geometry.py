"""Exact Gram controls for the frame-floor lemma and a residual-simplex terminal.

Default construction uses natural binary order and SymPy. The independent audit
uses Fraction elimination, Gray order, and entry-by-entry residual arithmetic.
No minimum-four singleton prohibition is used in the three-exception branch.
"""
from fractions import Fraction as F
from itertools import combinations, product
from math import lcm
from pathlib import Path
import json
import numpy as np
import sympy as sp

HERE=Path(__file__).resolve().parent

def require(t, message):
    if not bool(t):raise ValueError(message)

def anchor(labels):
    n=5+len(labels);K=np.ones((n,n),np.int64);np.fill_diagonal(K,5)
    K[:5,:5]=6*np.eye(5,dtype=np.int64)-1
    for j,a in enumerate(labels):
        for i in range(5):K[i,5+j]=K[5+j,i]=1-2*int(i==a)
    signs=np.r_[1,K[0,1:]]
    return signs[:,None]*K*signs[None,:]

def rational_basis(K):
    M=[[F(int(x)) for x in row] for row in K];n=len(M);basis=[]
    require(all(len(r)==n for r in M),'nonsquare Gram')
    require(all(M[i][j]==M[j][i] for i in range(n) for j in range(i)),'asymmetric Gram')
    for k in range(n):
        z=M[k][k]
        require(z>=0,'negative pivot')
        if not z:
            require(all(M[k][j]==0 for j in range(k+1,n)),'zero diagonal with nonzero row')
            continue
        basis.append(k)
        for i in range(k+1,n):
            for j in range(i,n):M[i][j]=M[j][i]=M[i][j]-M[i][k]*M[k][j]/z
    return basis

def inverse(M):
    n=len(M);A=[[F(int(x)) for x in row]+[F(i==j) for j in range(n)] for i,row in enumerate(M)]
    for k in range(n):
        j=next((j for j in range(k,n) if A[j][k]),None)
        require(j is not None,'singular inverse')
        A[k],A[j]=A[j],A[k];v=A[k][k];A[k]=[a/v for a in A[k]]
        for j in range(n):
            if j!=k:
                v=A[j][k];A[j]=[a-v*b for a,b in zip(A[j],A[k])]
    return [r[n:] for r in A]

def positions(K, labels, independent=False):
    K=np.array(K,np.int64);n=len(K);a=5+len(labels)
    require(np.array_equal(K[:a,:a],anchor(labels)),'wrong labelled anchor')
    require(all(K[i,i]==5 for i in range(n)) and all(abs(int(K[i,j]))==1 for i in range(n) for j in range(i)),'wrong line Gram')
    require(all(abs(int(K[0,j]-sum(K[i,j] for i in range(1,5))))==1 for j in range(a,n)),'fixed nonmain line')
    basis=rational_basis(K) if independent else list(sp.Matrix(K.tolist()).rref()[1]);r=len(basis)
    # rref determines independence, not positivity. Verify PSD separately.
    require(len(rational_basis(K))==r and 1<=r<=18,'rank or PSD')
    B=K[np.ix_(basis,basis)]
    R=inverse(B) if independent else [[F(x) for x in row] for row in sp.Matrix(B.tolist()).inv().tolist()]
    D=lcm(*(x.denominator for row in R for x in row));C=[[int(D*x) for x in row] for row in R]
    require(all(sum(int(B[i,k])*C[k][j] for k in range(r))==D*int(i==j) for i in range(r) for j in range(r)),'inverse identity')
    columns=[]
    if not independent:
        mx=max(abs(x) for row in C for x in row)
        require(max(r*r*mx,5*r*r*mx,5*D)<2**60,'int64 guard; no mathematical rejection')
        masks=np.arange(1<<(r-1),dtype=np.int64);V=np.ones((len(masks),r),np.int64)
        for j in range(1,r):V[:,j]=1-2*((masks>>(j-1))&1)
        Y=V@np.array(C,np.int64);delta=5*D-np.einsum('ij,ij->i',Y,V)
        H=Y@K[basis,:]
        keep=(delta>=0)&(abs(H)==D).all(1)&(abs(H[:,0]-H[:,1:5].sum(1))==D)
        for v,h,d in zip(V[keep],H[keep]//D,delta[keep]):columns.append((tuple(map(int,h)),tuple(map(int,v)),int(d)))
    else:
        v=[1]*r;y=[sum(row) for row in C];q=sum(y)
        for m in range(1<<(r-1)):
            if m:
                j=(m&-m).bit_length();dv=-2*v[j];q+=2*dv*y[j]+dv*dv*C[j][j]
                for i in range(r):y[i]+=dv*C[i][j]
                v[j]=-v[j]
            if q>5*D:continue
            h=[sum(y[i]*int(K[basis[i],j]) for i in range(r)) for j in range(n)]
            if any(abs(x)!=D for x in h) or abs(h[0]-sum(h[1:5]))!=D:continue
            columns.append((tuple(x//D for x in h),tuple(v),5*D-q))
    columns.sort();require(len({h for h,v,d in columns})==len(columns),'duplicate signature')
    return {'basis':basis,'rank':r,'D':D,'C':C,'columns':columns,'raw_signatures':1<<(r-1)}

def inner(v,C,w):
    return sum(v[i]*C[i][j]*w[j] for i in range(len(v)) for j in range(len(v)))

def root_normal_control(independent=False):
    K=anchor((0,0,0));P=positions(K,(0,0,0),independent);normals=[];supports=[]
    for tail in [(-1,-1,1),(-1,1,-1),(1,-1,-1)]:
        z=np.array([1,0,0,0,0,*tail],np.int64)
        norm=int(z@K@z);fixed=list(map(int,K@z));vals=[sum(h[i]*int(z[i]) for i in range(8)) for h,v,d in P['columns']]
        require(norm==16 and set(fixed)<=set([-4,0,4]) and set(vals)<=set([-4,0,4]),'unit-normal alphabet')
        ix=[i for i,x in enumerate(vals) if x];supports.append(set(ix))
        normals.append({'coefficients':z.tolist(),'norm':16,'unit_scale':4,'fixed_nonorthogonal':sum(x!=0 for x in fixed),'main_types':ix,'necessary_external_count':5})
    require(all(int(np.array(x['coefficients'])@K@np.array(y['coefficients']))==16*int(i==j) for i,x in enumerate(normals) for j,y in enumerate(normals)),'orthogonal axes')
    require(len(P['columns'])==22 and all(len(S)==6 for S in supports) and len(set.union(*supports))==18,'main group coverage')
    return {'rank':P['rank'],'types':len(P['columns']),'normals':normals,'scope':'58 lines and exactly three original same-column exceptions; not a 57-line bound'}

def rank_terminal(independent=False, path=None):
    data=json.loads(Path(path or HERE/'rank-example.json').read_text());K=np.array(data['gram'],np.int64);labels=tuple(data['scope']['labels'])
    require(data['scope']=={'dimension':18,'labels':[0,0,1],'minimum_exceptions':3,'target':58},'wrong claimed scope')
    require(labels==(0,0,1),'wrong terminal scope');P=positions(K,labels,independent);D=P['D'];C=P['C'];columns=P['columns'];positive=[(h,v,d) for h,v,d in columns if d>0]
    require(P['rank']==15 and D==6 and len(columns)==140 and len(positive)==60,'terminal dimensions')
    require(all(d==8 for h,v,d in positive),'residual norms');M=[[0]*60 for _ in range(60)];tests=0;parallel_options=0
    for i,(_,v,d) in enumerate(positive):
        M[i][i]=d;q=inner(v,C,v)
        require(all((s*D-q)**2>d*d for s in (-1,1)),'repeat projection could occur')
        for j in range(i):
            w=positive[j][1];z=inner(v,C,w)
            options=[s*D-z for s in (-1,1) if (s*D-z)**2<d*positive[j][2]];tests+=1
            parallel_options+=sum((s*D-z)**2==d*positive[j][2] for s in (-1,1))
            require(len(options)==1 and abs(options[0])==4,'independent-pair residual inner product not forced')
            M[i][j]=M[j][i]=options[0]
    switch=[1]+[-M[0][j]//4 for j in range(1,60)]
    require(all(switch[i]*M[i][j]*switch[j]==12*int(i==j)-4 for i in range(60) for j in range(60)),'not the forced residual simplex')
    # Parallel alternatives are preserved, not discarded as unrealizable.
    # Three INDEPENDENT residuals would have all pairs strictly positive.
    # Their forced Gram would be (12I_3-4J_3)/6, singular: contradiction.
    # This bounds span by two, NOT the number of nonzero residuals by three.
    return {'rank':15,'core_size':len(K),'raw_signatures':P['raw_signatures'],'positions':len(columns),'positive_positions':60,'zero_positions':80,'unique_independent_pair_tests':tests,'parallel_pair_alternatives_retained':parallel_options,'switch':switch,'maximum_residual_rank':2,'maximum_extension_rank':17,'conditional_line_upper_bound':51,'uses_minimum_four':False,'scope':'exactly the three labelled original exceptions, ambient dimension <=18; all other lines main'}
