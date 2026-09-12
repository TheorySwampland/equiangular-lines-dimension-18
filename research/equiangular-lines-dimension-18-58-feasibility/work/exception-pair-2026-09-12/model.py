"""Exact anchored pair moment model for a minimum four-exception core.

All structural coefficients are regenerated with integer/rational arithmetic.
The variables are probabilities after averaging the explicit anchor group.
No numerical optimizer is imported by this module.
"""
from fractions import Fraction as F
from itertools import combinations,permutations,product
from collections import Counter
from math import lcm
from functools import lru_cache


def inverse(A):
 n=len(A);R=[[F(x) for x in row]+[F(i==j) for j in range(n)] for i,row in enumerate(A)]
 for k in range(n):
  j=next(j for j in range(k,n) if R[j][k]);R[k],R[j]=R[j],R[k]
  a=R[k][k];R[k]=[x/a for x in R[k]]
  for j in range(n):
   if j!=k:
    a=R[j][k];R[j]=[x-a*y for x,y in zip(R[j],R[k])]
 return [row[n:] for row in R]


def negative_cores(B,containing=None):
 out=[];m=len(B)
 for I in combinations(range(m),5):
  if containing is not None and containing not in I:continue
  w=[1]+[-B[I[0]][j] for j in I[1:]]
  if all(w[a]*w[b]*B[I[a]][I[b]]==-1 for a in range(5) for b in range(a)):
   c=[0]*m
   for j,v in zip(I,w):c[j]=v
   out.append(c)
 return out


def dot(a,b):return sum(x*y for x,y in zip(a,b))

def addto(row,i,v):
 row[i]=row.get(i,F(0))+v
 if not row[i]:del row[i]

