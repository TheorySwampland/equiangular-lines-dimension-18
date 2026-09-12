"""Complete C12/triangle core coverage and exact extension decision.

Numeric arrays hold only integers, with explicit pre-operation overflow bounds.
Rational inverses use SymPy. A time/node-limited search is accepted ONLY when
it reports complete and no target. This is a conditional structural exclusion,
not a proof that all 58-line systems have the specified two components.
"""
from pathlib import Path
from collections import Counter
import hashlib,json,subprocess,time
import numpy as np
from triangle_pair import partitions,psd_rank_int
from cycle_triangle_completion import seeds,gram,generate,color_graph
HERE=Path(__file__).resolve().parent

def graph_hash(adj):
 return hashlib.sha256(np.packbits(adj,axis=None).tobytes()).hexdigest()

def write_graph(path,adj):
 edges=np.argwhere(np.triu(adj,1))
 path.write_text(f'{len(adj)} {len(edges)}\n'+''.join(f'{i} {j}\n' for i,j in edges))

def executable():
 path=HERE/'generated/decision';path.parent.mkdir(exist_ok=True)
 subprocess.run(['g++','-O3','-std=c++17',str(HERE/'decision.cpp'),'-o',str(path)],check=True)
 return path

def run():
 start=time.monotonic();program=executable();out=HERE/'generated';rows=[]
 all_balanced=0;passing=[];ranks=Counter()
 for c in partitions([1]*12):
  all_balanced+=1
  P=[[18*int(i==j)-9*int((i-j)%12 in (1,11))-3*int(c[i]==c[j])+1 for j in range(12)] for i in range(12)]
  assert all(sum(row)==0 for row in P)
  r=psd_rank_int([row[:-1] for row in P[:-1]])
  if r is not None:passing.append(c);ranks[r+7]+=1
 assert all_balanced==5775 and len(passing)==506
 ss=seeds();assert len(ss)==33
 for k,(colors,rank) in enumerate(sorted(ss.items())):
  G=gram(colors);basis,D,C,V,delta,sg,adj=generate(G)
  assert len(basis)==rank and psd_rank_int(G)==rank
  col=color_graph(adj);upper=max(col,default=-1)+1
  rec={'id':k,'cycle_colors':list(colors),'physical_core_rank':rank,'basis':basis,
       'inverse_denominator':D,'signature_positions':len(V),'edges':int(adj.sum())//2,
       'graph_sha256':graph_hash(adj),'static_coloring_upper':upper}
  if upper<37:
   rec.update(method='explicit_coloring',coloring=col,target37_excluded=True)
  else:
   order=sorted(range(len(adj)),key=lambda i:(-int(adj[i].sum()),i))
   A=adj[np.ix_(order,order)];p=out/f'graph-{k}.txt';write_graph(p,A)
   proc=subprocess.run([str(program),str(p),'37','300','1000000000'],check=True,capture_output=True,text=True)
   decision=json.loads(proc.stdout)
   assert decision['complete'] and not decision['found_target'],(k,decision)
   rec.update(method='complete_coloring_branch_search',ordering='descending degree, original index as tie break',decision=decision,target37_excluded=True)
  rows.append(rec);print({x:y for x,y in rec.items() if x!='coloring'},flush=True)
 result={'verified':True,'scope':'ALL negative-six-core systems containing an induced C12 in one pillar and a triangle in a distinct pillar have at most 57 lines in dimension at most18. Not all six-core systems.',
         'balanced_colorings':all_balanced,'positive_semidefinite_colorings':len(passing),'rank_histogram_before_orbits':dict(ranks),
         'core_orbits':len(ss),'core_orbit_rank_histogram':dict(Counter(ss.values())),
         'all33_target37_excluded':all(z['target37_excluded'] for z in rows),
         'results':rows,'general58_decided':False,'new_complete_parent_spectra_excluded':0,
         'source_sha256':{f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in ['verify.py','decision.cpp','cycle_triangle_completion.py','triangle_pair.py','probe.py']},
         'seconds':time.monotonic()-start}
 (HERE/'verification.json').write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':run()
