"""Read frozen compact local data; canonicalize individual masks without caches."""
import json
from pathlib import Path
P=Path(__file__).resolve().parent

def table():
 raw=json.loads((P/'eight-point-table.json').read_text());out=[]
 for idx,(mask,ok,children,unit) in enumerate(raw['rows']):
  c=[0]*54
  for j,n in children:c[j]=n
  r={'index':idx,'mask':mask,'locally_psd':bool(ok),'seven_subsets':c,'admissible_for_current_test':bool(ok and idx not in (148,238))}
  if unit is not None:r['new_odd_unit']=unit
  out.append(r)
 return out

def canonical(m,mask):
 edges=[(i,j) for i in range(1,m) for j in range(i+1,m)]
 def bit(i,j):
  if not i or not j or i==j:return 0
  return 1<<edges.index(tuple(sorted((i,j))))
 generators=[]
 for k in range(m-1):
  p=list(range(m));p[k],p[k+1]=p[k+1],p[k]
  generators.append([bit(p[i],p[j])^bit(p[0],p[i])^bit(p[0],p[j]) for i,j in edges])
 seen={mask};queue=[mask]
 for x in queue:
  for rows in generators:
   y=sum(((x&r).bit_count()%2)<<i for i,r in enumerate(rows))
   if y not in seen:seen.add(y);queue.append(y)
 return min(seen),len(seen)
