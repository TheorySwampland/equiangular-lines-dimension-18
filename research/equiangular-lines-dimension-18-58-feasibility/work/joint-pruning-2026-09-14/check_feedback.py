"""Check the acyclic implication chain and every coloring edge, from raw graphs."""
from color_feedback import *

def run():
 g=json.loads((HERE/'run'/'geometry.json').read_text());assert len(g['rows'])==12
 family=json.loads((HERE/'run'/'family-0-1.json').read_text());assert family['complete'] and len(family['results'])==440
 assert all(r['search']['complete'] and not r['search']['found_target'] for r in family['results'].values())
 assert sum(x['square_class'] is not None for o in g['rows'] for x in o['groups'])==99
 initial=[]
 for o in g['rows']:
  for x in o['groups']:
   if x['colors']<39:initial.append((o['orbit'],x['square_class']))
 assert len(initial)==88 and all(o==11 for o in set(range(12))-set(k for k,c in [(r['orbit'],g['square_class']) for r in g['rows'] for g in r['groups'] if g['colors']>=39]))
 P0=positions(core());orb=orbits(P0);lookup={tuple(map(int,P0['H'][i])):k for k,(_,ids) in enumerate(orb) for i in ids}
 recs=[]
 for f in ('fixedpoint.json','color-feedback.json','finish-feedback.json'):
  recs.extend(x for x in json.loads((HERE/'run'/f).read_text())['records'] if x['closed'])
 assert [r['orbit'] for r in recs]==[4,2,3,7,8,9,10,1,5,6]
 closed={0,11};steps=[];pairs=0
 for r in recs:
  prior=set(r['prior_closed']);assert prior<=closed and r['orbit'] not in closed
  z=np.load(HERE/'run'/f"graph-{r['orbit']}-{r['squareclass']}.npz");labs=[lookup[tuple(h)] for h in z['H'][:,:18]]
  ids=[i for i,a in enumerate(labs) if a not in prior];assert ids==r['retained'];A=z['adj'][np.ix_(ids,ids)];co=r['colors'];assert len(co)==len(ids) and min(co,default=0)>=0
  assert max(co,default=-1)+1<39
  for i in range(len(A)):
   for j in range(i):
    assert not A[i,j] or co[i]!=co[j];pairs+=1
  seed=None
  if co!=color(A):
   seeds=[1000*r['orbit']+t for t in range(8)]+[50000+1000*r['orbit']+t for t in range(8)]
   seed=next(s for s in seeds if random_color(A,s)==co)
  steps.append(dict(orbit=r['orbit'],squareclass=r['squareclass'],prior_closed=sorted(prior),vertices=len(ids),upper=max(co,default=-1)+1,seed=seed,retained_digest=digest(ids),color_digest=digest(co)))
  closed.add(r['orbit'])
 assert closed==set(range(12))
 cert=dict(schema=1,baseline='81ddee9aeada3ad9e2a564d77a5d6e94a8d97458',initial_closed=[0,11],steps=steps,complete_C12_exclusion=True,general_58_decided=False,actual_58_constructed=False)
 (HERE/'certificate.json').write_text(json.dumps(cert,indent=2)+'\n')
 out=dict(closed=sorted(closed),coloring_pairs_checked=pairs,acyclic=True,steps=steps)
 (HERE/'run'/'audit-feedback.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2),flush=True)
 return out
if __name__=='__main__':run()
