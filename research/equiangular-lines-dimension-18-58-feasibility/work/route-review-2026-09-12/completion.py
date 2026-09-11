"""Complete signature graph for a fixed full-rank equiangular core.

Both existence and nonexistence are CONDITIONAL on containing the fixed
core. The generic graph formula is exact; it does not assume a spectrum.
"""
from math import lcm
from exact import inv,mul,psd_rank

def sphere(B,norm=5):
    n=len(B);assert psd_rank(B)==(True,n)
    R=inv(B);D=lcm(*(x.denominator for row in R for x in row))
    C=[[int(x*D) for x in row] for row in R]
    assert mul(B,C)==[[D*int(i==j) for j in range(n)] for i in range(n)]
    # Gray traversal visits each sign vector with first sign +1 exactly once.
    # Integer arithmetic has unbounded precision, so no overflow assumption.
    b=[1]*n;y=[sum(row) for row in C];q=sum(y);found=[]
    for k in range(1<<(n-1)):
        if k:
            j=(k&-k).bit_length();delta=-2*b[j]
            q+=2*delta*y[j]+delta*delta*C[j][j]
            for i in range(n):y[i]+=delta*C[i][j]
            b[j]=-b[j]
        if q==norm*D:
            mask=sum((b[i]<0)<<(i-1) for i in range(1,n));found.append((mask,b[:]))
    found.sort();V=[v for _,v in found]
    assert len(V)==len(set(tuple(v) for v in V))
    Y=[row[:] for row in mul(V,C)]
    assert all(sum(x*y for x,y in zip(v,y))==norm*D for v,y in zip(V,Y))
    adj=[]
    for i,y in enumerate(Y):
        adj.append(sum(1<<j for j,v in enumerate(V) if j!=i and abs(sum(a*b for a,b in zip(y,v)))==D))
    assert all(bool(adj[i]>>j&1)==bool(adj[j]>>i&1) for i in range(len(V)) for j in range(i))
    return V,C,D,adj

def reorder(adj,ids):
    ids=sorted(ids,key=lambda i:(-sum(bool(adj[i]>>j&1) for j in ids),i))
    rows=[sum(1<<j for j,v in enumerate(ids) if adj[u]>>v&1) for u in ids]
    return rows,ids

def maximum_clique(adj,seed):
    n=len(adj)
    assert len(seed)==len(set(seed)) and all(0<=v<n for v in seed)
    assert all(adj[i]>>j&1 for i in seed for j in seed if i!=j)
    best=seed[:];nodes=0
    def color(P):
        vs=[];bs=[];c=0
        while P:
            c+=1;Q=P
            while Q:
                bit=Q&-Q;v=bit.bit_length()-1;vs.append(v);bs.append(c)
                P^=bit;Q^=bit;Q&=~adj[v]
        return vs,bs
    def expand(C,P):
        nonlocal best,nodes
        nodes+=1;vs,bs=color(P)
        for j in range(len(vs)-1,-1,-1):
            if len(C)+bs[j]<=len(best):return
            v=vs[j];Q=P&adj[v]
            if Q:expand(C+[v],Q)
            elif len(C)+1>len(best):best=C+[v]
            P&=~(1<<v)
    expand([], (1<<n)-1)
    assert all(adj[i]>>j&1 for i in best for j in best if i!=j)
    return best,nodes
