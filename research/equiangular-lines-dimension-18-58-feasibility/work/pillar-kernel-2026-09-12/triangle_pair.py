"""Complete exact mixed-kernel test: an affine triangle versus each listed component."""
from probe import *
from math import gcd

def psd_rank_int(M):
 A=[list(map(int,r)) for r in M];n=len(A);prev=1;rank=0
 for k in range(n):
  pivot=A[k][k]
  if pivot<0:return None
  if pivot==0:
   if any(A[k][j] for j in range(k+1,n)):return None
   continue
  rank+=1
  for i in range(k+1,n):
   for j in range(i,n):
    z=pivot*A[i][j]-A[i][k]*A[k][j]
    value,rem=divmod(z,prev)
    if rem:raise ArithmeticError('non-exact Bareiss division')
    A[i][j]=A[j][i]=value
  prev=pivot
 return rank

def partitions(u):
 target=sum(u)//3;cols=[0]*len(u);mass=[0,0,0]
 def rec(i,maxcolor):
  if i==len(u):
   if mass==[target]*3:yield tuple(cols)
   return
  for c in range(min(2,maxcolor+1)+1):
   if mass[c]+u[i]>target:continue
   mass[c]+=u[i];cols[i]=c
   yield from rec(i+1,max(c,maxcolor))
   mass[c]-=u[i]
 yield from rec(0,-1)

def main():
 st=time.monotonic();out=[]
 data=json.loads((H/'single-column-probe.json').read_text())
 graphs=[(f'C{n}',n,cycle(n)) for n in (3,6,9,12)]
 graphs += [(f'D{l}_aff',l+1,affineD(l)) for l in (4,7,10)]
 graphs += [(f'E{l}_aff',l+1,star(a)) for l,a in ((6,(2,2,2)),(7,(1,3,3)),(8,(1,2,5)))]
 for (name,n,ed),rec in zip(graphs,data):
  assert name==rec['name'];u=rec['kernel'];A=[[0]*n for _ in range(n)]
  for i,j in ed:A[i][j]=A[j][i]=1
  hist=Counter();cnt=0;representatives={}
  for colors in partitions(u):
   cnt+=1
   P=[[18*int(i==j)-9*A[i][j]-3*int(colors[i]==colors[j])+1 for j in range(n)] for i in range(n)]
   assert all(sum(P[i][j]*u[j] for j in range(n))==0 for i in range(n))
   rank=psd_rank_int([r[:-1] for r in P[:-1]])
   if rank is not None:hist[rank+2]+=1;representatives.setdefault(rank+2,list(colors))
  row={'other_component':name,'balanced_unlabelled_colorings':cnt,'positive_semidefinite_colorings':sum(hist.values()),'combined_residual_rank_histogram':dict(sorted(hist.items())),'representative_colorings_by_rank':representatives}
  out.append(row);print(row,flush=True)
 (H/'triangle-pair-verification.json').write_text(json.dumps({'verified':True,'scope':'One triangle component and one listed singular component in different pillars; not the ten-pillar completion.','results':out,'seconds':time.monotonic()-st},indent=2))
if __name__=='__main__':main()
