"""Small exact matrix routines. No numerical tolerance or optimizer."""
from fractions import Fraction as F

def trans(A):return list(map(list,zip(*A)))
def mul(A,B):return [[sum(x*y for x,y in zip(a,b)) for b in zip(*B)] for a in A]
def inv(A):
    n=len(A);M=[[F(x) for x in row]+[F(i==j) for j in range(n)] for i,row in enumerate(A)]
    for k in range(n):
        p=next((i for i in range(k,n) if M[i][k]),None)
        if p is None:raise ValueError('singular matrix')
        M[k],M[p]=M[p],M[k];q=M[k][k];M[k]=[x/q for x in M[k]]
        for i in range(n):
            if i!=k:
                q=M[i][k];M[i]=[a-q*b for a,b in zip(M[i],M[k])]
    return [row[n:] for row in M]
def det(A):
    M=[[F(x) for x in row] for row in A];d=F(1);n=len(M)
    for k in range(n):
        p=next((i for i in range(k,n) if M[i][k]),None)
        if p is None:return F(0)
        if p!=k:M[p],M[k]=M[k],M[p];d=-d
        q=M[k][k];d*=q
        for i in range(k+1,n):
            a=M[i][k]/q
            for j in range(k+1,n):M[i][j]-=a*M[k][j]
    return d
def psd_rank(A):
    M=[[F(x) for x in row] for row in A];rank=0;n=len(M)
    assert all(M[i][j]==M[j][i] for i in range(n) for j in range(n))
    for k in range(n):
        q=M[k][k]
        if q<0:return False,None
        if not q:
            if any(M[k][j] for j in range(k+1,n)):return False,None
        else:
            rank+=1
            for i in range(k+1,n):
                for j in range(i,n):M[j][i]=M[i][j]=M[i][j]-M[k][i]*M[k][j]/q
    return True,rank

def rank_mod(A,p):
    M=[[int(x)%p for x in row] for row in A];r=0
    for j in range(len(M[0]) if M else 0):
        k=next((i for i in range(r,len(M)) if M[i][j]),None)
        if k is None:continue
        M[r],M[k]=M[k],M[r];a=pow(M[r][j],-1,p);M[r]=[x*a%p for x in M[r]]
        for i in range(len(M)):
            if i!=r:
                a=M[i][j];M[i]=[(x-a*y)%p for x,y in zip(M[i],M[r])]
        r+=1
    return r

def submatrix(A,I,J=None):
    if J is None:J=I
    return [[A[i][j] for j in J] for i in I]
