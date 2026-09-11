"""Small rational-polynomial helpers. Coefficients are in ascending order."""
from fractions import Fraction as F

def trim(a):
 a=list(a)
 while len(a)>1 and a[-1]==0:a.pop()
 return a

def add(a,b):
 c=[0]*max(len(a),len(b))
 for i,x in enumerate(a):c[i]+=x
 for i,x in enumerate(b):c[i]+=x
 return trim(c)

def scale(a,c):return trim([v*c for v in a])
def sub(a,b):return add(a,scale(b,-1))
def mul(a,b):
 c=[0]*(len(a)+len(b)-1)
 for i,x in enumerate(a):
  for j,y in enumerate(b):c[i+j]+=x*y
 return trim(c)

def power(a,k):
 out=[1]
 for _ in range(k):out=mul(out,a)
 return out

def derivative(a):return trim([i*a[i] for i in range(1,len(a))] or [0])
def evaluate(a,x):
 v=0
 for c in reversed(a):v=v*x+c
 return v

def divmod_poly(a,b):
 a=list(map(F,trim(a)));b=list(map(F,trim(b)));assert b!=[0]
 q=[F(0)]*max(1,len(a)-len(b)+1)
 while a!=[0] and len(a)>=len(b):
  k=len(a)-len(b);v=a[-1]/b[-1];q[k]+=v
  for j,c in enumerate(b):a[j+k]-=v*c
  a=trim(a)
 return trim(q),a

def exact_div(a,b):
 q,r=divmod_poly(a,b);assert r==[0];return q

def gcd_poly(a,b):
 while trim(b)!=[0]:a,b=b,divmod_poly(a,b)[1]
 return scale(a,F(1)/a[-1])

def integral(a):
 a=list(map(F,a));assert all(v.denominator==1 for v in a);return list(map(int,a))

def interval(a,lo,hi):
 l=h=F(0)
 for c in reversed(a):
  v=[l*lo,l*hi,h*lo,h*hi];l=min(v)+c;h=max(v)+c
 return l,h

def psd(A):
 A=[list(map(F,row)) for row in A];n=len(A)
 assert all(A[i][j]==A[j][i] for i in range(n) for j in range(n))
 for k in range(n):
  d=A[k][k]
  if d<0:return False
  if d==0:
   if any(A[k][j] for j in range(k+1,n)):return False
   continue
  for i in range(k+1,n):
   for j in range(i,n):A[j][i]=A[i][j]=A[i][j]-A[k][i]*A[k][j]/d
 return True

def bezout(f,h):
 """Coefficients of (h(x)f(y)-f(x)h(y))/(y-x)."""
 e=len(f)-1;h=h+[0]*(e+1-len(h));f=f+[0]*(e+1-len(f));B=[[0]*e for _ in range(e)]
 for i in range(e+1):
  for j in range(i+1,e+1):
   c=h[i]*f[j]-f[i]*h[j]
   for k in range(j-i):B[i+k][j-1-k]+=c
 return B

def row_gram(f,h):
 B=bezout(f,h);e=len(B);h=h+[0]*(e-len(h))
 K=[[2*B[i][j]-h[i]*h[j] for j in range(e)] for i in range(e)]
 assert all(K[-1][j]==K[j][-1]==0 for j in range(e))
 return [r[:-1] for r in K[:-1]]

def newton(f,kmax):
 c=list(reversed(f));d=len(c)-1;assert c[0]==1;p=[d]
 for k in range(1,kmax+1):
  p.append(-sum(c[j]*(j if j==k else p[k-j]) for j in range(1,min(d,k)+1)))
 return p

def hermite(f,g):
 g=divmod_poly(g,f)[1];e=len(f)-1;p=newton(f,2*e+len(g)-3)
 return [[sum(g[k]*p[i+j+k] for k in range(len(g))) for j in range(e)] for i in range(e)]