@lru_cache(None)
def build(name='double'):
 labels={'double':(0,0,1,2),'single':(0,1,2,3)}[name]
 m=9;n=49;lower=4;rdim=9
 B=[[5 if i==j else -1 if max(i,j)<5 or (min(i,j)<5 and min(i,j)==labels[max(i,j)-5]) else 1 for j in range(m)] for i in range(m)]
 inv=inverse(B);den=lcm(*(x.denominator for row in inv for x in row));C=[[int(x*den) for x in row] for row in inv]
 base=negative_cores(B);types=[];bs=[];g=[]
 for T in combinations(range(5),2):
  for sig in product((-1,1),repeat=4):
   b=[-1 if j in T else 1 for j in range(5)]+list(sig);z=[dot(row,b) for row in C];gg=dot(b,z)
   if gg>5*den:continue
   if any(abs(dot(c,b))==5 for c in base):continue
   types.append((T,sig));bs.append(b);g.append(F(gg,den))
 nt=len(types);BC=[[dot(row,b) for row in C] for b in bs];P=[[F(dot(a,v),den) for v in BC] for a in bs]
 # Explicit anchor stabilizer permutations.
 hist=Counter(labels);pos={a:tuple(i for i,v in enumerate(labels) if v==a) for a in sorted(set(labels))}
 lookup={t:i for i,t in enumerate(types)};maps=[]
 for perm in permutations(range(5)):
  if any(hist[i]!=hist[perm[i]] for i in range(5)):continue
  for choices in product(*(permutations(pos[perm[a]]) for a in sorted(pos))):
   q=[None]*4
   for a,images in zip(sorted(pos),choices):
    for j,k in zip(pos[a],images):q[j]=k
   mp=[]
   for T,sig in types:
    news=[0]*4
    for j,k in enumerate(q):news[k]=sig[j]
    mp.append(lookup[(tuple(sorted(perm[a] for a in T)),tuple(news))])
   maps.append(mp)
 oreps=sorted({min(mp[i] for mp in maps) for i in range(nt)});rid={a:k for k,a in enumerate(oreps)}
 id1=[rid[min(mp[i] for mp in maps)] for i in range(nt)]
 local=[];fixed=[]
 for i,b in enumerate(bs):
  BB=[row+[b[j]] for j,row in enumerate(B)]+[b+[5]]
  cc=negative_cores(BB,9);local.append(cc)
  fixed.append([sum(abs(sum(c[a]*BB[a][j] for a in range(10)))==3 for j in range(9)) for c in cc])
 pairs=[]
 for i in range(nt):
  for j in range(i,nt):
   for sign in (-1,1):
    t=F(sign)-P[i][j]
    if t*t>(5-g[i])*(5-g[j]):continue
    if any(abs(dot(c[:9],bs[j])+c[9]*sign)==5 for c in local[i]):continue
    pairs.append((i,j,sign))
 porbit={p:min((min(mp[p[0]],mp[p[1]]),max(mp[p[0]],mp[p[1]]),p[2]) for mp in maps) for p in pairs}
 preps=sorted(set(porbit.values()));pid={p:len(oreps)+i for i,p in enumerate(preps)};id2={p:pid[porbit[p]] for p in pairs};nv=len(oreps)+len(preps)
 assert all((min(mp[i],mp[j]),max(mp[i],mp[j]),sign) in id2 for i,j,sign in pairs for mp in maps)
 eq=[];e0={}
 for k in id1:addto(e0,k,1)
 eq.append((e0,F(-1),'probability_total'))
 for i in range(nt):
  row={};addto(row,id1[i],-1)
  for j in range(nt):
   for sign in (-1,1):
    p=(min(i,j),max(i,j),sign)
    if p in id2:addto(row,id2[p],1)
  eq.append((row,F(0),'pair_marginal'))
 rows=[]
 def add(row,b,name):
  if row or b:rows.append((row,F(b),name))
 for c in base:
  f=sum(abs(sum(c[a]*B[a][j] for a in range(9)))==3 for j in range(9));row={}
  for i,b in enumerate(bs):
   if abs(dot(c,b))==3:addto(row,id1[i],n)
  add(row,f-lower,'base_lower');add({j:-v for j,v in row.items()},5-f,'base_upper')
 for i in range(nt):
  for t,c in enumerate(local[i]):
   row={}
   for j in range(nt):
    for sign in (-1,1):
     p=(min(i,j),max(i,j),sign)
     if p in id2 and abs(dot(c[:9],bs[j])+c[9]*sign)==3:addto(row,id2[p],n-1)
   rlo=row.copy();addto(rlo,id1[i],fixed[i][t]-lower);add(rlo,0,'exchange_lower')
   rhi={j:-v for j,v in row.items()};addto(rhi,id1[i],5-fixed[i][t]);add(rhi,0,'exchange_upper')
 bounds=[(F(0),None)]*nv;caps=[]
 for i in range(nt):
  cap=min(n,int(F(4)/(g[i]-1))) if g[i]>1 else n;caps.append(cap);bounds[id1[i]]=(F(0),F(cap,n))
  row={};addto(row,id1[i],cap-1)
  for sign in (-1,1):
   if (i,i,sign) in id2:addto(row,id2[i,i,sign],-(n-1))
  add(row,0,'same_type_capacity')
 active=[i for i in range(nt) if g[i]<5];dims=[nt+1,len(active),len(active)]
 return dict(name=name,B=B,types=types,bs=bs,P=P,g=g,n=n,rdim=rdim,nt=nt,nv=nv,maps=maps,id1=id1,id2=id2,pairs=pairs,eq=eq,rows=rows,bounds=bounds,dims=dims,active=active,base=base,local=local,caps=caps,den=den)


def quadratic_linear(model,k,Y):
 """Return coefficients of trace(Y M_k(x)); Y may be an integer Gram."""
 nt=model['nt'];n=model['n'];r=model['rdim'];p=model['id1'];pairs=model['pairs'];pid=model['id2'];P=model['P'];g=model['g'];out={};constant=F(0)
 active=list(range(nt)) if k==0 else model['active'];pos={v:j+(k==0) for j,v in enumerate(active)}
 if k==0:constant=Y[0][0]
 for i in active:
  j=pos[i];val=Y[j][j]*((5-g[i])/5)**k/n
  if k==0:val+=2*Y[0][j]
  addto(out,p[i],val)
 for i,j,sign in pairs:
  if i not in pos or j not in pos:continue
  t=(F(sign)-P[i][j])/5
  h=F(1) if k==0 else t if k==1 else (r*t*t-(5-g[i])*(5-g[j])/25)/(r-1)
  val=F(n-1,n)*h*Y[pos[i]][pos[j]]*(1 if i==j else 2)
  addto(out,pid[i,j,sign],val)
 return out,F(constant)
