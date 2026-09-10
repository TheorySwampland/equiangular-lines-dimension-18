"""Exact affine integer-count lattice followed by nearest-plane proposals."""
from pathlib import Path
import json,pickle,time
from fractions import Fraction as F
import numpy as np
import sympy as sp
from integer_flag_probe import count_model
HERE=Path(__file__).resolve().parent

def run(source,out='integer-lattice-proposal.json'):
 beg=time.monotonic();js=json.loads(Path(source).read_text());T=js['triangle_count'];cs,ids,sc,rows=count_model(T);A=sp.Matrix([r[:-1] for r in rows]);b=sp.Matrix([-r[-1] for r in rows]);rank=A.rank();print('rank',rank,'seconds',time.monotonic()-beg,flush=True)
 from sympy.matrices.normalforms import hermite_normal_form
 extended=sp.eye(A.cols).col_join(A)
 HH=hermite_normal_form(extended);assert HH.shape==extended.shape
 U=HH[:A.cols,:];bottom=HH[A.cols:,:];nullity=A.cols-rank
 assert bottom[:,:nullity]==sp.zeros(A.rows,nullity)
 image=bottom[:,nullity:];coef=image.gauss_jordan_solve(b)[0]
 assert all(v.q==1 for v in coef)
 part=U[:,nullity:]*coef;K=U[:,:nullity]
 assert A*part==b and A*K==sp.zeros(A.rows,K.cols)
 print('hermite done','seconds',time.monotonic()-beg,'largest kernel digits',max(len(str(v)) for v in K),flush=True)
 # Column kernel is reduced as a row lattice. This can be rechecked exactly.
 L=K.T.lll(delta=sp.Rational(3,4));assert A*L.T==sp.zeros(A.rows,L.rows)
 print('lll done','seconds',time.monotonic()-beg,'largest basis',max(abs(v) for v in L),flush=True)
 target=np.array([float(F(v)/c) for m in range(1,8) for v,c in zip(js['relative_densities'][str(m)],[sc[ids[m,i]] for i in range(len(cs[m]['reps']))])]);Lnp=np.array(L,dtype=float);partnp=np.array(part,dtype=float).ravel()
 # Babai nearest-plane in the reduced basis; accuracy only proposes integers.
 Q,R=np.linalg.qr(Lnp.T,mode='reduced');res=Q.T@(target-partnp);coeff=np.zeros(L.rows,dtype=np.int64)
 for i in range(L.rows-1,-1,-1):coeff[i]=int(round(res[i]/R[i,i]));res[:i]-=R[:i,i]*coeff[i]
 y=part+L.T*sp.Matrix(list(map(int,coeff)));assert A*y==b
 ans={k:js[k] for k in ['N','dimension','max_points','harmonic_degree','triangle_count','class_representatives','localize','mixed_tensor4','symmetric_tensor6','scope']};ans['counts']=[int(v) for v in y];ans['relative_densities']={str(m):[str(sc[ids[m,i]]*int(y[ids[m,i]])) for i in range(len(cs[m]['reps']))] for m in cs};ans['integral_global_counts']=True;ans['exact_equations']=True;ans['nonnegative_counts']=min(y)>=0;ans['max_abs_count_perturbation']=float(max(abs(np.array(y,dtype=float).ravel()-target)));ans['seconds']=time.monotonic()-beg
 Path(out).write_text(json.dumps(ans,indent=2,default=str)+'\n');print({k:v for k,v in ans.items() if k not in ['counts','relative_densities','class_representatives']},flush=True)
 with open(HERE/'integer-lattice-cache.pkl','wb') as f:pickle.dump({'A':A,'b':b,'particular':part,'basis':L,'scale':sc,'ids':ids,'cs':cs},f)
 return ans
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('witness');p.add_argument('--out',default='integer-lattice-proposal.json');a=p.parse_args();run(a.witness,a.out)
