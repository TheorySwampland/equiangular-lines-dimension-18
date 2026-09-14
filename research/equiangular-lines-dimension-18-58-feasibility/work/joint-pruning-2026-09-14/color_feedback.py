"""Search for proper colorings; acceptance is exact edge verification only."""
from geometry import *
import random,argparse

def random_color(A,seed):
 rng=random.Random(seed);n=len(A);cols=[-1]*n;remain=set(range(n));seen=[0]*n;nb=[np.flatnonzero(row).tolist() for row in A];priority=[rng.random() for _ in range(n)]
 while remain:
  v=max(remain,key=lambda i:(seen[i].bit_count(),len(nb[i]),priority[i]));forbidden=seen[v];bit=(~forbidden)&(forbidden+1);c=bit.bit_length()-1
  cols[v]=c;remain.remove(v)
  for j in nb[v]:
   if cols[j]<0:seen[j]|=bit
 assert all(cols[i]!=cols[j] for i in range(n) for j in nb[i]);return cols

def run(trials=8):
 base=json.loads((HERE/'run'/'fixedpoint.json').read_text());P0=positions(core());orb=orbits(P0);lookup={tuple(map(int,P0['H'][i])):k for k,(_,ids) in enumerate(orb) for i in ids}
 closed=set(base['closed']);out=HERE/'run'/'color-feedback.json';rows=[]
 for k,c in [(1,2),(2,2),(3,2),(5,2),(6,2),(7,2),(8,1),(9,1),(10,1)]:
  z=np.load(HERE/'run'/f'graph-{k}-{c}.npz');lab=np.array([lookup[tuple(h)] for h in z['H'][:,:18]]);prior=sorted(closed);ids=np.flatnonzero(~np.isin(lab,prior));A=z['adj'][np.ix_(ids,ids)]
  best=color(A);upper=max(best,default=-1)+1;scores=[]
  for t in range(trials):
   co=random_color(A,1000*k+t);ub=max(co,default=-1)+1;scores.append(ub)
   if ub<upper:best=co;upper=ub
   if upper<39:break
  row=dict(orbit=k,squareclass=c,prior_closed=prior,retained=ids.tolist(),vertices=len(ids),colors=best,upper=upper,trial_upper=scores,closed=upper<39);rows.append(row)
  if upper<39:closed.add(k)
  out.write_text(json.dumps(dict(initial_closed=base['closed'],closed=sorted(closed),open=sorted(set(range(12))-closed),records=rows),separators=(',',':'))+'\n')
  print('COLOR_FEEDBACK',k,len(ids),'upper',upper,'trials',scores,'closed',sorted(closed),flush=True)
 return rows
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--trials',type=int,default=8);a=ap.parse_args();run(a.trials)
