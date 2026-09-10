"""Exploratory boundary-first exact rank reduction for the four B vertices."""
from pathlib import Path
import sys,itertools,json,time
from collections import Counter
import sympy as s
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'cycle-extension-2026-09-11'))
from verify_cycle_extension import cycle_gram,psd_rank

PARTS=[(14,),(10,4),(8,6),(6,4,4)]
def canon(B,parts):
    blocks=[];o=0
    for n in parts:
        b=tuple(i-o for i in B if o<=i<o+n);o+=n
        blocks.append((n,min(tuple(sorted((sg*i+t)%n for i in b)) for sg in (-1,1) for t in range(n))))
    # Equal cycles may be interchanged.
    blocks=sorted(blocks,key=lambda v:(-v[0],v[1]));out=[];o=0
    for n,b in blocks:out.extend(o+i for i in b);o+=n
    return tuple(out)

def placements(parts):
    ends=list(itertools.accumulate((0,)+parts))
    return sorted({canon(B,parts) for B in itertools.combinations(range(14),4)
        if all(sum(a<=v<b for v in B)%2==0 for a,b in zip(ends,ends[1:]))})

def roots(B,parts):
    o=0;groups=[]
    for n in parts:groups.append([i for i,v in enumerate(B) if o<=v<o+n]);o+=n
    out=[]
    for a,b,c in itertools.product(range(-2,3),repeat=3):
        if a+b+c!=-2:continue
        Y=s.Matrix([[2,a,b,c],[a,2,c,b],[b,c,2,a],[c,b,a,2]])
        if not psd_rank(Y)[0]:continue
        if any(any(sum(Y[j,i] for i in g) for j in range(4)) for g in groups):continue
        out.append(Y)
    return out

def run():
    st=time.monotonic();out=[];tot=Counter()
    for parts in PARTS:
        R=s.diag(*[cycle_gram(n)[0] for n in parts]);nplace=0;npair=0;admit=[]
        for B in placements(parts):
            nplace+=1;D=[i for i in range(14) if i not in B]
            for Y in roots(B,parts):
                npair+=1;X=R.copy()
                for i,u in enumerate(B):
                    for j,v in enumerate(B):X[u,v]-=Y[i,j]
                ok,rank=psd_rank(X)
                reason='nonPSD' if not ok else 'rank' if rank>11 else 'allowed'
                tot[reason]+=1
                if reason!='allowed':continue
                ZB=X.extract(B,B);okB,rB=psd_rank(ZB);assert okB
                ids=list(ZB.rref()[1]);ZI=ZB.extract(ids,ids).inv();C=X.extract(D,B)
                CF=C[:,ids];assert CF*ZI*ZB.extract(ids,range(4))==C
                K=X.extract(D,D)-CF*ZI*CF.T
                assert psd_rank(K)==(True,rank-rB)
                ns=K.nullspace()
                admit.append({'B':B,'Y':list(map(list,Y.tolist())), 'rankX':rank,'rankZB':rB,'rankK':rank-rB,
                    'D':D,'K':list(map(list,K.tolist())), 'kernel': [list(v) for v in ns]})
        print(parts,'placements',nplace,'pairs',npair,'admit',len(admit),'ranks',Counter((d['rankX'],d['rankZB'],d['rankK']) for d in admit),'s',time.monotonic()-st,flush=True)
        out.append({'parts':parts,'placements':nplace,'pairs':npair,'survivors':admit})
    res={'rows':out,'counts':dict(tot),'seconds':time.monotonic()-st}
    (P/'boundary-discovery.json').write_text(json.dumps(res,default=str,indent=2));return res
if __name__=='__main__':run()
