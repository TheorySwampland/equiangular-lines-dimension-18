"""Prepare exact count equations or a weighted lattice; caches are disposable."""
from pathlib import Path
import argparse,pickle,json,sys
from fractions import Fraction as F
import numpy as np
import sympy as s
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'route-conditioning-2026-09-10'))
from integer_flag_probe import count_model
from count_lattice_probe import closest

def run(variant,stage):
 pre='hybrid-' if variant=='hybrid' else ''
 if stage=='model':
  cs,ids,sc,rows=count_model(18214)
  if pre:
   row=[0]*85;row[69]=1;rows.append(row)
  A=s.Matrix([r[:-1] for r in rows]);b=s.Matrix([-r[-1] for r in rows]);R,piv=A.row_join(b).rref()
  pickle.dump((cs,ids,sc,rows,A,b,R,piv),open(P/(pre+'count-cache.pkl'),'wb'));return
 p,K,free,R,piv,cs,ids,sc,rows=pickle.load(open(P/(pre+'small-lattice-cache.pkl'),'rb'))
 y=s.zeros(84,1);B=s.zeros(84,K.cols)
 for j,f in enumerate(free):y[f]=p[j];B[f,:]=K[j,:]
 for i,q in enumerate(piv):y[q]=R[i,-1]-sum(R[i,f]*p[j] for j,f in enumerate(free));B[q,:]=-R[i,free]*K
 assert all(v.q==1 for v in B)
 path=P/'hybrid-continuous-witness.json' if pre else P.parent/'route-conditioning-2026-09-10'/'final-witness.json'
 js=json.loads(path.read_text());target=np.array([float(F(v)/sc[ids[m,i]]) for m in range(1,8) for i,v in enumerate(js['relative_densities'][str(m)])])
 w=[max(1,round(float(c)*10**9)) for c in sc];_,U=(s.diag(*w)*B).T.lll_transform(delta=s.Rational(3,4));B=B*U.T
 z=closest(s.diag(*w)*y,s.diag(*w)*B,target*np.array(w));yy=s.diag(*[s.Rational(1,v) for v in w])*z
 assert all(v.q==1 for v in yy)
 pickle.dump((yy,B,w,target),open(P/(pre+'weighted-lattice.pkl'),'wb'))
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--variant',choices=['base','hybrid'],required=True);a.add_argument('--stage',choices=['model','weighted'],required=True);q=a.parse_args();run(q.variant,q.stage)
