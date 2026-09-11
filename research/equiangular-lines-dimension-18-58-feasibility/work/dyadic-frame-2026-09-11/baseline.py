"""Compact exact reconstruction of the 28 integer parents and four old exclusions.

The new two-parent theorem and ID20 are separate. No prior archive is read.
This checks the finite input of prior-proof-6.md and prior-proof-27.md; the
written geometric proof of ID27 remains essential.
"""
from fractions import Fraction as F
from itertools import product, combinations
from math import prod, ceil, floor, isqrt
from pathlib import Path
import json
from verify import poly_roots, conv, evaluate, solve, odd_norm_form, dot


def integer_parents():
    out=[]
    for n4,n3,n2 in product(range(2),range(3),range(6)):
        n1=21-16*n4-9*n3-4*n2
        if n1<0 or n1+n2+n3+n4>18:continue
        ns=[n1,n2,n3,n4]
        for neg in product(*(range(n+1) for n in ns)):
            if sum((j+1)*(n-2*b) for j,(n,b) in enumerate(zip(ns,neg)))!=1:continue
            m=[0]*9;m[4]=18-sum(ns)
            for j,(n,b) in enumerate(zip(ns,neg),1):m[4-j]=b;m[4+j]=n-b
            out.append(m)
    out.sort();assert len(out)==len({tuple(v) for v in out})==28
    return out


def types(mults):
    ts=[-8]+[t for t,m in zip(range(-4,5),mults) if m]
    ms=[40]+[m for m in mults if m];e=len(ts);pol=poly_roots(ts)
    fixed=[2,2*pol[1]-11,89-11*pol[1]+2*pol[2]]
    den=[2*prod(t-u for j,u in enumerate(ts) if j!=i) for i,t in enumerate(ts)]
    q=[poly_roots(ts[:i]+ts[i+1:]) for i in range(e)]
    vertices=[]
    for ids in combinations(range(e),3):
        w=solve([[1]*3,[ts[i] for i in ids],[ts[i]**2 for i in ids]],[1,F(-11,2),F(89,2)])
        if min(w)<0:continue
        v=[2*sum(w[j]*q[i][k] for j,i in enumerate(ids)) for k in range(e)]
        assert v[:3]==fixed;vertices.append(v)
    box=[(ceil(min(v[j] for v in vertices)),floor(max(v[j] for v in vertices))) for j in range(3,e)]
    forced=poly_roots([t for t,m in zip(ts,ms) for _ in range(m-1)])
    residue={r for r in product(range(4),repeat=e-3) if odd_norm_form(conv(forced,fixed+list(r)))}
    out=[];weights=[]
    for tail in product(*(range(a,b+1) for a,b in box)):
        if tuple(t%4 for t in tail) not in residue:continue
        h=fixed+list(tail);w=[F(evaluate(h,t),d) for t,d in zip(ts,den)]
        if min(w)<0:continue
        out.append(h);weights.append(w)
    target=[2*sum(m*q[i][j] for i,m in enumerate(ms)) for j in range(e)]
    return ts,ms,out,weights,target,box


def squarefree(n):
    assert n>0
    out=1;p=2
    while p*p<=n:
        e=0
        while n%p==0:n//=p;e+=1
        if e%2:out*=p
        p+=1
    return out*n


def run():
    if not __debug__:raise RuntimeError('Do not use -O')
    parents=integer_parents();result={}
    for ID in (5,6,12,27):
        ts,ms,hs,ws,target,box=types(parents[ID]);spec=[(2*t+11,m) for t,m in zip(ts,ms)]
        rec={'spectrum':spec,'deletion_type_count':len(hs),'coefficient_box':box,'types':hs,'target':target}
        if ID==5:
            assert hs==[[2,1,-11,4],[2,1,-11,8]] and target[-1]==176
            assert 58*min(h[-1] for h in hs)>target[-1]
        elif ID==12:
            assert hs==[[2,9,9,0]] and target[-1]==-80
        elif ID==6:
            constants=[1152,560,23040];inds=[1,2,4];D=[[w[j]*c for j,c in zip(inds,constants)] for w in ws]
            assert all(x.denominator==1 for row in D for x in row)
            D=[list(map(int,row)) for row in D]
            opts=[sorted({squarefree(row[j]) for row in D if row[j]>0 and constants[j]%squarefree(row[j])==0}) for j in range(3)]
            assert opts==[[1,2,3,6],[1,2,14],[1,2,3,5,6,10,15,30]]
            cases=[];zero=0
            for ds in product(*opts):
                allowed=[i for i,row in enumerate(D) if all(x==0 or squarefree(x)==d for x,d in zip(row,ds))]
                if not allowed or any(all(D[i][j]==0 for i in allowed) for j in range(3)):
                    zero+=1;continue
                lower=min(ws[i][2] for i in allowed);assert 58*lower>1
                cases.append({'squareclasses':ds,'allowed':allowed,'P9_lower':str(lower)})
            assert len(hs)==55 and zero==93 and len(cases)==3
            rec.update(zero_trace_branches=zero,remaining_trace_obstructions=cases)
        else:
            assert [h[-1] for h in hs]==[-16,-13,-12,-9,-8,-5,-4,-1,0]
            D=[640*w[1] for w in ws];assert all(x.denominator==1 for x in D)
            ds=sorted({squarefree(int(x)) for x in D if x and 640%squarefree(int(x))==0});assert ds==[1,2]
            rec['squareclasses']=ds
            for d in ds:
                inds=[i for i,x in enumerate(D) if not x or squarefree(int(x))==d]
                assert [hs[i][-1] for i in inds]==([-16,-12,0] if d==1 else [-16,-8])
                if d==1:
                    assert [40*ws[i][1] for i in inds]==[0,1,4]
                    assert all((18+3*k)+(40-4*k)+k==58 and (40-4*k)+4*k==40 for k in range(11))
                else:assert [20*ws[i][1] for i in inds]==[0,1]
            rec['geometry_proof']='prior-proof-27.md; finite geometry separately checked by verify_prior_geometry.py'
        result[str(ID)]=rec
    for ID,spectrum in {4:[(-5,40),(9,8),(11,3),(13,5),(15,2)],18:[(-5,40),(7,2),(9,4),(11,3),(13,9)],20:[(-5,40),(7,3),(9,1),(11,6),(13,8)]}.items():
        assert [(-5,40)]+[(2*t+11,m) for t,m in zip(range(-4,5),parents[ID]) if m]==spectrum
    out={'verified':True,'scope':'28 integer moment candidates and finite inputs for four previously proved exclusions; NOT all ordinary deletion or squareclass branches',
         'integer_parent_count':28,'multiplicity_vectors':parents,'old_exclusion_inputs':result,
         'cumulative_excluded_ids':[4,5,6,12,18,20,27],'remaining_ids':[i for i in range(28) if i not in {4,5,6,12,18,20,27}]}
    assert len(out['remaining_ids'])==21
    Path(__file__).with_name('baseline-verification.json').write_text(json.dumps(out,indent=2)+'\n')
    return out

if __name__=='__main__':
    print(json.dumps(run(),indent=2))
