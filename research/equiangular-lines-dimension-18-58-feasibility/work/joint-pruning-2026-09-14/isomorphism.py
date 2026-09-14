"""Find graph isomorphism proposals; every map is verified entry by entry.

A verified unlabelled compatibility-graph isomorphism transfers a clique bound.
It need not be a geometric automorphism or preserve any particular basis.
Timeouts and invariant matches alone prove nothing.
"""
from geometry import *
import multiprocessing as mp

def solve(a,b,queue):
 import networkx as nx
 G=nx.from_numpy_array(a);H=nx.from_numpy_array(b)
 labels=[dict(G.degree()),dict(H.degree())];graphs=[G,H]
 for t in range(12):
  colors=[]
  for g,lab in zip(graphs,labels):colors.append({v:(lab[v],tuple(sorted(Counter(lab[u] for u in g[v]).items()))) for v in g})
  library={c:i for i,c in enumerate(sorted(set(colors[0].values())|set(colors[1].values())))}
  new=[{v:library[c] for v,c in col.items()} for col in colors]
  if sorted(Counter(new[0].values()).items())!=sorted(Counter(new[1].values()).items()):queue.put(None);return
  same=len(set(labels[0].values()))==len(set(new[0].values()));labels=new
  if same:break
 for g,lab in zip(graphs,labels):nx.set_node_attributes(g,lab,'label')
 result=nx.vf2pp_isomorphism(G,H,node_label='label')
 queue.put(None if result is None else [int(result[i]) for i in range(len(a))])

def run(pairs=((1,2,2),(1,4,2),(3,5,2),(3,6,2),(8,9,1))):
 rows=[]
 for i,j,c in pairs:
  A=np.load(HERE/'run'/f'graph-{i}-{c}.npz')['adj'];B=np.load(HERE/'run'/f'graph-{j}-{c}.npz')['adj'];q=mp.Queue();p=mp.Process(target=solve,args=(A,B,q));st=time.monotonic();p.start()
  try:perm=q.get(timeout=20)
  except Exception:perm=None
  if p.is_alive():p.terminate()
  p.join()
  if perm is not None:
   assert len(perm)==len(A)==len(B) and sorted(perm)==list(range(len(A))) and np.array_equal(A,B[np.ix_(perm,perm)])
  row=dict(source=i,target=j,squareclass=c,certified=perm is not None,permutation=perm,seconds=time.monotonic()-st);rows.append(row);print({k:v for k,v in row.items() if k!='permutation'},flush=True)
  (HERE/'run'/'isomorphism.json').write_text(json.dumps(rows,indent=2)+'\n')
 return rows
if __name__=='__main__':run()
