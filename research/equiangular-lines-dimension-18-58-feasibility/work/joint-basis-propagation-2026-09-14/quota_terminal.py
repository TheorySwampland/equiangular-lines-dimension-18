"""Proof-producing obligatory-subclique propagation on an exact position graph.

Only a full nonexistence result closes a branch. A budget stop remains OPEN.
The optional large-clique leaf reuses the pinned, unmodified repository solver.
"""
from __future__ import annotations
from collections import Counter
from itertools import combinations
from pathlib import Path
import hashlib, json, subprocess
from geometry import require, digest


def bits(P: int):
    while P:
        bit = P & -P
        yield bit.bit_length() - 1
        P ^= bit


def has_small_clique(adj: list[int], P: int, k: int) -> bool:
    if k <= 0:
        return True
    if P.bit_count() < k:
        return False
    if k == 1:
        return bool(P)
    while P:
        bit = P & -P
        v = bit.bit_length() - 1
        P ^= bit
        if has_small_clique(adj, P & adj[v], k-1):
            return True
    return False


def color(adj: list[int], P: int) -> dict:
    ids = list(bits(P))
    degree = {i:(adj[i] & P).bit_count() for i in ids}
    seen = {i:set() for i in ids}
    colors, left, classes = {}, set(ids), []
    while left:
        v = max(left, key=lambda i:(len(seen[i]), degree[i], -i))
        c = next(j for j in range(len(ids)) if j not in seen[v])
        while len(classes) <= c:
            classes.append(0)
        require(not (classes[c] & adj[v]), 'invalid color class')
        classes[c] |= 1 << v
        colors[v] = c
        left.remove(v)
        for j in bits(adj[v] & P):
            if j in left:
                seen[j].add(c)
    return {'bound':len(classes), 'colors':[colors[i] for i in ids]}


def propagate(adj: list[int], P: int, quotas: list[dict], selected: list[int]):
    """Delete v only if its neighborhood cannot meet a mandatory clique quota."""
    need = [max(0, q['lower'] - sum((q['mask'] >> i) & 1 for i in selected)) for q in quotas]
    deletions = []
    while True:
        old = P
        for c, (q, k) in enumerate(zip(quotas, need)):
            if not k:
                continue
            H = P & q['mask']
            if not has_small_clique(adj, H, k):
                return P, deletions, c
            for v in list(bits(P)):
                if not has_small_clique(adj, H & adj[v], k - int(bool(H >> v & 1))):
                    P &= ~(1 << v)
                    H &= ~(1 << v)
                    deletions.append([v,c])
        if P == old:
            return P, deletions, None


def all_triangles(adj: list[int], P: int) -> list[list[int]]:
    triangles = []
    for i in bits(P):
        R = P & adj[i] & ~((1 << (i+1))-1)
        for j in bits(R):
            triangles.extend([i,j,k] for k in bits(R & adj[j] & ~((1 << (j+1))-1)))
    return triangles


def reorder(adj: list[int], P: int):
    ids = sorted(bits(P), key=lambda i:(-(adj[i] & P).bit_count(), i))
    new = [sum(1 << j for j,v in enumerate(ids) if adj[u] >> v & 1) for u in ids]
    return new, ids


class Search:
    def __init__(self, directory: Path, source: Path, limit: int = 2000000):
        self.directory, self.limit = directory, limit
        directory.mkdir(parents=True, exist_ok=True)
        raw = source.read_bytes()
        sha = hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()
        require(sha == '3158224e1488f8346646d314d0db8a34c5830cf8', 'changed inherited clique solver')
        self.executable = directory / 'decision'
        subprocess.run(['g++','-O3','-std=c++17',str(source),'-o',str(self.executable)], check=True)
        self.cache = {}
        self.calls = 0

    def solve(self, adj: list[int], P: int, target: int) -> dict:
        a, ids = reorder(adj, P)
        key = (target, tuple(a))
        self.calls += 1
        if key not in self.cache:
            edge = [(i,j) for i,row in enumerate(a) for j in bits(row) if j > i]
            path = self.directory / 'instance.txt'
            path.write_text(f'{len(a)} {len(edge)}\n' + ''.join(f'{i} {j}\n' for i,j in edge))
            answer = json.loads(subprocess.run([str(self.executable), str(path), str(target), '60', str(self.limit)],
                                              check=True, capture_output=True, text=True).stdout)
            state = 'FOUND' if answer['found_target'] else ('CLOSED' if answer['complete'] else 'OPEN')
            if answer['found_target']:
                v = answer['clique']
                require(len(v) == target and len(set(v)) == target, 'wrong returned clique size')
                require(all(a[i] >> j & 1 for i,j in combinations(v,2)), 'invalid returned clique')
            self.cache[key] = {'state':state, 'nodes':answer['nodes'], 'clique':answer['clique']}
        return {**self.cache[key], 'graph_hash':digest([str(x) for x in a]),
                'vertices':[ids[i] for i in self.cache[key]['clique']]}

    def summary(self) -> dict:
        return {'calls':self.calls, 'unique_queries':len(self.cache),
                'nodes':sum(a['nodes'] for a in self.cache.values()),
                'states':dict(Counter(a['state'] for a in self.cache.values()))}


def solve_graph(adj: list[int], quotas: list[dict], target: int, search: Search,
                P: int | None = None, selected: list[int] | None = None, depth: int = 0) -> dict:
    if P is None:
        P = (1 << len(adj)) - 1
    if selected is None:
        selected = []
    require(target > 0, 'nonpositive target')
    certificate = {'selected':selected, 'target':target, 'initial_size':P.bit_count()}
    coloring = color(adj, P)
    if coloring['bound'] < target:
        return {**certificate, 'state':'CLOSED', 'kind':'COLOR', **coloring}
    P, removed, conflict = propagate(adj, P, quotas, selected)
    certificate.update(deletions=removed, remaining_size=P.bit_count())
    if conflict is not None:
        return {**certificate, 'state':'CLOSED', 'kind':'QUOTA', 'conflict':conflict}
    coloring = color(adj, P)
    if coloring['bound'] < target:
        return {**certificate, 'state':'CLOSED', 'kind':'QUOTA_COLOR', **coloring}
    options = []
    if depth == 0:
        for k,q in enumerate(quotas):
            missing = q['lower'] - sum((q['mask'] >> i) & 1 for i in selected)
            if missing == 3:
                triangles = all_triangles(adj, P & q['mask'])
                options.append((len(triangles),k,triangles))
    if options:
        size, index, triangles = min(options)
        if size > 2000:
            return {**certificate, 'state':'OPEN', 'kind':'TRIPLE_GUARD', 'quota':index, 'count':size}
        leaves = []
        for triangle in triangles:
            next_P = P
            for v in triangle:
                next_P &= adj[v]
            leaf = solve_graph(adj, quotas, target-3, search, next_P, selected+triangle, depth+1)
            leaves.append({'triangle':triangle, 'proof':leaf})
        state = 'FOUND' if any(a['proof']['state'] == 'FOUND' for a in leaves) else (
            'CLOSED' if all(a['proof']['state'] == 'CLOSED' for a in leaves) else 'OPEN')
        return {**certificate, 'state':state, 'kind':'TRIPLES', 'quota':index, 'children':leaves}
    answer = search.solve(adj, P, target)
    return {**certificate, **answer, 'kind':'SEARCH'}
