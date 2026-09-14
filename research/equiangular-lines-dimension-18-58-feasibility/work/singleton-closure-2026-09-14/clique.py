"""Certificate-producing marked-clique and small residual-block search.

Budget/guard failures return OPEN at the whole affected parent. No child is
silently dropped. Color certificates and exhaustive forced-clique covers are
checked by the separate audit module, not accepted from success flags.
"""
from __future__ import annotations
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
import gzip,hashlib,json,time
import numpy as np

class Budget(RuntimeError):pass

def compact(v):return json.dumps(v,separators=(',',':'),sort_keys=True).encode()
def digest(v):return hashlib.sha256(compact(v)).hexdigest()
def write_gzip(path,v):Path(path).write_bytes(gzip.compress(compact(v),mtime=0))

def coloring(adj,P):
    classes=[]
    while P:
        Q=P;S=0
        while Q:
            bit=Q&-Q;v=bit.bit_length()-1;P^=bit;Q^=bit;Q&=~adj[v];S|=bit
        classes.append(S)
    return classes

def cliques(adj,P,k):
    if k==0:
        yield ();return
    while P:
        if P.bit_count()<k:return
        bit=P&-P;v=bit.bit_length()-1;P^=bit
        for tail in cliques(adj,P&adj[v],k-1):yield(v,)+tail

def graph_certificate(adj,P,marks,target,node_limit=50000):
    stats=Counter()
    def dfs(S,P):
        if stats['nodes']>=node_limit:raise Budget('marked clique node limit')
        stats['nodes']+=1
        if len(S)>=target and all(sum(bool(M>>v&1) for v in S)>=need for M,need,k in marks):
            return {'kind':'witness','vertices':list(S)}
        co=coloring(adj,P)
        if len(S)+len(co)<target:
            stats['color']+=1;return {'kind':'color','classes':[str(x) for x in co]}
        choices=[]
        for M,need,k in marks:
            need-=sum(bool(M>>v&1) for v in S)
            if need<=0:continue
            marked=P&M;colors=coloring(adj,marked)
            if len(colors)<need:
                stats['marked_color']+=1
                return {'kind':'marked_color','core':k,'classes':[str(x) for x in colors]}
            choices.append((comb(marked.bit_count(),need),k,marked,need))
        if choices:
            _,k,marked,need=min(choices);stats['marked_branch']+=1;children=[]
            for T in cliques(adj,marked,need):
                stats['forced_children']+=1;R=P
                for v in T:R&=adj[v]
                child=dfs(S+T,R)
                if child['kind']=='witness':return child
                children.append({'vertices':list(T),'proof':child})
            return {'kind':'force','core':k,'children':children}
        # Generic exact fallback. Actual closed certificates below use only
        # forced marked sets and coloring, not this ordinary include/exclude.
        stats['ordinary_branch']+=1
        v=max((i for i in range(len(adj)) if P>>i&1),key=lambda i:(P&adj[i]).bit_count())
        yes=dfs(S+(v,),P&adj[v])
        if yes['kind']=='witness':return yes
        no=dfs(S,P&~(1<<v))
        if no['kind']=='witness':return no
        return {'kind':'branch','vertex':v,'include':yes,'exclude':no}
    try:cert=dfs((),P)
    except Budget as e:cert={'kind':'OPEN','reason':str(e)}
    return cert,stats
