"""Solve RREF integrality congruences one at a time; final checks are exact."""
from pathlib import Path
import pickle,json,time,math
from fractions import Fraction as F
import numpy as np
import sympy as s
HERE=Path(__file__).resolve().parent

def centered(x,m):return int(x)%m if int(x)%m<=m//2 else int(x)%m-m

def closest(p,K,target):
 Q,R=np.linalg.qr(np.array(K,dtype=float));res=Q.T@(target-np.array(p,dtype=float).ravel());coeff=[0]*K.cols
 for i in range(K.cols-1,-1,-1):
  coeff[i]=int(round(res[i]/R[i,i]));res[:i]-=R[:i,i]*coeff[i]
 return p+K*s.Matrix(coeff)

def run():
 beg=time.monotonic();cs,ids,sc,rows,A,b,R,piv=pickle.load(open(HERE/'count-cache.pkl','rb'))
 js=json.loads((HERE.parent/'route-conditioning-2026-09-10'/'final-witness.json').read_text())
 target=np.array([float(F(v)/sc[ids[m,i]]) for m in range(1,8) for i,v in enumerate(js['relative_densities'][str(m)])])
 free=[i for i in range(A.cols) if i not in piv];n=len(free);p=s.zeros(n,1);K=s.eye(n);mods=[]
 for i,pivot in enumerate(piv):
  den=int(s.ilcm(*[v.q for v in R.row(i)]))
  if den!=1:mods.append((den,[int(R[i,j]*den) for j in free],int(R[i,-1]*den)))
 mods.sort(key=lambda t:(t[0],sum(bool(a%t[0]) for a in t[1])))
 for it,(m,aa,b0) in enumerate(mods):
  aa=s.Matrix([aa]);h=[centered(v,m) for v in aa*K];rhs=centered(b0-(aa*p)[0],m);nz=[i for i,v in enumerate(h) if v]
  if not nz:
   assert not rhs,(it,m,rhs)
   continue
  q=min(nz,key=lambda i:abs(h[i]));K.col_swap(0,q);h[0],h[q]=h[q],h[0]
  for j in range(1,n):
   if not h[j]:continue
   u,v,g=map(int,s.gcdex(h[0],h[j]));c0=K[:,0];cj=K[:,j];a,z=h[0],h[j]
   K[:,0]=u*c0+v*cj;K[:,j]=(-z//g)*c0+(a//g)*cj;h[0]=g;h[j]=0
  g=h[0];d=math.gcd(g,m);assert rhs%d==0,(it,m,g,rhs)
  period=m//d;residue=(pow(g//d,-1,period)*(rhs//d))%period if period>1 else 0
  p+=residue*K[:,0];K[:,0]*=period
  K=K.T.lll(delta=s.Rational(3,4)).T;p=closest(p,K,target[free])
  assert all((s.Matrix([a])*p)[0]%dd==bb%dd for dd,a,bb in mods[:it+1])
  print('step',it,'mod',m,'index_factor',period,'maxbasis',max(abs(v) for v in K),'s',time.monotonic()-beg,flush=True)
 y=s.zeros(A.cols,1)
 for j,f in enumerate(free):y[f]=p[j]
 for i,pivot in enumerate(piv):y[pivot]=R[i,-1]-sum(R[i,f]*p[j] for j,f in enumerate(free))
 assert all(v.q==1 for v in y) and A*y==b
 out={**js,'scope':'Global integral counts plus specified finite pseudomoment constraints; NOT an actual line system.','counts':[int(v) for v in y],'integral_global_counts':True,'relative_densities':{str(m):[str(sc[ids[m,i]]*int(y[ids[m,i]])) for i in range(len(cs[m]['reps']))] for m in cs},'count_nonnegative':bool(min(y)>=0),'max_count_error':float(max(abs(np.array(y,dtype=float).ravel()-target))),'seconds':time.monotonic()-beg}
 (HERE/'integer-count-witness.json').write_text(json.dumps(out,indent=2)+'\n');pickle.dump((p,K,free,R,piv,cs,ids,sc,rows),open(HERE/'small-lattice-cache.pkl','wb'))
 print('done',out['count_nonnegative'],out['max_count_error'],time.monotonic()-beg,flush=True)
if __name__=='__main__':run()
