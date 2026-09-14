from probe import *
z,S,grp,_=prepare(0,1);p,po=pivots(z,1)
rows=[]
for j in (26,27,0,19):
 v=p[j];ids=np.flatnonzero((S[v]!=0)&((z['d']==0)|(po>=j)));T=S[np.ix_(ids,ids)].copy();bad=(grp[ids]==grp[v])&(S[v,ids]==-1);T[(T==-1)&bad[:,None]&bad[None,:]]=0
 for cuts in ((True,) if j in (26,27) else (False,True)):
  r=run_instance(T,grp[ids],38,300000 if j in (26,27) else 5000000,20,cuts);row=dict(pivot=j,cuts=cuts,search=r);rows.append(row);print(row,flush=True)
 (HERE/'run'/'deeper.json').write_text(json.dumps(rows,indent=2)+'\n')
 np.savez_compressed(HERE/'run'/f'pivot-{j}.npz',signs=T,group=grp[ids],ids=ids)
