"""Choose an exact count-lattice point using a PSD-sensitive metric.

Floating linear algebra proposes a lattice point only. A separate complete
rational checker decides whether it is a finite-model feasibility certificate.
"""
from pathlib import Path
import sys,json,pickle,time,math
from fractions import Fraction as F
import numpy as np
import sympy as s
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'route-conditioning-2026-09-10'))
import condition_probe as c
from count_lattice_probe import closest

def run():
 st=time.monotonic();p,B,w,target=pickle.load(open(P/'hybrid-weighted-lattice.pkl','rb'))
 cs,ids,sc,*_=pickle.load(open(P/'hybrid-count-cache.pkl','rb'));scale=np.array(sc,dtype=float)
 zero=np.zeros(84);zero[69]=1
 model=c.load_model(18214,extra_equalities=[(zero,0)],mixed=True,localize=True,sym6=True)
 from frame_support import blocks
 model['blocks'].extend(np.array(B,dtype=float) for B in blocks())
 ref=target*scale;BF=np.array(B,dtype=float)*scale[:,None];delta=(target-np.array(p,dtype=float).ravel())*scale
 JJ=[];dd=[]
 for block in model['blocks']:
  M=np.einsum('v,vij->ij',ref,block);ev,U=np.linalg.eigh(M);keep=ev>max(ev[-1]*1e-12,1e-14)
  if not keep.any():continue
  V=U[:,keep]/np.sqrt(ev[keep]);D=np.einsum('ia,vij,jb->vab',V,block,V)
  JJ.append(np.einsum('vq,vij->ijq',BF,D).reshape(-1,B.cols));dd.append(np.einsum('v,vij->ij',delta,D).ravel())
 for i,x in enumerate(ref):
  if x>1e-10:JJ.append((BF[i]/x)[None]);dd.append(np.array([delta[i]/x]))
 J=np.vstack(JJ);d=np.concatenate(dd);Q,R=np.linalg.qr(J,mode='reduced');dsmall=Q.T@d
 # Exact LLL on a rounded surrogate metric. This never justifies exclusion.
 med=np.median(np.linalg.norm(R,axis=0));S=10**7/med
 approx=s.Matrix(np.rint(S*R).astype(np.int64).tolist()).T
 print('metric',J.shape,'start LLL',time.monotonic()-st,flush=True)
 _,U=approx.lll_transform(delta=s.Rational(3,4));B=B*U.T;R=R@np.array(U.T,dtype=float)
 Q2,R2=np.linalg.qr(R);dsmall=Q2.T@dsmall
 # Nearest-plane plus bounded random alternatives, all proposals are integers.
 rng=np.random.default_rng(1775);best=None
 for trial in range(1001):
  res=dsmall.copy();coef=[0]*B.cols
  for i in range(B.cols-1,-1,-1):
   a=res[i]/R2[i,i]
   if trial==0 or rng.random()<.9:coef[i]=int(round(a))
   else:coef[i]=int(np.floor(a)+(rng.random()<(a-np.floor(a))))
   res[:i]-=R2[:i,i]*coef[i]
  score=float(np.linalg.norm(R2@np.array(coef)-dsmall))
  if best is None or score<best[0]:best=(score,coef)
 y=p+B*s.Matrix(best[1]);assert all(v.q==1 for v in y)
 js=json.load(open(P/'hybrid-integer-proposal.json'));js['counts']=[int(v) for v in y]
 js['relative_densities']={str(m):[str(sc[ids[m,i]]*int(y[ids[m,i]])) for i in range(len(cs[m]['reps']))] for m in cs}
 js['metric_distance_not_certificate']=best[0];js['metric_rounding_seconds']=time.monotonic()-st
 (P/'hybrid-integer-witness.json').write_text(json.dumps(js,indent=2)+'\n')
 print('done','distance',best[0],'seconds',time.monotonic()-st,flush=True)
if __name__=='__main__':run()
