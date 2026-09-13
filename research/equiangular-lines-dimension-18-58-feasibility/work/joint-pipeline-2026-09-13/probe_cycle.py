from common_matrix import *
import time,json,hashlib

def key(h):
    h=list(map(int,h));s=[1,1,1,-1,-1,-1];q=sum(a*b for a,b in zip(h[:6],s))
    if q<0:h=[-x for x in h];q=-q
    if q==6:
        assert h[6:]==[1]*12
        return ('same',)
    assert q==2 and h[6:].count(-1)==4
    c=h[6:]
    return ('other',)+min(tuple(c[(a+e*j)%12] for j in range(12)) for a in range(12) for e in (-1,1))

def run():
    t=time.monotonic();G=cycle_core();P=positions(G);orbits={}
    for i,h in enumerate(P['H']):orbits.setdefault(key(h),[]).append(i)
    print('orbit_sizes',len(orbits),[(list(k),len(v)) for k,v in sorted(orbits.items())],flush=True)
    result=[]
    for a,(k,ids) in enumerate(sorted(orbits.items())):
        st=time.monotonic();i=ids[0];G1=extend(G,P['H'][i]);P1=positions(G1);Q=graph(P1);col=greedy_coloring(Q['adj']);ub=max(col,default=-1)+1
        row=dict(id=a,key=k,orbit_size=len(ids),anchor_signature=P['H'][i].tolist(),anchor_residual_numerator=int(P['d'][i]),D=P['D'],rank=P1['rank'],vertices=len(col),edges=int(Q['adj'].sum())//2,colors=ub,closed=ub<39,seconds=time.monotonic()-st)
        result.append(row);print(row,flush=True)
        np.savez_compressed(HERE/f'cycle-graph-{a}.npz',adj=Q['adj'],V=Q['V'],d=Q['d'],orient=Q['orient'],H=Q['H'])
        (HERE/'cycle-probe.json').write_text(json.dumps(dict(positions=len(P['V']),orbits=len(orbits),results=result,seconds=time.monotonic()-t),indent=2)+'\n')
if __name__=='__main__':run()
