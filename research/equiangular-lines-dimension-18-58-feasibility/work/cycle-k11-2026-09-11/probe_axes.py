"""Boundary-first exploration of canonical disjoint ternary axis columns."""
from pathlib import Path
import sys,itertools,json,time,math
from collections import defaultdict,Counter
import numpy as np
import sympy as s
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'cycle-extension-2026-09-11'))
from verify_cycle_extension import psd_rank,cycle_gram

def canonical_vectors(K,D,parts):
    n=len(D);vv=np.array(list(itertools.product((-1,0,1),repeat=n)),dtype=np.int64)
    ns=K.nullspace();o=0
    for length in parts:
        ns.append(s.Matrix([int(o<=i<o+length) for i in D]));o+=length
    if ns:
        M=s.Matrix.hstack(*ns).T;M=s.Matrix.hstack(*M.columnspace()) if False else M
        M=M.applyfunc(lambda x:x)
        rows=[]
        for row in M.tolist():
            den=math.lcm(*(s.denom(t) for t in row));rows.append([int(x*den) for x in row])
        good=np.all(vv@np.array(rows,dtype=np.int64).T==0,axis=1);vv=vv[good]
    oriented=[]
    for v in vv:
        nz=np.flatnonzero(v)
        if len(nz) and v[nz[0]]==1:oriented.append(v)
    return np.array(oriented,dtype=np.int64).reshape(-1,n)

def make_partitions(vv):
    # First column contains the first vertex; second contains the first uncovered.
    n=vv.shape[1];full=(1<<n)-1;support=[sum((1<<j) for j,t in enumerate(v) if t) for v in vv];by=defaultdict(list)
    for i,b in enumerate(support):by[b].append(i)
    out=[]
    for a in by:
        if not a&1:continue
        if a==full:
            out.extend((i,) for i in by[a]);continue
        rem=full^a;first=rem&-rem
        for b in by:
            if b&a or not b&first:continue
            c=rem^b
            if c==0:out.extend((i,j) for i in by[a] for j in by[b]);continue
            if c not in by:continue
            out.extend((i,j,k) for i in by[a] for j in by[b] for k in by[c])
    return out

def run():
    start=time.monotonic();data=json.load(open(P/'boundary-discovery.json'));out=[]
    for group in data['rows']:
        parts=group['parts'];res=[]
        for no,row in enumerate(group['survivors']):
            K=s.Matrix(row['K']);D=row['D'];vv=canonical_vectors(K,D,parts);pt=make_partitions(vv)
            if not pt:
                res.append({**row,'axis_columns':len(vv),'partitions':0,'hits':[]});continue
            KP=K.pinv();den=math.lcm(*(s.denom(t) for t in KP));Qi=np.array(KP*den,dtype=np.int64)
            E=vv@Qi@vv.T
            hits=[]
            maxrank=11-row['rankX']
            for ids in pt:
                e=np.zeros((3,3),dtype=np.int64)
                e[:len(ids),:len(ids)]=E[np.ix_(ids,ids)]
                L=3*den*np.eye(3,dtype=np.int64)-2*e
                a,b,c=L[0];d,f=L[1,1:];g=L[2,2]
                minors=[a*d-b*b,a*g-c*c,d*g-f*f]
                det=a*d*g+2*b*c*f-a*f*f-d*c*c-g*b*b
                if min(a,d,g,*minors,det)<0:continue
                rk=3 if det else 2 if any(minors) else 1 if any((a,d,g)) else 0
                if rk>maxrank:continue
                W=s.zeros(14,3)
                for j,idx in enumerate(ids):
                    for u,v in zip(D,vv[idx]):W[u,j]=int(v)
                Y=s.Matrix(row['Y']);R=s.diag(*[cycle_gram(n)[0] for n in parts]);Z=R-s.Rational(2,3)*W*W.T
                for i,u in enumerate(row['B']):
                    for j,v in enumerate(row['B']):Z[u,v]-=Y[i,j]
                assert psd_rank(Z)==(True,8-maxrank+rk)
                hits.append({'W':list(map(list,W.tolist())),'energy_num':e.tolist(),'denominator':int(den),'rankZ':8-maxrank+rk})
            res.append({**row,'axis_columns':len(vv),'partitions':len(pt),'hits':hits})
            print(parts,no,row['B'],'rankX',row['rankX'],'cols',len(vv),'partition',len(pt),'hits',len(hits),'s',time.monotonic()-start,flush=True)
        out.append({'parts':parts,'rows':res})
    result={'rows':out,'seconds':time.monotonic()-start}
    (P/'axes-discovery.json').write_text(json.dumps(result,default=str,indent=2))
    print('TOTAL',sum(len(r['hits']) for g in out for r in g['rows']),'s',time.monotonic()-start)
    return result
if __name__=='__main__':run()
