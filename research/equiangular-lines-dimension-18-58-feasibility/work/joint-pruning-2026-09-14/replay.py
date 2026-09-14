"""Cache-free replay of the complete conditional C12 exclusion.

Only certificate.json supplies a topological order and proposed coloring seeds.
Every graph and coloring is rebuilt, and all 440 basis leaves are re-decided.
The certificate's success flags and old run summaries are never trusted.
"""
from geometry import *
from color_feedback import random_color
import argparse,subprocess,platform
BASE='81ddee9aeada3ad9e2a564d77a5d6e94a8d97458'

def check_sources():
 files={'route-review-2026-09-12/exact.py':'6c0bfd88aa517947972d5dec03f4c912be76cf91','route-review-2026-09-12/completion.py':'6ad86613990ca9269260b221ca4040c87fa53549','route-review-2026-09-12/construction.py':'b36e6a7cf4a620e6afe0b4d9558d8facb506da59','pillar-kernel-2026-09-12/decision.cpp':'3158224e1488f8346646d314d0db8a34c5830cf8'}
 for f,sha in files.items():
  b=(HERE.parent/f).read_bytes();assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==sha
 return files

def original_decision(A,target,exe,out):
 n=len(A);order=sorted(range(n),key=lambda i:(-int(A[i].sum()),i));A=A[np.ix_(order,order)];edges=np.argwhere(np.triu(A,1))
 f=out/'instance.txt';f.write_text(f'{n} {len(edges)}\n'+''.join(f'{i} {j}\n' for i,j in edges))
 r=json.loads(subprocess.run([str(exe),str(f),str(target),'60','5000000'],capture_output=True,text=True,check=True).stdout)
 if r['found_target']:
  q=r['clique'];assert len(q)==target and len(set(q))==target and all(A[i,j] for i in q for j in q if i!=j)
 return r

def controls(exe,out):
 import construction,completion,exact,itertools,random
 W,G=construction.build();B=exact.submatrix(G,construction.BASIS);V,C,D,adj=completion.sphere(B);lookup={tuple(v):i for i,v in enumerate(V)};ids={}
 for j in range(57):
  if j in construction.BASIS:continue
  v=[G[i][j] for i in construction.BASIS];v=[a*v[0] for a in v];ids[j]=lookup[tuple(v)]
 assert len(ids)==39 and all(adj[a]>>b&1 for a in ids.values() for b in ids.values() if a!=b)
 extra=[ids[j] for j in construction.EXTRA_CORE];mask=(1<<len(V))-1
 for i in extra:mask&=adj[i]
 allowed=[i for i in range(len(V)) if mask>>i&1];rows,order=completion.reorder(adj,allowed);seed=[order.index(v) for j,v in ids.items() if j not in construction.EXTRA_CORE]
 mc,nodes=completion.maximum_clique(rows,seed);assert len(rows)==99 and len(mc)==33
 rng=random.Random(58180914);cases=0
 for n in range(1,10):
  for _ in range(12):
   A=np.zeros((n,n),bool)
   for i in range(n):
    for j in range(i):A[i,j]=A[j,i]=rng.random()<0.5
   target=rng.randint(1,n);truth=any(all(A[i,j] for i,j in itertools.combinations(q,2)) for q in itertools.combinations(range(n),target));r=original_decision(A,target,exe,out)
   assert r['complete'] and r['found_target']==truth;cases+=1
 return dict(actual_57_gram=True,rank=18,positive_basis_clique=39,fixed24_graph=99,fixed24_maximum=33,fixed24_nodes=nodes,brute_force_graphs=cases)

