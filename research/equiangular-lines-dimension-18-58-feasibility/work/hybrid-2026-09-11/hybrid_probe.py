"""Numerical proposal: existing joint moments plus an odd unit obstruction.

No floating solver status is a nonexistence certificate.
"""
from pathlib import Path
import sys,pickle,json,time
import numpy as np
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'route-conditioning-2026-09-10'))
import condition_probe as p

def run(T=18214):
 st=time.monotonic();zero=np.zeros(84);zero[69]=1
 m=p.load_model(T,extra_equalities=[(zero,0)],mixed=True,localize=True,sym6=True)
 keep=(np.max(abs(m['LD']),axis=1)>1e-10)|(abs(m['L0'])>1e-10)
 m['LD']=m['LD'][keep];m['L0']=m['L0'][keep]
 from frame_support import blocks
 import scipy.linalg as la
 for sign,B0 in zip((1,-1),blocks(18)):
  B=np.array(B0,dtype=float);C=np.concatenate([np.einsum('v,vij->ij',m['x0'],B)[None],np.einsum('vz,vij->zij',m['Z'],B)])
  m['blocks'].append(B);m['names'].append(['frame_support',sign]);m['mats'].append(C)
 cuts=[];start=None;logs=[]
 for stage in range(10):
  w,trace=p.phase_one(m,cuts,start);x=m['x0']+m['Z']@w[:-1]
  bad,worst,total=p.integer_separate(m,x)
  logs.append({'stage':stage,'trace':trace,'worst_integer_slack':worst,'violated_integer_groups':len(bad)})
  result={'T':T,'triangle_count':T,'forbidden_mask':1775,'forbidden_global_index':69,'x':x.tolist(),'margin':float(w[-1]),'stage':stage,'logs':logs,'localize':True,'mixed_tensor4':True,'symmetric_tensor6':True,'seconds':time.monotonic()-st,'status':'candidate' if w[-1]>0 and not bad else 'numerical_unresolved'}
  (P/'hybrid-probe.json').write_text(json.dumps(result,indent=2)+'\n')
  print('STAGE',stage,'margin',w[-1],'bad',len(bad),flush=True)
  if not bad or w[-1]<-1e-8:break
  cuts.extend(t[1] for t in bad[:100]);start=w
 return result
if __name__=='__main__':print(run()['status'])
