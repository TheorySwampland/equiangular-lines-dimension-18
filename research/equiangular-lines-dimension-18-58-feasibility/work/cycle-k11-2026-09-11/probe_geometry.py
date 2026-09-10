"""Reduce complete core candidates under the full type-preserving graph group."""
from pathlib import Path
import sys,json,itertools,time
from collections import Counter
import numpy as np
P=Path(__file__).resolve().parent

def permutations(parts,B):
    # Product of cycle dihedral groups, plus permutations of equal-sized cycles.
    ofs=[0]+list(itertools.accumulate(parts));options=[]
    for n,o in zip(parts,ofs):
        options.append([tuple(o+(sg*i+t)%n for i in range(n)) for sg in(-1,1) for t in range(n)])
    groups=[]
    for cperm in itertools.permutations(range(len(parts))):
        if any(parts[i]!=parts[j] for i,j in enumerate(cperm)):continue
        swap=[0]*14
        for i,j in enumerate(cperm):
            for t in range(parts[i]):swap[ofs[i]+t]=ofs[j]+t
        for row in itertools.product(*options):
            p=tuple(swap[i] for chunk in row for i in chunk)
            if {p[i] for i in B}==set(B):groups.append(p)
    return np.array(groups,dtype=np.int64)

def run():
    t=time.monotonic();data=json.load(open(P/'axes-discovery.json'));allout=[]
    for g in data['rows']:
        classes={}
        for n,r in enumerate(g['rows']):
            B=r['B'];Y=np.zeros((14,14),dtype=np.int64);Y[np.ix_(B,B)]=np.array(r['Y'],dtype=np.int64);ps=permutations(g['parts'],B)
            ym=Y[ps[:,:,None],ps[:,None,:]].reshape(-1,196)
            iy=min(range(len(ym)),key=lambda i:tuple(ym[i]));chosen=np.all(ym==ym[iy],axis=1);yy=tuple(map(int,ym[iy]));pps=ps[chosen]
            for h in r['hits']:
                W=np.array(h['W'],dtype=np.int64);U=W@W.T;uu=U[pps[:,:,None],pps[:,None,:]].reshape(-1,196);uumin=min(tuple(map(int,v)) for v in uu)
                key=(tuple(B),yy,uumin)
                if key not in classes:classes[key]={'parts':g['parts'],'B':B,'Y':r['Y'],'W':h['W'],'rankZ':h['rankZ'],'axis_rank':int(np.count_nonzero(np.any(W != 0, axis=0))),'label_count':0,'source_seed':n}
                classes[key]['label_count']+=1
        values=list(classes.values());allout.extend(values)
        print(g['parts'],'geometries',len(values),'ranks',Counter((v['rankZ'],v['axis_rank']) for v in values),'label',sum(v['label_count'] for v in values),'s',time.monotonic()-t,flush=True)
    for i,row in enumerate(allout):row['id']=i
    (P/'geometries.json').write_text(json.dumps(allout,indent=2));return allout
if __name__=='__main__':run()
