"""Exact signature-product graphs and exhaustive clique decisions.

No timeout or guessed lower bound is used in a completed decision. Proper
coloring bounds every explored prefix. The audit has a separate C++ search
and brute-force controls on small graphs.
"""

def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask ^= bit


def induced(adj,vertices):
    vertices = list(vertices)
    pos = {v:i for i,v in enumerate(vertices)}
    mask = sum(1<<v for v in vertices)
    return [sum(1<<pos[j] for j in bits(adj[v]&mask)) for v in vertices]


def ordered(adj):
    order = sorted(range(len(adj)),key=lambda i:(-adj[i].bit_count(),i))
    return induced(adj,order),order


def product_graph(H,Q,vertices=None):
    n,m = len(H),len(Q)
    if vertices is None:
        qm = []
        for row in Q:
            d = {}
            for j,x in enumerate(row):
                d[x] = d.get(x,0) | (1<<j)
            qm.append(d)
        out = []
        for i in range(n):
            for r in range(m):
                row = 0
                for j in range(n):
                    row |= (qm[r].get(3-H[i][j],0)
                            |qm[r].get(-3-H[i][j],0)) << (m*j)
                row &= ~(1<<(m*i+r))
                out.append(row)
        return out
    V = list(vertices)
    return [sum(1<<j for j,(b,s) in enumerate(V)
                if j != i and abs(H[a][b]+Q[r][s]) == 3)
            for i,(a,r) in enumerate(V)]


def decide(adj,target):
    n = len(adj)
    if target <= 0:
        return {'excluded':False,'clique':[],'nodes':0,'target':target}
    assert all(isinstance(r,int) and r>=0 and r>>n == 0 and not (r>>i&1)
               for i,r in enumerate(adj))
    # Graph construction already proves symmetry; small controls check it too.
    nodes = 0
    answer = None
    path = []
    def color(P):
        vs,bs = [],[]
        c = 0
        while P:
            c += 1
            Q = P
            while Q:
                bit = Q&-Q
                v = bit.bit_length()-1
                vs.append(v);bs.append(c)
                P ^= bit;Q ^= bit;Q &= ~adj[v]
        return vs,bs
    def search(P):
        nonlocal nodes,answer
        nodes += 1
        vs,bs = color(P)
        for k in range(len(vs)-1,-1,-1):
            if len(path)+bs[k] < target:
                return False
            v = vs[k]
            path.append(v)
            if len(path) >= target:
                answer = path[:]
                return True
            Q = P&adj[v]
            if Q and search(Q):
                return True
            path.pop();P &= ~(1<<v)
        return False
    found = search((1<<n)-1)
    if found:
        assert len(answer)==target
        assert all(adj[i]>>j&1 for i in answer for j in answer if i!=j)
    return {'excluded':not found,'clique':answer,'nodes':nodes,'target':target}
