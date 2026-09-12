from itertools import product
from fractions import Fraction as F
from pathlib import Path
from collections import Counter
import sympy as s
import json,time
H=Path(__file__).parent

def cycle(n):return [(i,(i+1)%n) for i in range(n)]
def affineD(l):return [(0,2),(1,2)]+[(i,i+1) for i in range(2,l-2)]+[(l-2,l-1),(l-2,l)]
def star(arms):
 e=[];j=1
 for a in arms:
  prev=0
  for k in range(a):e.append((prev,j));prev=j;j+=1
 return e

def main():
 out=[]
 graphs=[(f'C{n}',n,cycle(n)) for n in (3,6,9,12)]
 graphs += [(f'D{l}_aff',l+1,affineD(l)) for l in (4,7,10)]
 graphs += [(f'E{l}_aff',l+1,star(a)) for l,a in ((6,(2,2,2)),(7,(1,3,3)),(8,(1,2,5)))]
 for name,n,ed in graphs:
  A=s.zeros(n)
  for i,j in ed:A[i,j]=A[j,i]=1
  R=6*s.eye(n)-3*A;null=R.nullspace();assert len(null)==1
  v=null[0];v*=s.ilcm(*(a.q for a in v));assert min(v)>0
  v=[int(a) for a in v];v=[a//__import__('math').gcd(*v) for a in v]
  total=sum(v);assert total%3==0
  inv=R[:-1,:-1].inv();d=s.ilcm(*(a.q for a in inv));I=[[int(d*inv[i,j]) for j in range(n-1)] for i in range(n-1)]
  poss=[];all_count=0;energies=Counter();live=Counter()
  for b in product((0,1),repeat=n):
   if sum(a*x for a,x in zip(v,b))!=total//3:continue
   all_count+=1;x=[1-3*z for z in b]
   e=F(sum(x[i]*I[i][j]*x[j] for i in range(n-1) for j in range(n-1)),int(d))
   energies[str(e)]+=1
   if e<=6:poss.append((b,e));live[str(e)]+=1
  out.append(dict(name=name,vertices=n,kernel=v,weight=total,kernel_patterns=all_count,live_patterns=len(poss),projection_energy_histogram=dict(sorted(energies.items(),key=lambda t:F(t[0]))),admissible_energy_histogram=dict(sorted(live.items(),key=lambda t:F(t[0])))))
  print(out[-1],flush=True)
 (H/'single-column-probe.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()
