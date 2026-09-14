"""Complete coefficient-tail check for any basic spectrum with a root <= -4.

A root r<=-4 implies s3<=-64+5*sqrt(5)<-52, hence a3>=28.
|s3|<=21*sqrt(21)<97 implies a3<=42. Only 15 full prefixes are needed.
Every repeated derivative root is retained through a unique forced completion.
"""
from fractions import Fraction as F
from math import comb,ceil,floor
from pathlib import Path
from collections import Counter
import sympy as sp,json,time
X=sp.Symbol('x')

def interval(p,a,b):
    lo=hi=F(p[0])
    for c in p[1:]:
        v=(lo*a,lo*b,hi*a,hi*b);lo=min(v)+c;hi=max(v)+c
    return lo,hi

def enumerate_prefix(n, prefix, stats, force=True):
    if not 2 <= len(prefix)-1 <= n or prefix[0] != 1:
        raise ValueError("Invalid monic prefix")
    leaves=[]
    def dfs(pre):
        j=len(pre)-1;stats['nodes']+=1
        cur=sp.Poly.from_list([a*comb(n-i,j-i) for i,a in enumerate(pre)],X)
        iv=cur.intervals(eps=sp.Rational(1,1<<24))
        if sum(m for _,m in iv)!=j:stats['nonreal']+=1;return
        if j==n:leaves.append(pre);return
        if force and any(m>1 for _,m in iv):
            stats['repeated']+=1;D=sp.Poly(1,X)
            for q,m in cur.sqf_list()[1]:
                if m<2:continue
                q=q.monic()
                if any(c.q!=1 for c in q.all_coeffs()):stats['nonintegral_forced_factor']+=1;return
                D*=q**(n-j+m)
            if D.degree()>n:stats['forced_degree_exceeded']+=1;return
            k=n-D.degree();assert 0<=k<=j-2
            ds=list(map(int,D.all_coeffs()));q=[1]
            for t in range(1,k+1):q.append(pre[t]-sum(ds[i]*q[t-i] for i in range(1,min(t,len(ds)-1)+1)))
            P=D*sp.Poly.from_list(q,X);p=list(map(int,P.all_coeffs()))
            if p[:len(pre)]!=pre:stats['forced_prefix_mismatch']+=1;return
            if sum(m for _,m in P.intervals())!=n:stats['forced_nonreal']+=1;return
            leaves.append(p);stats['forced_leaves']+=1;return
        k=j+1;U=[a*comb(n-i,k-i) for i,a in enumerate(pre)]+[0];ll=[];uu=[]
        roots=[ab for ab,m in iv for _ in range(m)]
        for i,(a,b) in enumerate(roots,1):
            lo,hi=interval(U,F(a),F(b))
            if (k-i)%2==0:ll.append(ceil(-hi))
            else:uu.append(floor(-lo))
        L=max(ll);R=min(uu)
        for c in range(L,R+1):dfs(pre+[c])
    dfs(list(prefix));return sorted(leaves)

def run(out):
    t=time.monotonic();s=Counter();rows=[];allp=[]
    for a3 in range(28,43):
        before=s['nodes'];ps=enumerate_prefix(18,[1,-1,-10,a3],s);rows.append({'a3':a3,'nodes':s['nodes']-before,'polynomials':ps});allp+=ps
        print('ENDPOINT',a3,'nodes',s['nodes']-before,'leaves',len(ps),flush=True)
    candidates=[p for p in allp if sum(a*(-4)**(18-i) for i,a in enumerate(p))<=0]
    # Direct independent polynomial arithmetic validates the endpoint forms.
    plus=sp.Poly(X**11*(X-1)**4*(X**3+3*X**2-4*X+1),X)
    at=sp.Poly(X**12*(X-1)**5*(X+4),X)
    assert sorted(candidates)==sorted([list(map(int,p.all_coeffs())) for p in [plus,at]])
    assert len(allp)==10 and len(set(map(tuple,allp)))==10
    ans={'complete':True,'prefixes':rows,'endpoint_polynomials':candidates,'stats':dict(s),'seconds':time.monotonic()-t}
    Path(out).write_text(json.dumps(ans,indent=2)+'\n');print('RESULT',dict(s),'seconds',ans['seconds'],flush=True)
    return ans
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--out',default='endpoint-verification.json');a=p.parse_args();run(a.out)
