from color_feedback import *
base=json.loads((HERE/'run'/'color-feedback.json').read_text());P0=positions(core());orb=orbits(P0);lookup={tuple(map(int,P0['H'][i])):k for k,(_,ids) in enumerate(orb) for i in ids};closed=set(base['closed']);rows=[]
for k,c in [(1,2),(5,2),(6,2)]:
 z=np.load(HERE/'run'/f'graph-{k}-{c}.npz');lab=np.array([lookup[tuple(h)] for h in z['H'][:,:18]]);prior=sorted(closed);ids=np.flatnonzero(~np.isin(lab,prior));A=z['adj'][np.ix_(ids,ids)];best=color(A);upper=max(best,default=-1)+1;scores=[]
 for t in range(8 if upper>=39 else 0):
  co=random_color(A,50000+1000*k+t);ub=max(co,default=-1)+1;scores.append(ub)
  if ub<upper:best=co;upper=ub
  if upper<39:break
 row=dict(orbit=k,squareclass=c,prior_closed=prior,retained=ids.tolist(),vertices=len(ids),colors=best,upper=upper,trial_upper=scores,closed=upper<39);rows.append(row)
 if upper<39:closed.add(k)
 (HERE/'run'/'finish-feedback.json').write_text(json.dumps(dict(initial_closed=base['closed'],closed=sorted(closed),open=sorted(set(range(12))-closed),records=rows),separators=(',',':'))+'\n')
 print('FINAL',k,'n',len(ids),'upper',upper,'trials',scores,'closed',sorted(closed),flush=True)
