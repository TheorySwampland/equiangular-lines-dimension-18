"""Independent arithmetic and proof-tree checker.

Fraction elimination + Gray signs replace the main inverse/enumeration;
small-Gram LDL replaces the determinant formula; the radical-square edge
criterion replaces direct integer radical coordinates. Search leaves are
repeated with a Python implementation, not accepted from success flags.
"""
from __future__ import annotations
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product
from math import comb, isqrt, lcm
from pathlib import Path
import argparse, gzip, hashlib, json, time
import numpy as np


def check(test, message):
    if not test:
        raise ValueError(message)


def digest(x):
    return hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()


def ldlt(A):
    M = [[F(v) for v in row] for row in A]
    rank, basis = 0, []
    for k in range(len(M)):
        pivot = M[k][k]
        if pivot < 0 or (not pivot and any(M[k][j] for j in range(k+1,len(M)))):
            return False, None, None
        if pivot:
            rank += 1
            basis.append(k)
            for i in range(k+1,len(M)):
                for j in range(i,len(M)):
                    M[j][i] = M[i][j] = M[i][j] - M[k][i]*M[k][j]/pivot
    return True, rank, basis


def inverse(B):
    n = len(B)
    M = [[F(v) for v in row] + [F(i==j) for j in range(n)] for i,row in enumerate(B)]
    for k in range(n):
        pivot = next(i for i in range(k,n) if M[i][k])
        M[k], M[pivot] = M[pivot], M[k]
        scale = M[k][k]
        M[k] = [x/scale for x in M[k]]
        for i in range(n):
            if i != k:
                factor = M[i][k]
                M[i] = [x-factor*y for x,y in zip(M[i],M[k])]
    return [row[n:] for row in M]


def normalize_core():
    # Construct independently by labeled physical pairings, then switch.
    labels = [('c',i) for i in range(5)] + [('x',i) for i in range(4)] + [('a',i) for i in range(4)] + [('b',i) for i in range(2)]
    n = len(labels)
    G = [[5 if i==j else 1 for j in range(n)] for i in range(n)]
    for i,(kind,index) in enumerate(labels):
        for j,(other,k) in enumerate(labels[:i]):
            s = 1
            if kind == other == 'c': s = -1
            elif kind == 'x' and other == 'c': s = -1 if index == k else 1
            elif kind in ('a','b') and other == 'c': s = -1 if k in ((3,4) if kind=='a' else (2,4)) else 1
            elif kind in ('a','b') and other == 'x': s = -1 if k==0 else 1
            G[i][j] = G[j][i] = s
    signs = [1]+G[0][1:]
    return [[G[i][j]*signs[i]*signs[j] for j in range(n)] for i in range(n)]


def members(P):
    while P:
        q = P & -P
        yield q.bit_length()-1
        P -= q


def clique_exists(adj, P, k):
    """Different small-query organization: test an edge and its common neighbors."""
    if k <= 0: return True
    if P.bit_count() < k: return False
    if k == 1: return bool(P)
    for i in members(P):
        neighbors = P & adj[i] & ~((1<<(i+1))-1)
        for j in members(neighbors):
            if k == 2: return True
            common = neighbors & adj[j] & ~((1<<(j+1))-1)
            if k == 3 and common: return True
            if k == 4:
                for u in members(common):
                    if common & adj[u]: return True
    check(k <= 4, 'unsupported quota size')
    return False


