"""Exactly recover a rational eight-point extension; try integer counts separately."""
import json,time,math
from pathlib import Path
import sympy as s
import numpy as np
from scipy.optimize import milp,LinearConstraint,Bounds
P=Path(__file__).resolve().parent

def run(integer_seconds=0):
 st=time.monotonic();d=json.loads((P/'hypermetric-probe.json').read_text());y=json.loads((P.parent/'hybrid-2026-09-11'/'count-witnesses.json').read_text())['counts']['hybrid_integer']
 support=d['witness_extensions']['hybrid_integer']['support'];tab={r['index']:r for r in d['rows']};A=s.Matrix([tab[i]['seven_subsets'] for i in support]).T;b=s.Matrix([52*v for v in y[30:]])
 w,par=A.gauss_jordan_solve(b);assert par.rows==0 and all(z>=0 for z in w) and A*w==b;assert sum(w)==math.comb(59,8)
 cert={'verified':True,'meaning':'Rational global eight-point marginal extension, not a line configuration and not full eight-point SDP','support_indices':support,'counts':list(map(str,w)),'count_sum':str(sum(w)),'rational_seconds':time.monotonic()-st}
 (P/'eight-point-extension.json').write_text(json.dumps(cert,indent=2)+'\n')
 valid=[r for r in d['rows'] if r['admissible_for_current_test']];An=np.array([r['seven_subsets'] for r in valid],float).T;bn=np.array(b,dtype=float).ravel()
 # Feasibility only; timeout is never interpreted as impossibility.
 if integer_seconds<=0:
  print('rational extension verified');return cert
 t=time.monotonic();res=milp(np.zeros(len(valid)),integrality=np.ones(len(valid)),bounds=Bounds(0,np.inf),constraints=LinearConstraint(An,bn,bn),options={'time_limit':integer_seconds})
 incert={'status':int(res.status),'message':res.message,'seconds':time.monotonic()-t,'verified':False}
 if res.x is not None:
  z=np.rint(res.x).astype(np.int64);AA=np.array(An,dtype=np.int64);bb=np.array(bn,dtype=np.int64)
  if np.all(z>=0) and np.array_equal(AA@z,bb):
   incert.update({'verified':True,'meaning':'Integer marginal counts, not a line configuration','support_indices':[r['index'] for r,c in zip(valid,z) if c],'counts':[int(c) for c in z if c],'count_sum':int(sum(z))})
 (P/'eight-point-integer-attempt.json').write_text(json.dumps(incert,indent=2)+'\n');print(cert['verified'],incert)
if __name__=='__main__':
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument('--integer-seconds',type=float,default=0);a=ap.parse_args();run(a.integer_seconds)
