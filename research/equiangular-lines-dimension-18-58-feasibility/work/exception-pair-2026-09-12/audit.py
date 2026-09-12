"""Independent exact reconstruction with SymPy and ordered-pair moments.

The main builder starts with two-negative subsets and uses Schur bounds.
Here all 512 sign columns are tested against an independently inverted
physical Gram; six-cliques are tested directly. The three weighted moment
coefficient arrays are recomputed over ordered endpoint pairs.
"""
from pathlib import Path
from itertools import product,combinations,permutations
from fractions import Fraction as F
from collections import Counter,defaultdict
import json,time
import sympy as sp
from model import build,quadratic_linear
from verify import read_certificate,rows_and_caps,check

HERE=Path(__file__).resolve().parent

def negative(B,I):
 # All triples through the first vertex have negative sign product.
 return all(B[I[0]][I[a]]*B[I[0]][I[b]]*B[I[a]][I[b]]==-1
            for a in range(1,len(I)) for b in range(1,a))

def cores(B,last=None):
 out=[]
 for I in combinations(range(len(B)),5):
  if last is not None and last not in I:continue
  if negative(B,I):
   c=[0]*len(B);c[I[0]]=1
   for j in I[1:]:c[j]=-B[I[0]][j]
   out.append(c)
 return out

def extend(B,b):return [row+[b[i]] for i,row in enumerate(B)]+[list(b)+[5]]

def psd(M):
 M=[[F(x) for x in row] for row in M];r=0
 for k in range(len(M)):
  t=M[k][k]
  if t<0:return False
  if not t:
   if any(M[k][j] for j in range(k+1,len(M))):return False
  else:
   r+=1
   for i in range(k+1,len(M)):
    for j in range(i,len(M)):M[j][i]=M[i][j]=M[i][j]-M[k][i]*M[k][j]/t
 return True