def run(out):
 out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True);st=time.monotonic();cert=json.loads((HERE/'certificate.json').read_text());assert cert['baseline']==BASE
 report=dict(baseline=BASE,complete=False,general_58_decided=False,actual_58_constructed=False,source_blobs=check_sources(),initial_graphs=[],basis_leaves=[],feedback=[],environment=dict(python=platform.python_version(),numpy=np.__version__,sympy=sp.__version__))
 def save():
  report['seconds']=time.monotonic()-st;(out/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
 save();exe=out/'decision';subprocess.run(['g++','-O3','-std=c++17',str(HERE.parent/'pillar-kernel-2026-09-12'/'decision.cpp'),'-o',str(exe)],check=True)
 report['controls']=controls(exe,out);print('CONTROLS',report['controls'],flush=True);save()
 K=core();P0=positions(K);orb=orbits(P0);assert len(orb)==12 and len(P0['H'])==1594 and all(P0['d']>0)
 lookup={tuple(map(int,P0['H'][i])):k for k,(_,ids) in enumerate(orb) for i in ids};open_graphs={};closed=set()
 for k,(_,anchors) in enumerate(orb):
  K1=extend(K,P0['H'][anchors[0]]);P=positions(K1);assert P['rank']==17;Q=graph(P);cl=classes(Q['d']);remaining=[]
  for c in sorted(set(map(int,cl))-{0}):
   ids=np.flatnonzero((cl==0)|(cl==c));A=Q['adj'][np.ix_(ids,ids)];co=color(A);upper=max(co,default=-1)+1
   report['initial_graphs'].append(dict(orbit=k,squareclass=c,vertices=len(A),upper=upper,closed=upper<39))
   if upper>=39:
    remaining.append(c);open_graphs[k]=dict(c=c,adj=A,V=Q['V'][ids],d=Q['d'][ids],orient=Q['orient'][ids],H=Q['H'][ids],old_ids=ids)
  assert len(remaining)<=1
  if not remaining:closed.add(k)
 assert len(report['initial_graphs'])==99 and sum(x['closed'] for x in report['initial_graphs'])==88 and closed=={11};save()
 z=open_graphs[0];A=z['adj'];p=[i for i in range(len(A)) if z['d'][i]>0 and z['orient'][i]>0];p.sort(key=lambda i:(-int(A[i].sum()),-int(z['d'][i]),int(z['old_ids'][i])))
 types={tuple(z['V'][i]):j for j,i in enumerate(p)};po=np.array([types.get(tuple(v),-1) for v in z['V']]);assert len(p)==440
 for j,v in enumerate(p):
  ids=np.flatnonzero(A[v]&((z['d']==0)|(po>=j)));T=A[np.ix_(ids,ids)];co=color(T);ub=max(co,default=-1)+1
  r=dict(complete=True,found_target=False,nodes=0,method='color') if ub<38 else original_decision(T,38,exe,out)
  report['basis_leaves'].append(dict(pivot=j,vertices=len(T),upper=ub,result=r));save()
  if not r['complete'] or r['found_target']:raise RuntimeError('Bootstrap not certified; no C12 exclusion')
  if j%50==0:print('BASIS',j,r['nodes'],flush=True)
 closed.add(0)
 for step in cert['steps']:
  k=step['orbit'];prior=set(step['prior_closed']);assert prior<=closed and k not in closed;z=open_graphs[k];assert z['c']==step['squareclass']
  ids=[i for i,h in enumerate(z['H'][:,:18]) if lookup[tuple(h)] not in prior];T=z['adj'][np.ix_(ids,ids)];co=color(T) if step['seed'] is None else random_color(T,step['seed']);upper=max(co,default=-1)+1
  assert len(ids)==step['vertices'] and upper==step['upper'] and upper<39
  assert digest(ids)==step['retained_digest'] and digest(co)==step['color_digest']
  report['feedback'].append(dict(orbit=k,prior_closed=sorted(prior),vertices=len(ids),upper=upper));closed.add(k);save();print('CLOSED',k,len(ids),upper,flush=True)
 assert closed==set(range(12));report['complete']=True;report['closed_anchor_orbits']=sorted(closed);report['basis_nodes']=sum(x['result']['nodes'] for x in report['basis_leaves']);report['scope']='No 58 lines in R^18 of angle 1/5 containing a negative six-core and a C12 in one pillar';report['spectral_frontier_replayed']=False;save();print('PASS',report['basis_nodes'],report['seconds'],flush=True)
 return report
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,default=HERE/'replay-output');a=ap.parse_args();run(a.out)
