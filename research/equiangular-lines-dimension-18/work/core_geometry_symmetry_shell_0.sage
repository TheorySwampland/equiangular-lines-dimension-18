"""Automorphism generators and bad-projection edge orbits of shell 0.

Run: DOT_SAGE=/private/tmp/core_geometry_symmetry_sage sage this-file.sage
The saved permutations use the graph's one-based DIMACS vertex labels.
"""
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
started = time.time()
edges = []
for line in (ROOT / 'core_geometry_graph/shell_0.dimacs').read_text().splitlines():
    if line.startswith('e '):
        _, u, v = line.split()
        edges.append((int(u), int(v)))
graph = Graph([list(range(1, 1009)), edges], format='vertices_and_edges')
print('Graph loaded', graph.order(), graph.size(), flush=True)
group = graph.automorphism_group(algorithm='bliss')
perms = [[int(g(i)) for i in range(1, 1009)] for g in group.gens()]
print('Group', group.order(), 'generators', len(perms), 'seconds', time.time()-started, flush=True)
signs = [r['sign'] for r in json.loads((ROOT / 'extension_36.json').read_text())['feasible_projection']]
bad = [[sum(x*y for x,y in zip(s,t)) % 12 != 0 for t in signs] for s in signs]
bad_edges = {e for e in edges if bad[(e[0]-1)//12][(e[1]-1)//12]}
edge_set = set(edges)
for p in perms:
    assert {tuple(sorted((p[u-1],p[v-1]))) for u,v in edge_set} == edge_set
print('All generators verified as graph automorphisms', flush=True)
remaining = set(bad_edges)
orbits = []
while remaining:
    representative = min(remaining)
    reached = {representative}
    queue = [representative]
    while queue:
        u,v = queue.pop()
        for p in perms:
            e = tuple(sorted((p[u-1],p[v-1])))
            if e not in reached:
                reached.add(e)
                queue.append(e)
    hit = reached & bad_edges
    remaining -= hit
    orbits.append({'representative': representative, 'orbit_size':len(reached), 'bad_edge_count':len(hit)})
    print('Orbit', orbits[-1], 'remaining', len(remaining), flush=True)
result = {'vertex_count': graph.order(), 'edge_count':graph.size(), 'group_order':int(group.order()),
          'generator':perms, 'bad_edge_count':len(bad_edges), 'bad_edge_orbit':orbits,
          'elapsed_seconds':time.time()-started}
(ROOT / 'core_geometry_symmetry_shell_0.json').write_text(json.dumps(result, indent=2)+'\n')
