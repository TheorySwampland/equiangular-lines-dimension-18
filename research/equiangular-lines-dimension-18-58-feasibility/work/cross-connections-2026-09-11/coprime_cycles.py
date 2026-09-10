"""Exact small witnesses for the coprime affine-component obstruction.

General completeness through eight points is proved in the report: any
integer unit vector yields, after switching, a graph of spectral radius <=2;
the gcd of primitive kernel-vector sums must be 1. Up to eight vertices this
forces C3+C4, C3+C4+C1, or C3+C5. No bounded CVP search is needed for that proof.
"""
from pathlib import Path
import sys,json,math
from fractions import Fraction as F
import numpy as np
import sympy as s
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'route-reset-2026-09-10'))
from local_moment_probe import classes,encode
from verify_local_moment_witness import psd_ldl
from local_tables import table,canonical

def graph(cycles,isolates=0):
 n=sum(cycles)+isolates;A=s.zeros(n);start=0
 for m in cycles:
  for i in range(m):A[start+i,start+(i+1)%m]=A[start+(i+1)%m,start+i]=1
  start+=m
 return A

def critical_graph_controls():
 counts={};seen=0
 for n in (3,4,5):
  edge=[(i,j) for i in range(n) for j in range(i+1,n)]
  for mask in range(1<<len(edge)):
   seen+=1;A=[[0]*n for _ in range(n)]
   for k,(i,j) in enumerate(edge):
    if mask>>k&1:A[i][j]=A[j][i]=1
   reached={0};todo=[0]
   while todo:
    i=todo.pop()
    for j in range(n):
     if A[i][j] and j not in reached:reached.add(j);todo.append(j)
   if len(reached)!=n:continue
   B=[[F(2*(i==j)-A[i][j]) for j in range(n)] for i in range(n)]
   ok,detail=psd_ldl(B)
   if not ok or detail['rank']==n:continue
   degrees=sorted(map(sum,A));typ='C'+str(n) if degrees==[2]*n else 'K1,4'
   assert degrees==[2]*n or (n==5 and degrees==[1,1,1,1,4])
   counts[typ]=counts.get(typ,0)+1
 assert seen==1096 and counts=={'C3':1,'C4':3,'K1,4':5,'C5':12}
 return {'all_labeled_graphs_tested':seen,'connected_PSD_singular_counts':counts}

def run():
 old=classes(7);orb8=json.loads((P/'orbits8.json').read_text());
 out=[]
 for cyc,iso,c in [([3,4],0,[-1]*3+[1]*4),([3,4],1,[-1]*3+[1]*4+[0]),([3,5],0,[2]*3+[-1]*5)]:
  A=graph(cyc,iso);n=A.rows;B=2*s.eye(n)-A;G=s.ones(n)+2*B;v=s.Matrix(c)
  assert sum(c)==1 and B*v==s.zeros(n,1) and (v.T*G*v)[0]==1
  assert psd_ldl([[F(a) for a in r]for r in G.tolist()])[0]
  mask=encode(np.array(G-5*s.eye(n),dtype=np.int64));rep,size=canonical(n,mask);i=old['reps'].index(rep) if n==7 else orb8['representatives'].index(rep)
  assert size==(old['sizes'][i] if n==7 else orb8['orbit_sizes'][i])
  out.append({'cycles':cyc,'isolates':iso,'order':n,'class_index':i,'representative':rep,'unit_coefficients':c,'coefficient_sum':1,'norm_square':1,'gram_rank':G.rank(),'gram_polynomial':str(s.factor(G.charpoly().as_expr())),
    'dimension18_extension_bound':25 if cyc==[3,4] else 24})
 assert [(r['order'],r['class_index']) for r in out]==[(7,39),(8,148),(8,238)]
 # Match the exact set without assuming the inherited eight-point index.
 tab=table()
 forbidden={r['index'] for r in tab if r['locally_psd'] and not r['admissible_for_current_test']}
 assert {r['class_index'] for r in out if r['order']==8}==forbidden
 # Only connected critical graphs of order 3..5 needed for completeness:
 # cycles and K1,4; primitive kernel sums are 3,4,5,6, respectively.
 root=[]
 for cyc in (3,4,5):
  B=2*s.eye(cyc)-graph([cyc]);assert B.rank()==cyc-1;assert B*s.ones(cyc,1)==s.zeros(cyc,1)
  root.append({'type':'C'+str(cyc),'vertices':cyc,'primitive_kernel_sum':cyc})
 A=s.zeros(5)
 for i in range(1,5):A[0,i]=A[i,0]=1
 k=s.Matrix([2,1,1,1,1]);assert (2*s.eye(5)-A)*k==s.zeros(5,1)
 root.append({'type':'K1,4','vertices':5,'primitive_kernel_sum':6})
 partitions=[]
 for i,a in enumerate(root):
  for b in root[i:]:
   if a['vertices']+b['vertices']<=8:
    partitions.append({'types':[a['type'],b['type']],'vertices':a['vertices']+b['vertices'],'gcd':math.gcd(a['primitive_kernel_sum'],b['primitive_kernel_sum'])})
 assert [(r['types']) for r in partitions if r['gcd']==1]==[['C3','C4'],['C3','C5']]
 return {'verified':True,'scope':'General gcd theorem and exact complete norm-one obstruction classification through eight points; not all possible extension obstructions','examples':out,'small_critical_components':root,'two_component_patterns':partitions,'independent_small_graph_controls':critical_graph_controls()}
if __name__=='__main__':print(json.dumps(run(),ensure_ascii=False,indent=2))
