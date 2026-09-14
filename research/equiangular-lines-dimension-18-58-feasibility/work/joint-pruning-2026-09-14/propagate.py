"""Feed fully excluded first-anchor orbits back into EVERY sibling graph.

For a fixed C12 core, any point of a hypothetical 58 set itself defines a
first-anchor branch. A fully excluded anchor orbit is consequently forbidden
for every other point, independently of which anchor was processed first.
"""
from geometry import *
from probe import run_instance,pivots

def run():
 P0=positions(core());orbs=orbits(P0);lookup={tuple(map(int,P0['H'][i])):k for k,(_,ids) in enumerate(orbs) for i in ids}
 rows=[]
 for k,c in [(1,2),(2,2),(3,2),(4,2),(5,2),(6,2),(7,2),(8,1),(9,1),(10,1)]:
  z=np.load(HERE/'run'/f'graph-{k}-{c}.npz');lab=np.array([lookup[tuple(h)] for h in z['H'][:,:18]])
  allowed=np.flatnonzero(~np.isin(lab,[0,11]));T=z['signs'][np.ix_(allowed,allowed)];col=color(T!=0)
  groups=sorted(set(map(tuple,z['H'][:,:6].tolist())));grp=np.array([groups.index(tuple(h)) for h in z['H'][allowed,:6]])
  ub=max(col,default=-1)+1
  r=dict(complete=(ub<39),found_target=False,nodes=0,method='color_only')
  row=dict(orbit=k,squareclass=c,source_vertices=len(lab),remaining_vertices=len(allowed),removed_orbit_histogram=dict(Counter(map(int,lab[np.isin(lab,[0,11])]))),colors=ub,search=r)
  rows.append(row);print('PROPAGATE',row,flush=True)
  np.savez_compressed(HERE/'run'/f'propagated-{k}-{c}.npz',signs=T,group=grp,old_ids=allowed,colors=col)
  (HERE/'run'/'propagation.json').write_text(json.dumps(dict(forbidden_anchor_orbits=[0,11],results=rows),indent=2)+'\n')
if __name__=='__main__':run()
