from probe import *
z=np.load(HERE/'run'/'graph-0-1.npz');S=z['signs'];p,po=pivots(z,1);v=p[0];ids=np.flatnonzero((S[v]!=0)&((z['d']==0)|(po>=0)));T=S[np.ix_(ids,ids)]
r=run_instance(T,np.zeros(len(T),int),37,5000000,15,False);print(r,flush=True)
if r['found_target']:
 extra=[v]+[int(ids[i]) for i in r['clique']];K=z['K'];H=z['H'][extra];L=S[np.ix_(extra,extra)]+5*np.eye(len(extra),dtype=np.int64);G=np.block([[K,H.T],[H,L]]).tolist()
 assert len(G)==57 and psd_rank(G)==(True,18)
 assert all(G[i][i]==5 and all(abs(G[i][j])==1 for j in range(i)) for i in range(57))
 r['gram']=G;r['geometry_verified']=True
(HERE/'run'/'positive-probe.json').write_text(json.dumps(r,indent=2)+'\n')
