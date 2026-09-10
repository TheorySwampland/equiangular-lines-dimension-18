"""Exact replay of the hybrid study; no optimization or spectral list is used.

The saved witnesses certify only the explicitly stated finite models. They
are not line systems. Both are rejected by separately proved necessities.
"""
from pathlib import Path
import sys,json,tempfile,time,hashlib,math
from fractions import Fraction as F
from itertools import combinations
import numpy as np
import sympy as s
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'route-conditioning-2026-09-10'))
import condition_exact as old
from local_moment_probe import classes,matrix,edges,encode
from verify_local_moment_witness import psd_ldl
from frame_support import check as support_check,coefficients
from prefix_interlacing import interval_eval,patterns
from bernstein_certificate import run as bernstein_check


def coefficient_prefix(moments):
 a=[F(1)]
 for k in range(1,8):a.append(-sum(a[k-i]*moments[i] for i in range(1,k+1))/k)
 return [a[k]*F(2,2**k) for k in range(8)]


def short_certificate(prefix):
 assert prefix[:6]==[2,-7,-4,43,-74,59]
 x=s.symbols('x');leading=sum(a*x**(17-i) for i,a in enumerate(prefix[:6]))
 U=s.Poly(s.diff(leading,x,11)/math.factorial(11),x);D=s.Poly(U.diff().as_expr()/12,x)
 assert D.count_roots(-s.oo,s.oo)==5
 cells=[(F(2901787,10**7),F(2901788,10**7),-1,1),(F(3234933,10**7),F(3234934,10**7),1,-1)]
 assert D.count_roots(cells[0][1],cells[1][0])==0
 checks=[]
 for a,b,sa,sb in cells:
  assert s.sign(D.eval(a))==sa and s.sign(D.eval(b))==sb
  assert D.count_roots(a,b)==1
  lo,hi=interval_eval(U.all_coeffs(),(a,b));assert 15<lo<=hi<16
  checks.append({'critical_interval':[str(a),str(b)],'derivative_endpoint_signs':[sa,sb],'U_lower':str(lo),'U_upper':str(hi)})
 return {'verified':True,'prefix':prefix[:6],'next_integer_coefficient_impossible':True,'necessary_open_interval':[-16,-15],'U_coefficients':list(map(int,U.all_coeffs())),'critical_checks':checks}


def unit_certificate():
 H=6*s.eye(7)-s.ones(7)
 for i,j in [(0,1),(2,3)]:H[i,j]=H[j,i]=1
 z=s.ones(7,1);x=s.symbols('x')
 assert (z.T*H*z)[0]==1
 assert H.charpoly(x).as_expr()==s.expand(x*(x-4)**2*(x-6)**2*(x-7)*(x-8))
 cs=classes(7);idx=int(cs['ids'][encode(np.array(H-s.diag(*H.diagonal()),dtype=int))])
 assert idx==39 and cs['reps'][idx]==1775
 return {'verified':True,'points':7,'class_index':idx,'mask':1775,'unit_coefficients':[1]*7,'gram':list(map(list,H.tolist())),'gram_eigenvalues':[0,4,4,6,6,7,8],'dimension18_extension_bound':25}


def trace_controls():
 checks=[]
 for N,mask in [(8,0),(8,1),(9,1)]:
  S=matrix(N,mask);G=S+5*np.eye(N,dtype=np.int64)
  assert psd_ldl([[F(int(v)) for v in r] for r in G])[0]
  cs={m:classes(m) for m in range(1,8)};vals=[]
  for m,c in cs.items():
   counts=[0]*len(c['reps'])
   for A in combinations(range(N),m):counts[int(c['ids'][encode(S[np.ix_(A,A)])])]+=1
   vals.extend(F(count*(1<<len(edges(m))),math.comb(N,m)*size) for count,size in zip(counts,c['sizes']))
  coef=coefficients(N=N,dimension=18);actual=s.Matrix(G)-16*s.eye(N)
  for k in range(8):
   by_flags=sum(c*v for c,v in zip(coef[k],vals))
   directly=s.trace(actual**k)+(18-N)*(-16)**k
   assert by_flags==directly
  checks.append({'N':N,'mask':mask,'exact_trace_identities':8,'support_bound_not_applied_to_this_smaller_N':True})
 return checks


def run():
 start=time.monotonic();assert 65**18 < 18**18*2**34;raw=(P/'count-witnesses.json').read_bytes();data=json.loads(raw);cs={m:classes(m) for m in range(1,8)}
 assert data['class_representatives']=={str(m):c['reps'] for m,c in cs.items()}
 out={}
 for name,y in data['counts'].items():
  assert len(y)==84 and all(isinstance(v,int) and v>=0 for v in y)
  offset=0;vals={}
  for m,c in cs.items():
   row=y[offset:offset+len(c['reps'])];offset+=len(row)
   assert sum(row)==math.comb(59,m)
   vals[str(m)]=[str(F(count*(1<<len(edges(m))),math.comb(59,m)*size)) for count,size in zip(row,c['sizes'])]
  js={'N':59,'dimension':18,'max_points':7,'harmonic_degree':8,'triangle_count':18214,'localize':True,'mixed_tensor4':True,'symmetric_tensor6':True,'frame_localizing':True,'scope':'Specified finite pseudomoment model, NOT actual lines','class_representatives':data['class_representatives'],'relative_densities':vals}
  with tempfile.TemporaryDirectory() as tmp:
   path=Path(tmp)/'witness.json';path.write_text(json.dumps(js));check=old.check(path);sp=support_check(path)
  prefix=coefficient_prefix(list(map(F,sp['moments'])));assert all(a.denominator==1 for a in prefix);prefix=list(map(int,prefix))
  match=sum(tuple(a%4 for a in prefix)==pat[:8] for pat in patterns())
  out[name]={'global_counts_nonnegative_integers':True,'global_count_variables':84,'base_model_verified':check['verified'],'base_psd_blocks':check['total_psd_blocks'],'integer_inequalities_checked':check['integer_inequalities_checked'],'exact_triangle_variance':check['exact_triangle_variance'],'forbidden_7_point_count':y[69],'frame_support_passes':sp['passes'],'moments':sp['moments'],'simple_support_plus_slack':sp['simple_plus_slack'],'F_prefix':prefix,'mod4_prefix_completions':match}
  if name=='base_integer':assert y[69]==504 and not sp['passes'] and F(sp['simple_plus_slack'])==-15428868
  else:
   assert name=='hybrid_integer' and y[69]==0 and sp['passes'] and match>0
   out[name]['total_psd_blocks']=check['total_psd_blocks']+2
   out[name]['short_prefix_obstruction']=short_certificate(prefix)
 result={'verified':True,'scope':'Finite-model feasibility and independent local/prefix obstructions; no new complete 59-line proof','base_commit':'31f0244c4724c8b6aed570901d132e57eb6eca85','input_sha256':hashlib.sha256(raw).hexdigest(),'integer_amgm_check':True,'witnesses':out,'odd_unit_obstruction':unit_certificate(),'rational_only_prefix_certificate':bernstein_check(),'independent_trace_controls':trace_controls(),'environment':{'python':sys.version.split()[0],'numpy':np.__version__,'sympy':s.__version__},'seconds':time.monotonic()-start}
 (P/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,default=int)+'\n');print(json.dumps(result,ensure_ascii=False,indent=2,default=int));return result
if __name__=='__main__':run()