class Auditor:
    def __init__(self):
        self.stats = Counter()
        self.search_cache = {}

    def positions(self, K):
        n = len(K)
        check(all(len(r)==n for r in K), 'Gram dimension')
        check(all(K[i][i]==5 and all(K[i][j]==K[j][i] and abs(K[i][j])==1 for j in range(i)) for i in range(n)), 'Gram signs')
        ok,r,basis = ldlt(K)
        check(ok and r <= 18, 'Gram PSD/rank')
        B = [[K[i][j] for j in basis] for i in basis]
        R = inverse(B)
        D = lcm(*(v.denominator for row in R for v in row))
        C = [[int(v*D) for v in row] for row in R]
        check(all(sum(B[i][k]*C[k][j] for k in range(r)) == D*int(i==j) for i in range(r) for j in range(r)), 'inverse identity')
        b = [1]*r
        y = [sum(row) for row in C]
        q = sum(y)
        accepted = []
        for step in range(1<<(r-1)):
            if step:
                j = (step & -step).bit_length()
                change = -2*b[j]
                q += 2*change*y[j]+change*change*C[j][j]
                for i in range(r): y[i] += change*C[i][j]
                b[j] *= -1
            if q > 5*D or (r==18 and q != 5*D): continue
            h = [sum(y[i]*K[basis[i]][j] for i in range(r)) for j in range(n)]
            if any(abs(x)!=D for x in h): continue
            h = [x//D for x in h]
            if abs(h[0]-sum(h[1:5])) != 1: continue
            key = sum((b[i]<0)<<(i-1) for i in range(1,r))
            accepted.append((key,b[:],h,5*D-q))
        accepted.sort()
        self.stats['raw_signatures'] += 1<<(r-1)
        self.stats['accepted_signatures'] += len(accepted)
        return {'K':K,'rank':r,'basis':basis,'C':C,'D':D,
                'V':[x[1] for x in accepted], 'H':[x[2] for x in accepted], 'd':[x[3] for x in accepted]}

    def quota(self, K, H, q):
        ids, s = q['ids'],q['signs']
        check(len(ids)==len(set(ids))==5 and len(s)==5 and all(x in (-1,1) for x in s), 'quota labels')
        check(all(s[i]*s[j]*K[a][b] == (5 if i==j else -1) for i,a in enumerate(ids) for j,b in enumerate(ids)), 'quota not a negative five')
        fixed = sum(abs(sum(s[j]*K[i][a] for j,a in enumerate(ids)))==3 for i in range(len(K)))
        check(fixed == q['fixed'] and q['lower']==4-fixed and q['lower']>0, 'wrong exception deficit')
        return sum(1<<i for i,h in enumerate(H) if abs(sum(s[j]*h[a] for j,a in enumerate(ids)))==3)

    def joint(self, P, node):
        mask = self.quota(P['K'],P['H'],node['quota'])
        ids = list(members(mask))
        check(ids == node['type_indices'] and node['quota']['lower'] >= 3, 'joint type domain')
        V = [P['V'][i] for i in ids]
        d = [P['d'][i] for i in ids]
        C,D = P['C'],P['D']
        dot = [[sum(x*C[a][b]*y for a,x in enumerate(u) for b,y in enumerate(v)) for v in V] for u in V]
        pairs = {}
        for i in range(len(ids)):
            for j in range(i,len(ids)):
                pairs[i,j] = [s for s in (-1,1) if (s*D-dot[i][j])**2 <= d[i]*d[j]]
        accepted = []
        counts = Counter(raw=8*comb(len(ids)+2,3))
        for i,j,k in combinations_with_replacement(range(len(ids)),3):
            for s in product(pairs[i,j],pairs[i,k],pairs[j,k]):
                counts['pair_psd'] += 1
                a,b,c = d[i],d[j],d[k]
                u,v,w = s[0]*D-dot[i][j],s[1]*D-dot[i][k],s[2]*D-dot[j][k]
                ok,r,_ = ldlt([[a,u,v],[u,b,w],[v,w,c]])
                if not ok or r+P['rank']>18: continue
                counts['rank'+str(r)] += 1
                accepted.append({'types':[i,j,k], 'signs':list(s), 'residual_rank':r})
        check(all(counts[k] == v for k,v in node['counts'].items()), 'joint counts/coverage mismatch')
        check(accepted == [c['triple'] for c in node['children']], 'omitted/repeated joint child')
        self.stats['joint_raw_cases'] += counts['raw']
        self.stats['joint_children'] += len(accepted)
        for t, child in zip(accepted,node['children']):
            h = [P['H'][ids[i]] for i in t['types']]
            a,b,c = t['signs']
            tail = [[5,a,b],[a,5,c],[b,c,5]]
            K = [row+[v[i] for v in h] for i,row in enumerate(P['K'])]+[row+tail[i] for i,row in enumerate(h)]
            self.geometry(K,child['proof'])

    @staticmethod
    def square_class(n):
        # Factor by removal of square divisors, not the production parity loop.
        p = 2
        while p*p <= n:
            while n % (p*p) == 0: n //= p*p
            p += 1
        return n

    def groups(self, P):
        r,D = P['rank'],P['D']
        cls = [self.square_class(x) if x else 0 for x in P['d']]
        labels = [0] if r==18 else sorted(set(cls)-{0})
        result = []
        for c in labels:
            ids = [i for i,x in enumerate(cls) if x==0 or x==c]
            v = [P['V'][i] for i in ids];h = [P['H'][i] for i in ids];d = [P['d'][i] for i in ids];o=[1]*len(ids)
            if r==17:
                positive = [i for i in range(len(v)) if d[i]>0]
                v += [v[i] for i in positive];h += [h[i] for i in positive];d += [d[i] for i in positive];o += [-1]*len(positive)
            n=len(v);maxc=max(abs(x) for row in P['C'] for x in row)
            bound=r*r*maxc
            check(bound<2**60 and (D+bound)**2<2**62 and max(d,default=0)**2<2**62, 'audit array overflow')
            V=np.array(v,dtype=np.int64).reshape(n,r);C=np.array(P['C'],dtype=np.int64);Q=V@C@V.T
            if r==18:A=np.abs(Q)==D
            else:
                dn=np.array(d,dtype=np.int64);on=np.array(o,dtype=np.int64);product=dn[:,None]*dn[None,:];orientation=on[:,None]*on[None,:];A=np.zeros((n,n),bool)
                for s in (-1,1):
                    delta=s*D-Q;A|=(delta*delta==product)&((product==0)|(np.sign(delta)==orientation))
            np.fill_diagonal(A,False)
            adj=[sum(1<<int(j) for j in np.flatnonzero(row)) for row in A]
            w=[a*isqrt(x//c) if c else 0 for a,x in zip(o,d)]
            self.stats['pair_checks'] += n*(n-1)//2
            result.append({'class':c,'H':h,'adj':adj,'position_hash':digest([h,w,c,D]),'graph_hash':digest([str(x) for x in adj])})
        return result

    def verify_color(self, adj, P, target, node):
        colors=node['colors'];ids=list(members(P))
        check(len(ids)==len(colors) and all(type(x) is int and x>=0 for x in colors), 'malformed coloring')
        check(max(colors,default=-1)+1==node['bound']<target, 'insufficient coloring bound')
        parts={}
        for v,c in zip(ids,colors):
            check(not (adj[v]&parts.get(c,0)), 'improper color')
            parts[c]=parts.get(c,0)|(1<<v)
        self.stats['verified_colorings'] += 1

    def no_clique(self, adj, P, target):
        ids=sorted(members(P),key=lambda v:(-(P&adj[v]).bit_count(),v))
        a=[sum(1<<j for j,v in enumerate(ids) if adj[u]>>v&1) for u in ids]
        key=(target,tuple(a))
        if key not in self.search_cache:
            nodes=0
            def visit(candidates,size):
                nonlocal nodes
                nodes+=1
                check(nodes<=3000000, 'independent search budget; not a proof')
                if size>=target:return True
                # Greedy coloring generated afresh, with direct sets of non-neighbors.
                order=[];bounds=[];left=candidates;number=0
                while left:
                    number+=1;available=left
                    while available:
                        bit=available&-available;v=bit.bit_length()-1
                        order.append(v);bounds.append(number)
                        left^=bit;available^=bit;available&=~a[v]
                for i in range(len(order)-1,-1,-1):
                    if size+bounds[i]<target:return False
                    v=order[i]
                    if visit(candidates&a[v],size+1):return True
                    candidates&=~(1<<v)
                return False
            found=visit((1<<len(a))-1,0)
            check(not found, 'independent search found target')
            self.search_cache[key]=nodes
        self.stats['repeated_search_leaves']+=1
        return digest([str(x) for x in a])

    def graph_proof(self, adj, qs, target, node, P=None, selected=None):
        if P is None:P=(1<<len(adj))-1
        if selected is None:selected=[]
        check(node['selected']==selected and node['target']==target and node['initial_size']==P.bit_count(), 'wrong graph state')
        check(node['state']=='CLOSED', 'OPEN cannot be certified as closed')
        kind=node['kind']
        if kind=='COLOR':
            self.verify_color(adj,P,target,node);return
        for v,c in node['deletions']:
            check(0<=v<len(adj) and P>>v&1 and 0<=c<len(qs), 'invalid deletion reference')
            lo,mask=qs[c];k=lo-sum((mask>>i)&1 for i in selected)-int(bool(mask>>v&1))
            check(not clique_exists(adj,P&mask&adj[v],k), 'unsound quota deletion')
            P&=~(1<<v);self.stats['verified_deletions']+=1
        check(P.bit_count()==node['remaining_size'], 'wrong remaining vertex count')
        if kind=='QUOTA':
            lo,mask=qs[node['conflict']];k=lo-sum((mask>>i)&1 for i in selected)
            check(not clique_exists(adj,P&mask,k), 'invalid quota contradiction')
            self.stats['quota_conflicts']+=1
        elif kind=='QUOTA_COLOR':self.verify_color(adj,P,target,node)
        elif kind=='TRIPLES':
            lo,mask=qs[node['quota']];check(lo-sum((mask>>i)&1 for i in selected)==3, 'uncertified triple obligation')
            candidates=list(members(P&mask))
            triangles=[list(t) for t in combinations(candidates,3) if all(adj[i]>>j&1 for i,j in combinations(t,2))]
            check(triangles==[c['triangle'] for c in node['children']], 'omitted/repeated required triangle')
            for t,child in zip(triangles,node['children']):
                common=P
                for v in t:common&=adj[v]
                self.graph_proof(adj,qs,target-3,child['proof'],common,selected+t)
        elif kind=='SEARCH':
            check(node['graph_hash']==self.no_clique(adj,P,target), 'search graph binding mismatch')
        else:raise ValueError('unknown/open terminal kind')

    def geometry(self,K,node):
        P=self.positions(K)
        check(node['state']=='CLOSED' and node['core_size']==len(K) and node['rank']==P['rank'], 'wrong geometric state')
        check(node['gram_hash']==digest(K) and node['signature_count']==len(P['V']) and node['signature_hash']==digest(P['H']), 'geometric binding mismatch')
        self.stats['geometric_nodes']+=1
        if node['kind']=='JOINT_TRIPLES':self.joint(P,node)
        else:
            check(node['kind']=='EXACT_GRAPHS' and P['rank'] in (17,18), 'wrong exact-graph domain')
            groups=self.groups(P)
            check([g['class'] for g in groups]==[g['class'] for g in node['groups']], 'missing square class')
            for g,proof in zip(groups,node['groups']):
                check(g['graph_hash']==proof['graph_hash'] and g['position_hash']==proof['position_hash'], 'independent graph mismatch')
                check(len(g['adj'])==proof['vertices'] and sum(a.bit_count() for a in g['adj'])//2==proof['edges'], 'graph size mismatch')
                qs=[(q['lower'],self.quota(K,g['H'],q)) for q in proof['quotas']]
                self.graph_proof(g['adj'],qs,58-len(K),proof['proof'])
                self.stats['graph_groups']+=1


def run(directory: Path):
    st=time.monotonic();aud=Auditor();proof=json.loads(gzip.decompress((directory/'proof-tree.json.gz').read_bytes()))
    K=normalize_core();check(K==json.loads((directory/'input-core.json').read_text()), 'root core mismatch')
    aud.geometry(K,proof)
    result={'verified':True,'statistics':dict(aud.stats),'unique_python_searches':len(aud.search_cache),
            'python_search_nodes':sum(aud.search_cache.values()),'seconds':time.monotonic()-st,
            'shared_mathematics':'Both searches use coloring bounds; no independent global theorem or Lean formalization claimed.'}
    (directory/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2),flush=True)
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);a=p.parse_args();run(a.directory)
