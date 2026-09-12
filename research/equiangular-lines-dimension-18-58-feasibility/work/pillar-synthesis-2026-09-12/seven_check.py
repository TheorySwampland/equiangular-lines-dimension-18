"""Rebuild a seven-point finite model and verify its rational feasible data.

This is NOT a 58-line configuration or a general feasibility claim. It checks
30 explicitly constructed rooted PSD matrices, all nonnegative probabilities,
no-six/indefinite/odd-unit zeros, and seven singleton-count moment facets.
No numerical solver, saved coefficient cache or NumPy is used.
"""
from fractions import Fraction as F
from itertools import combinations,product
from math import gcd
from functools import reduce
from pathlib import Path
import hashlib,json,time
import seven_model as p
HERE=Path(__file__).resolve().parent

def unit(S):
    n=len(S)
    for tail in product((-1,1),repeat=n-1):
        v=(1,)+tail
        if 5*n+2*sum(v[i]*S[i][j]*v[j] for i in range(n) for j in range(i))==1:return True
    return False

def singleton_facets():
    # Every actual singleton vector n is inside this finite necessary set.
    # All supporting planes are obtained exactly; no floating convex hull.
    points=sorted({(sum(v),sum(v)**2,sum(x*x for x in v)) for v in product(range(4),repeat=5) if sum(F(x,6-x) for x in v)<=1})
    planes=set()
    for a,b,c in combinations(points,3):
        u=[b[i]-a[i] for i in range(3)];v=[c[i]-a[i] for i in range(3)]
        w=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
        if not any(w):continue
        w.append(-sum(w[i]*a[i] for i in range(3)))
        vals=[sum(w[i]*x[i] for i in range(3))+w[3] for x in points]
        if min(vals)==0 and max(vals)>0:pass
        elif max(vals)==0 and min(vals)<0:w=[-x for x in w]
        else:continue
        den=reduce(gcd,w);planes.add(tuple(x//abs(den) for x in w))
    S,ts,pr,ns=p.geometry(5,63);mass=p.density(S)
    ids=[i for i,t in enumerate(ts) if min(sum(x<0 for x in ([t[0]]+[-z for z in t[1:]])),sum(x>0 for x in ([t[0]]+[-z for z in t[1:]])))==1]
    assert len(ids)==5
    c=53;mu=[p.density(p.append(S,t)) for t in ts]
    e=[c*sum(mu[i][j] for i in ids) for j in range(54)];e2=e[:];same=e[:]
    for i in ids:
        for k in ids:
            for sign in (-1,1):
                row=p.density(p.append(S,ts[i],ts[k],sign))
                for j in range(54):
                    e2[j]+=c*(c-1)*row[j]
                    if i==k:same[j]+=c*(c-1)*row[j]
    rows=[([sum(F(co)*arr[j] for co,arr in zip(f,(e,e2,same,mass))) for j in range(54)],f) for f in sorted(planes)]
    assert len(rows)==7
    return rows,points

def run():
    start=time.monotonic();raw=(HERE/'seven-witness.json').read_bytes();data=json.loads(raw)
    assert data['N']==58
    reps=list(p.classes(7)[0]);q=list(map(F,data['probabilities']))
    assert reps==data['representatives'] and len(q)==54 and min(q)>=0 and sum(q)==1
    removed={}
    for j,rep in enumerate(reps):
        S=p.matrix(7,rep);G=[[S[a][b]+5*int(a==b) for b in range(7)] for a in range(7)]
        why=[]
        if p.negative_cliques(S,6):why.append('contains_negative_six')
        if not p.psd_rank(G)[0]:why.append('Gram_not_PSD')
        if unit(S):why.append('exhibited_odd_unit')
        if why:assert q[j]==0;removed[str(rep)]=why
    ranks=[]
    for key,B in p.make().items():
        n=len(B[0]);M=[[sum(q[v]*B[v][i][j] for v in range(54)) for j in range(n)] for i in range(n)]
        ok,rank=p.psd_rank(M);assert ok,(key,rank)
        ranks.append([list(key),n,rank])
    facets,points=singleton_facets();checks=[]
    for row,plane in facets:
        slack=sum(a*b for a,b in zip(row,q));assert slack>=0
        checks.append([list(plane),str(slack)])
    assert len(ranks)==30 and len(checks)==7
    ans={'verified':True,'input_sha256':hashlib.sha256(raw).hexdigest(),'probabilities':54,
      'psd_blocks':len(ranks),'singleton_hull_facets':len(checks),'removed_types':removed,
      'scope':'Feasible only for the specified finite seven-point relaxation. No line system is asserted.',
      'new_nine_point_obstruction_in_this_model':False,'full_pillar_kernel_constraints_in_this_model':False,
      'seconds':time.monotonic()-start}
    (HERE/'seven-verification.json').write_text(json.dumps(ans,indent=2)+'\n');return ans
if __name__=='__main__':print(json.dumps(run(),indent=2))