def run():
 st=time.monotonic();m=build('double');data,_=read_certificate();labels=[0,0,1,2]
 B=[[5]*9 for _ in range(9)]
 for i in range(9):
  for j in range(i):B[i][j]=B[j][i]=(-1 if i<5 or j<5 and labels[i-5]==j else 1)
 H=sp.Matrix(B);assert H.det()==15360
 leading=[H[:i,:i].det() for i in range(1,10)];assert min(leading)>0
 inv=H.inv();columns={};tested=0
 for b in product((-1,1),repeat=9):
  tested+=1
  if sum(b[:5])!=1:continue
  v=sp.Matrix(b);g=(v.T*inv*v)[0]
  if g>5:continue
  BB=extend(B,b)
  if any(negative(BB,I) for I in combinations(range(10),6)):continue
  key=(tuple(j for j in range(5) if b[j]<0),b[5:]);columns[key]=(b,F(g))
 keys=sorted(columns);bs=[columns[k][0] for k in keys];g=[columns[k][1] for k in keys]
 assert keys==m['types'] and g==m['g'] and [list(b) for b in bs]==m['bs']
 V=sp.Matrix.hstack(*map(sp.Matrix,bs));PP=V.T*inv*V;P=[[F(PP[i,j]) for j in range(len(bs))] for i in range(len(bs))]
 assert P==m['P'];nt=len(bs)
 # Independent brute-force enumeration of anchor-preserving permutations.
 lookup={b:i for i,b in enumerate(bs)};maps=[];perms_tested=0
 for c in permutations(range(5)):
  for e in permutations(range(5,9)):
   p=c+e;perms_tested+=1
   if all(B[i][j]==B[p[i]][p[j]] for i in range(9) for j in range(i)):
    maps.append([lookup[tuple(b[p[j]] for j in range(9))] for b in bs])
 assert sorted(map(tuple,maps))==sorted(map(tuple,m['maps']))
 pairs=[];pair_schur=0;kernel_checks=0
 for i in range(nt):
  for j in range(i,nt):
   for sign in (-1,1):
    u=5-g[i];v=5-g[j];t=F(sign)-P[i][j]
    if u*v<t*t:continue
    pair_schur+=1
    BB=extend(extend(B,bs[i]),tuple(bs[j])+(sign,))
    if any(negative(BB,tuple(I)+(9,10)) for I in combinations(range(9),4)):continue
    pairs.append((i,j,sign))
    # The actual two-residual Gram is PSD. Its three polynomial kernels
    # are checked with 2x2 determinants, independently of the large model.
    for k in range(3):
     h=F(1) if k==0 else t/5 if k==1 else (9*t*t-u*v)/200
     d0=(u/5)**k;d1=(v/5)**k
     assert d0>=0 and d1>=0 and d0*d1>=h*h;kernel_checks+=1
 assert pairs==m['pairs']

 # Reconstruct every structural inequality as an event count.
 rows=[]
 def push(row,c,tag):
  row={j:v for j,v in row.items() if v}
  if row or c:rows.append((row,F(c),tag))
 def add(a,j,v):a[j]=a.get(j,0)+v
 for c in cores(B):
  fixed=sum(abs(sum(c[a]*B[a][j] for a in range(9)))==3 for j in range(9));row={}
  for i,b in enumerate(bs):
   if abs(sum(c[a]*b[a] for a in range(9)))==3:add(row,m['id1'][i],49)
  push(row,fixed-4,'base_lower');push({j:-v for j,v in row.items()},5-fixed,'base_upper')
 for i,b in enumerate(bs):
  BB=extend(B,b)
  for c in cores(BB,9):
   fixed=sum(abs(sum(c[a]*BB[a][j] for a in range(10)))==3 for j in range(9));row={}
   for j,bb in enumerate(bs):
    for sign in (-1,1):
     p=(min(i,j),max(i,j),sign)
     if p in m['id2'] and abs(sum(c[a]*bb[a] for a in range(9))+c[9]*sign)==3:add(row,m['id2'][p],48)
   lo=row.copy();add(lo,m['id1'][i],fixed-4);push(lo,0,'exchange_lower')
   hi={j:-v for j,v in row.items()};add(hi,m['id1'][i],5-fixed);push(hi,0,'exchange_upper')
 for i in range(nt):
  cap=min(49,int(F(4)/(g[i]-1))) if g[i]>1 else 49;assert cap==m['caps'][i]
  row={m['id1'][i]:cap-1}
  for sign in (-1,1):
   p=(i,i,sign)
   if p in m['id2']:add(row,m['id2'][p],-48)
  push(row,0,'same_type_capacity')
 assert rows==m['rows']

 # Form the weighted moment coefficients by ordered endpoint summation.
 coefficient_checks=0;combined=[F(0)]*m['nv'];btotal=F(0);den=data['denominator']
 for k,Z in enumerate(data['gram_factors']):
  active=list(range(nt)) if k==0 else [i for i,v in enumerate(g) if v<5]
  pos={i:j+(k==0) for j,i in enumerate(active)};d=len(active)+(k==0)
  Y=[[sum(z[i]*z[j] for z in Z) for j in range(d)] for i in range(d)]
  row=[F(0)]*m['nv'];c=F(Y[0][0]) if k==0 else F(0)
  for i in active:
   a=pos[i];row[m['id1'][i]]+=F(Y[a][a],49)*((5-g[i])/5)**k
   if k==0:row[m['id1'][i]]+=2*Y[0][a]
  for i in active:
   for j in active:
    for sign in (-1,1):
     p=(min(i,j),max(i,j),sign)
     if p not in m['id2']:continue
     t=(F(sign)-P[i][j])/5;norm=(5-g[i])*(5-g[j])/25
     h=F(1) if k==0 else t if k==1 else (9*t*t-norm)/8
     row[m['id2'][p]]+=F(48,49)*Y[pos[i]][pos[j]]*h
  primary,pc=quadratic_linear(m,k,Y);assert pc==c
  assert all(row[j]==primary.get(j,0) for j in range(m['nv']))
  coefficient_checks+=m['nv']+1
  btotal+=c/(den*den)
  for j,v in enumerate(row):combined[j]+=v/(den*den)
 allrows,upper=rows_and_caps(m)
 for field,rr in [('eq_weights',m['eq']),('inequality_weights',allrows)]:
  for j,w in data[field]:
   a,b,_=rr[j];w=F(w);btotal+=w*b
   for i,v in a.items():combined[i]+=w*v
 bound=btotal+sum(max(F(0),v)*upper[j] for j,v in enumerate(combined))
 assert bound==F(data['box_upper_bound']) and bound<F(-1,40000)

 # True eleven-point configurations provide positive controls for the
 # moment construction. Lower-minimum-four conditions are NOT imposed
 # on these smaller configurations. Each comes from an exact Schur Gram.
 controls=0
 choices=[pairs[j] for j in range(0,len(pairs),max(1,len(pairs)//36))]
 for i,j,sign in choices:
  p=[F(0)]*nt;qq=defaultdict(F)
  for mp in maps:
   a,b=mp[i],mp[j];p[a]+=F(1,2*len(maps));p[b]+=F(1,2*len(maps))
   qq[a,b,sign]+=F(1,2*len(maps));qq[b,a,sign]+=F(1,2*len(maps))
  used=[a for a,v in enumerate(p) if v]
  for k in range(3):
   M=[[F(0)]*(len(used)+(k==0)) for _ in range(len(used)+(k==0))]
   if k==0:M[0][0]=1
   for a,i0 in enumerate(used):
    aa=a+(k==0);M[aa][aa]+=p[i0]*((5-g[i0])/5)**k/2
    if k==0:M[0][aa]=M[aa][0]=p[i0]
    for b,j0 in enumerate(used):
     bb=b+(k==0)
     for sg in (-1,1):
      t=(F(sg)-P[i0][j0])/5;norm=(5-g[i0])*(5-g[j0])/25
      h=F(1) if k==0 else t if k==1 else (9*t*t-norm)/8
      M[aa][bb]+=qq[i0,j0,sg]*h/2
   assert psd(M);controls+=1
 result={'verified':True,'scope':'Independent exact implementation audit, not a second theoretical proof or Lean formalization.',
  'anchor_determinant':15360,'all_sign_columns_checked':tested,'anchor_permutations_checked':perms_tested,
  'anchor_symmetries':len(maps),'legal_two_point_schur_extensions':pair_schur,
  'allowed_pairs':len(pairs),'two_point_kernel_psd_checks':kernel_checks,
  'structural_inequalities_compared':len(rows),'weighted_affine_coefficients_compared':coefficient_checks,
  'actual_eleven_point_configs':len(choices),'averaged_empirical_psd_controls':controls,
  'exact_certificate_bound':str(bound),'general_58_decided':False,'seconds':time.monotonic()-st}
 (HERE/'independent-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 return result

if __name__=='__main__':print(json.dumps(run(),ensure_ascii=False,indent=2))
