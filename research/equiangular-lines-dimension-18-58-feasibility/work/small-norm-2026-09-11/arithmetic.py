"""Exact matrix arithmetic; no numerical rank decisions."""
from fractions import Fraction as F
from math import gcd

def eye(n):return [[F(i==j) for j in range(n)] for i in range(n)]
def transpose(a):return [list(c) for c in zip(*a)]
def mm(a,b):return [[sum(x*y for x,y in zip(r,c)) for c in zip(*b)] for r in a]
def sub(a,b):return [[x-y for x,y in zip(r,s)] for r,s in zip(a,b)]
def scale(a,c):return [[c*x for x in r] for r in a]
def dot(a,b):return sum(x*y for x,y in zip(a,b))

def rref(a):
 a=[list(map(F,r)) for r in a];piv=[];i=0
 for j in range(len(a[0])):
  k=next((k for k in range(i,len(a)) if a[k][j]),None)
  if k is None:continue
  a[i],a[k]=a[k],a[i];q=a[i][j];a[i]=[v/q for v in a[i]]
  for k in range(len(a)):
   if k!=i and a[k][j]:
    q=a[k][j];a[k]=[x-q*y for x,y in zip(a[k],a[i])]
  piv.append(j);i+=1
  if i==len(a):break
 return a,piv

def inverse(a):
 n=len(a);r,p=rref([list(a[i])+eye(n)[i] for i in range(n)])
 assert p==list(range(n));return [row[n:] for row in r]

def det(a):
 a=[list(map(F,r)) for r in a];n=len(a);z=F(1)
 for i in range(n):
  k=next((k for k in range(i,n) if a[k][i]),None)
  if k is None:return F(0)
  if k!=i:a[k],a[i]=a[i],a[k];z=-z
  q=a[i][i];z*=q
  for j in range(i+1,n):
   if a[j][i]:
    c=a[j][i]/q
    for l in range(i+1,n):a[j][l]-=c*a[i][l]
 return z

def kernel(a):
 r,p=rref(a);n=len(a[0]);free=[j for j in range(n) if j not in p];vs=[]
 for j in free:
  v=[F(0)]*n;v[j]=1
  for i,k in enumerate(p):v[k]=-r[i][j]
  vs.append(v)
 return transpose(vs) if vs else [[] for _ in range(n)]

def kernel_projection(a):
 v=kernel(a)
 if not v[0]:return scale(eye(len(a)),0)
 return mm(mm(v,inverse(mm(transpose(v),v))),transpose(v))

def rank_mod(a,p):
 a=[[int(v)%p for v in row] for row in a];i=0
 for j in range(len(a[0])):
  k=next((k for k in range(i,len(a)) if a[k][j]),None)
  if k is None:continue
  a[i],a[k]=a[k],a[i];inv=pow(a[i][j],-1,p);a[i]=[(v*inv)%p for v in a[i]]
  for k in range(i+1,len(a)):
   c=a[k][j];a[k]=[(x-c*y)%p for x,y in zip(a[k],a[i])]
  i+=1
  if i==len(a):break
 return i

def integral(a):
 assert all(F(v).denominator==1 for row in a for v in row)
 return [[int(v) for v in row] for row in a]

def psd(a):
 a=[list(map(F,r)) for r in a];n=len(a)
 for k in range(n):
  q=a[k][k]
  if q<0:return False
  if q==0:
   if any(a[k][j] for j in range(k+1,n)):return False
  else:
   for i in range(k+1,n):
    for j in range(i,n):a[j][i]=a[i][j]=a[i][j]-a[k][i]*a[k][j]/q
 return True
