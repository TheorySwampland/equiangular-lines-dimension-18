"""Independent complete multinomial enumeration of the C14, k=11 gate.

No exploratory C++ outputs are used as input. Every placement is processed.
The range test is necessary for any PSD completion of the 13-space Gram.
"""
from verify_cycle_extension import balanced_words,vectors,psd3_batch,cycle_gram,psd_rank
from pathlib import Path
from math import lcm
import numpy as np,sympy as s,json,time
P=Path(__file__).resolve().parent

def run():
 st=time.monotonic();R,_=cycle_gram(14);labs=balanced_words(10);out=[]
 from itertools import combinations
 def canon(t):return min(tuple(sorted((sg*x+k)%14 for x in t)) for sg in(-1,1) for k in range(14))
 placements=sorted({canon(t) for t in combinations(range(14),4)});assert len(placements)==47
 prior={'rows':[{'B':b} for b in placements]}
 for row in prior['rows']:
  B=row['B'];D=[i for i in range(14) if i not in B];RD=R.extract(D,D);RDinv=RD.inv();den=lcm(*(int(v.q) for v in RDinv));Q=np.array(RDinv*den,dtype=np.int64)
  bound=3*den+2*100*int(np.max(abs(Q)));assert 6*bound**3<2**63
  C=np.array(R.extract(D,B),dtype=np.int64);hits=[];allcnt=0
  for low in range(0,len(labs),32768):
   l=labs[low:low+32768];W=vectors(l);E=np.matmul(np.matmul(W.transpose(0,2,1),Q),W)
   kk=E[:,(0,0,0,1,1,2),(0,1,2,1,2,2)];v=-2*kk;v[:,(0,3,5)]+=3*den
   a,x,y,c,z,d=v.T;test=psd3_batch(v)&(a*c==x*x)&(a*d==y*y)&(c*d==z*z);good=np.flatnonzero(test);allcnt+=len(good)
   for ix in good:
    WW=W[ix];L=3*den*np.eye(3,dtype=np.int64)-2*E[ix];M=WW.T@Q@C; j=next((j for j in range(3) if L[j,j]),None)
    if j is None:goodrange=not M.any()
    else:
     h=L[:,j];goodrange=all(np.all(h[i]*M[j,:]==h[j]*M[i,:]) for i in range(3))
    if goodrange:hits.append(l[ix].tolist())
  assert not hits, 'The stated range obstruction did not exclude all candidates'
  grams={}
  for lab in hits:
   W=s.Matrix(vectors(np.array(lab,dtype=np.int8)));G7=W*W.T;grams.setdefault(tuple(map(int,G7)),lab)
  downstream=[]
  for key,lab in grams.items():
   W=s.Matrix(vectors(np.array(lab,dtype=np.int8)));ZD=RD-s.Rational(2,3)*W*W.T;assert psd_rank(ZD)==(True,8)
   inds=list(ZD.rref()[1]);ZI=ZD.extract(inds,inds).inv();F=R.extract([D[i] for i in inds],B);ZBB=F.T*ZI*F
   Y=R.extract(B,B)-ZBB;valid=all(Y[i,i]==2 for i in range(4)) and all(v.q==1 for v in Y) and psd_rank(Y)[0]
   downstream.append({'labels':lab,'required_Y':list(map(list,Y.tolist())),'valid':bool(valid)})
  print(B,'energy labels',allcnt,'range labels',len(hits),'Grams',len(grams),'valid',sum(r['valid'] for r in downstream),flush=True)
  out.append({'B':B,'energy_labels':allcnt,'range_labels':len(hits),'root_Grams':len(grams),'downstream':downstream})
 assert len(out)==47
 result={'verified':True,'scope':'All C14 placements at k=11, after the axis lemma; other k and other core topologies not covered','placement_orbits':47,'balanced_words_per_placement':len(labs),'balanced_word_placement_pairs':47*len(labs),'rank_gate_surviving_placements':sum(r['energy_labels']>0 for r in out),'range_surviving_labels':sum(r['range_labels'] for r in out),'rows':out,'seconds':time.monotonic()-st}
 (P/'k11-verification.json').write_text(json.dumps(result,indent=2,default=str)+'\n');return result
if __name__=='__main__':run()
