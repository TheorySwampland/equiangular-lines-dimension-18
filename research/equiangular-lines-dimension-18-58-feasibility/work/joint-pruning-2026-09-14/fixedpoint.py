"""Acyclic propagation of complete anchor exclusions through all siblings."""
from geometry import *

def run(rounds=8):
 P0=positions(core());orb=orbits(P0);lookup={tuple(map(int,P0['H'][i])):k for k,(_,ids) in enumerate(orb) for i in ids}
 graphdata={}
 for k,c in [(1,2),(2,2),(3,2),(4,2),(5,2),(6,2),(7,2),(8,1),(9,1),(10,1)]:
  z=np.load(HERE/'run'/f'graph-{k}-{c}.npz');graphdata[k]=(c,z['signs'],np.array([lookup[tuple(h)] for h in z['H'][:,:18]]))
 closed={0,11};records=[];st=time.monotonic()
 for r in range(rounds):
  prior=sorted(closed);added=[]
  for k,(c,S,lab) in graphdata.items():
   if k in closed:continue
   ids=np.flatnonzero(~np.isin(lab,prior));A=S[np.ix_(ids,ids)]!=0;co=color(A);ub=max(co,default=-1)+1
   rec=dict(round=r,orbit=k,squareclass=c,prior_closed=prior,retained=ids.tolist(),vertices=len(ids),colors=co,upper=ub,closed=ub<39);records.append(rec)
   print('STEP',r,k,'forbidden',prior,'n',len(ids),'colors',ub,'CLOSED' if ub<39 else 'OPEN',flush=True)
   if ub<39:added.append(k)
  closed.update(added)
  ans=dict(initial_closed=[0,11],closed=sorted(closed),open=sorted(set(range(12))-closed),records=records,seconds=time.monotonic()-st)
  (HERE/'run'/'fixedpoint.json').write_text(json.dumps(ans,separators=(',',':'))+'\n')
  if not added:break
 return ans
if __name__=='__main__':run()
