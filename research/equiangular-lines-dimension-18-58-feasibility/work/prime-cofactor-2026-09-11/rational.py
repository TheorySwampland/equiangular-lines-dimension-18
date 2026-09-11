"""Small exact matrix routines. No numerical rank decisions."""
from fractions import Fraction as F


def eye(n): return [[F(i == j) for j in range(n)] for i in range(n)]
def transpose(A): return list(map(list, zip(*A)))
def mm(A, B):
    return [[sum((a*b for a,b in zip(row,col)), F(0))
             for col in zip(*B)] for row in A]
def submatrix(A, I, J): return [[A[i][j] for j in J] for i in I]


def rref(A):
    A=[list(map(F,r)) for r in A]
    piv=[]; r=0
    for c in range(len(A[0]) if A else 0):
        k=next((k for k in range(r,len(A)) if A[k][c]),None)
        if k is None: continue
        A[r],A[k]=A[k],A[r]; a=A[r][c]
        A[r]=[v/a for v in A[r]]
        for i in range(len(A)):
            if i!=r and A[i][c]:
                a=A[i][c];A[i]=[u-a*v for u,v in zip(A[i],A[r])]
        piv.append(c);r+=1
        if r==len(A):break
    return A,piv


def inverse(A):
    n=len(A);I=eye(n);R,p=rref([list(a)+i for a,i in zip(A,I)])
    if p[:n]!=list(range(n)):raise ValueError('singular matrix')
    return [r[n:] for r in R]


def det(A):
    A=[list(map(F,r)) for r in A];n=len(A);v=F(1)
    for j in range(n):
        k=next((k for k in range(j,n) if A[k][j]),None)
        if k is None:return F(0)
        if k!=j:A[k],A[j]=A[j],A[k];v=-v
        q=A[j][j];v*=q
        for k in range(j+1,n):
            a=A[k][j]/q
            for c in range(j+1,n):A[k][c]-=a*A[j][c]
    return v


def rank(A):return len(rref(A)[1])


def rank_mod(A,p):
    A=[[int(v)%p for v in r] for r in A];r=0
    for j in range(len(A[0]) if A else 0):
        k=next((k for k in range(r,len(A)) if A[k][j]),None)
        if k is None:continue
        A[r],A[k]=A[k],A[r];q=pow(A[r][j],-1,p)
        A[r]=[v*q%p for v in A[r]]
        for k in range(r+1,len(A)):
            q=A[k][j];A[k]=[(a-q*b)%p for a,b in zip(A[k],A[r])]
        r+=1
        if r==len(A):break
    return r


def kernel(A):
    R,p=rref(A);n=len(A[0]);free=[j for j in range(n) if j not in p]
    out=[]
    for j in free:
        v=[F(0)]*n;v[j]=1
        for i,k in enumerate(p):v[k]=-R[i][j]
        out.append(v)
    return transpose(out) if out else [[] for _ in range(n)]


def kernel_projector(A):
    B=kernel(A);n=len(A)
    if not B or not B[0]:return [[F(0)]*n for _ in range(n)]
    return mm(mm(B,inverse(mm(transpose(B),B))),transpose(B))


def charpoly(A):
    """Faddeev-LeVerrier, descending coefficients."""
    A=[list(map(F,r)) for r in A];n=len(A);B=eye(n);out=[F(1)]
    for k in range(1,n+1):
        B=mm(A,B);c=-sum(B[i][i] for i in range(n))/k;out.append(c)
        for i in range(n):B[i][i]+=c
    assert not any(v for row in B for v in row)
    return out
