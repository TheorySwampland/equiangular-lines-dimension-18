"""Rebuild the complete conditional K15 proof from its exact Gram.

This does not enumerate general cores or prove that K15 is universally forced.
The full-spectrum/screening artifacts are optional controls, not proof inputs.
"""
from __future__ import annotations
from collections import Counter
from pathlib import Path
import argparse, gzip, json, time
from geometry import HERE, core, positions, graph_groups, quotas, joint_triples, extend_triple, require, digest
from quota_terminal import Search, solve_graph


def solve(K: list[list[int]], search: Search, path: list[int], out: Path) -> dict:
    P = positions(K)
    if __import__('os').environ.get('DEBUG_GEOMETRY'):
        print('ENTER', path, len(K), P['rank'], flush=True)
    node = {'path':path, 'core_size':len(K), 'rank':P['rank'], 'gram_hash':digest(K),
            'signature_count':len(P['V']), 'signature_hash':digest(P['H'].tolist())}
    if P['rank'] <= 16:
        branch = joint_triples(P)
        children = []
        for k, triple in enumerate(branch['triples']):
            child = solve(extend_triple(P, branch, triple), search, path+[k], out)
            children.append({'triple':triple, 'proof':child})
        node.update(kind='JOINT_TRIPLES', quota=branch['quota'], type_indices=branch['type_indices'],
                    counts=branch['counts'], children=children)
        node['state'] = 'CLOSED' if all(c['proof']['state'] == 'CLOSED' for c in children) else 'OPEN'
    else:
        groups = []
        for g in graph_groups(P):
            qs = quotas(K, g['H'])
            terminal = solve_graph(g['adj'], qs, 58-len(K), search)
            require(terminal['state'] != 'FOUND', 'actual target found: materialize and independently validate before publication')
            groups.append({'class':g['class'], 'vertices':len(g['adj']),
                           'edges':sum(a.bit_count() for a in g['adj'])//2,
                           'position_hash':g['position_hash'], 'graph_hash':g['graph_hash'],
                           'quotas':[{k:v for k,v in q.items() if k != 'mask'} for q in qs], 'proof':terminal})
        node.update(kind='EXACT_GRAPHS', groups=groups,
                    state='CLOSED' if all(g['proof']['state'] == 'CLOSED' for g in groups) else 'OPEN')
    if len(path) == 1:
        print('K15 child',path[0],node['state'],'rank',P['rank'],'search',search.summary(),flush=True)
    return node


def statistics(tree: dict) -> dict:
    c = Counter()
    def graph(node):
        c['graph_'+node['kind']] += 1
        c['propagation_deletions'] += len(node.get('deletions',[]))
        for child in node.get('children',[]):
            graph(child['proof'])
    def geometric(node):
        c['geometric_nodes'] += 1
        c['rank_'+str(node['rank'])] += 1
        if node['kind'] == 'JOINT_TRIPLES':
            c['raw_joint_sign_cases'] += node['counts']['raw']
            c['joint_children'] += len(node['children'])
            for child in node['children']:
                geometric(child['proof'])
        else:
            for group in node['groups']:
                c['exact_graph_groups'] += 1
                c['position_pairs'] += group['vertices']*(group['vertices']-1)//2
                graph(group['proof'])
    geometric(tree)
    return dict(c)


def run(out: Path) -> dict:
    out.mkdir(parents=True,exist_ok=True)
    start = time.monotonic()
    require(17*4756 < 290**2, 'rank-18 premise')
    source = HERE.parent/'pillar-kernel-2026-09-12/decision.cpp'
    search = Search(out/'search', source)
    K = core()
    (out/'input-core.json').write_text(json.dumps(K)+'\n')
    proof = solve(K, search, [], out)
    require(proof['state'] == 'CLOSED', 'conditional proof has unresolved branches')
    raw = json.dumps(proof,separators=(',',':')).encode()
    (out/'proof-tree.json.gz').write_bytes(gzip.compress(raw,mtime=0))
    summary = {'baseline':'67f3db08ceb0ba8b0ff4d672a8a8d25ec4c5234a',
               'scope':'Only the stated minimal-four-singleton branch containing the explicit K15',
               'core_size':15, 'core_rank':15, 'core_hash':digest(K),
               'conditional_state':proof['state'], 'statistics':statistics(proof), 'search':search.summary(),
               'proof_tree_sha256':__import__('hashlib').sha256(raw).hexdigest(),
               'general_58_decided':False, 'general_spectral_exclusions_added':0,
               'general_basis_frontier':'OPEN; no unvisited ancestor or other minimal-exception branch deleted',
               'seconds':time.monotonic()-start}
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2),flush=True)
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    args = parser.parse_args()
    run(args.out)
