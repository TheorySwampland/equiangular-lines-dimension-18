"""Replay every decisive leaf with the pinned original C++ implementation."""
from probe import *
from math import comb
import argparse

def run(start=0,stop=440):
 source=HERE.parent/'pillar-kernel-2026-09-12'/'decision.cpp';raw=source.read_bytes();assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()=='3158224e1488f8346646d314d0db8a34c5830cf8'
 exe=HERE/'run'/'audit-decision';subprocess.run(['g++','-O3','-std=c++17',str(source),'-o',str(exe)],check=True)
 z=np.load(HERE/'run'/'graph-0-1.npz');p,po=pivots(z,1);A=z['adj'];S=z['signs'];n=len(A)
 assert len(p)==440 and np.sum(z['d']==0)==163
 keys={(tuple(v),int(e) if d else 1):i for i,(v,e,d) in enumerate(zip(z['V'],z['orient'],z['d']))}
 reflection=[keys[(tuple(v),-int(e) if d else 1)] for v,e,d in zip(z['V'],z['orient'],z['d'])]
 assert np.array_equal(A,A[np.ix_(reflection,reflection)])
 original=json.loads((HERE/'run'/'family-0-1.json').read_text());out=HERE/'run'/'audit-terminal.json'
 result=json.loads(out.read_text()) if out.exists() else dict(reflection_verified=True,positive_types=440,zero_positions=163,results={})
 for j in range(start,stop):
  v=p[j];ids=np.flatnonzero(A[v]&((z['d']==0)|(po>=j)));T=A[np.ix_(ids,ids)]
  assert digest(S[np.ix_(ids,ids)].tolist())==original['results'][str(j)]['graph_digest']
  co=color(T);ub=max(co,default=-1)+1
  if ub<38:r=dict(complete=True,found_target=False,nodes=0,method='color')
  else:
   order=sorted(range(len(T)),key=lambda i:(-int(T[i].sum()),i));T=T[np.ix_(order,order)];edges=np.argwhere(np.triu(T,1));f=HERE/'run'/'audit-instance.txt';f.write_text(f'{len(T)} {len(edges)}\n'+''.join(f'{a} {b}\n' for a,b in edges))
   r=json.loads(subprocess.run([str(exe),str(f),'38','30','5000000'],capture_output=True,text=True,check=True).stdout)
   assert r['complete'] and not r['found_target']
  assert r['nodes']==original['results'][str(j)]['search']['nodes']
  result['results'][str(j)]=r;result['complete']=len(result['results'])==440;result['nodes']=sum(t['nodes'] for t in result['results'].values());out.write_text(json.dumps(result,separators=(',',':'))+'\n')
  if j<12 or j%50==0:print('TERMINAL_AUDIT',j,ub,r['nodes'],flush=True)
 return result
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--start',type=int,default=0);ap.add_argument('--stop',type=int,default=440);a=ap.parse_args();run(a.start,a.stop)
