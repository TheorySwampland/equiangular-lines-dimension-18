from probe import *
import argparse

def process(k,c,limit=5000000,start=0,stop=None):
 (HERE/'run').mkdir(exist_ok=True)
 subprocess.run(['g++','-O3','-std=c++17',str(HERE/'triangle.cpp'),'-o',str(HERE/'run'/'triangle')],check=True)
 z=np.load(HERE/'run'/f'graph-{k}-{c}.npz');S=z['signs'];lab=sorted(set(map(tuple,z['H'][:,:6].tolist())));grp=np.array([lab.index(tuple(v)) for v in z['H'][:,:6]]);p,po=pivots(z,c)
 out=HERE/'run'/f'family-{k}-{c}.json'
 result=json.loads(out.read_text()) if out.exists() else dict(orbit=k,squareclass=c,total=len(p),results={},general_exclusion=False)
 for j in range(start,len(p) if stop is None else min(stop,len(p))):
  if str(j) in result['results'] and result['results'][str(j)]['search']['complete']:continue
  v=p[j];ids=np.flatnonzero((S[v]!=0)&((z['d']==0)|(po>=j)));T=S[np.ix_(ids,ids)];coloring=color(T!=0);upper=max(coloring,default=-1)+1
  twin=len(set(bitrows(T!=0)))
  if upper<38:r=dict(complete=True,found_target=False,nodes=0,method='static_coloring')
  else:r=run_instance(T,grp[ids],38,limit,60,False);r['method']='original_graph_unpruned'
  result['results'][str(j)]=dict(pivot=j,pivot_original_id=int(z['old_ids'][v]),vertices=len(T),edges=int(np.count_nonzero(T))//2,false_twin_quotient_size=twin,colors=upper,graph_digest=digest(T.tolist()),search=r)
  result['unprocessed']=[i for i in range(len(p)) if str(i) not in result['results']]
  result['deferred']=[int(i) for i,x in result['results'].items() if not x['search']['complete']]
  result['complete']=not result['unprocessed'] and not result['deferred'];result['nodes']=sum(x['search']['nodes'] for x in result['results'].values())
  out.write_text(json.dumps(result,indent=2)+'\n')
  if j<30 or j%50==0:print('FAMILY',k,c,j,'of',len(p),'n',len(T),'twins',twin,'color',upper,r,flush=True)
 return result
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('orbit',type=int);ap.add_argument('squareclass',type=int);ap.add_argument('--limit',type=int,default=5000000);ap.add_argument('--start',type=int,default=0);ap.add_argument('--stop',type=int);a=ap.parse_args();process(a.orbit,a.squareclass,a.limit,a.start,a.stop)
