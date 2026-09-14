"""Reconstruct the formerly OPEN basis and its link to the K15 certificate.

The full spectrum table is NOT an input or a claimed new verification here.
"""
from pathlib import Path
import argparse, json
import numpy as np
from geometry import core, positions, graph_groups, quotas, digest, require
from quota_terminal import all_triangles


def extend(K, mask):
    h = [1] + [1-2*((mask >> j) & 1) for j in range(len(K)-1)]
    return [row + [h[i]] for i,row in enumerate(K)] + [h + [5]]


def run(out):
    K16 = core(4,3)
    K17 = extend(K16,6)
    K18 = extend(K17,5)
    require([row[:15] for row in K18[:15]] == core(), 'wrong K15 ancestor')
    P17 = positions(K17)
    independent = int(np.count_nonzero(P17['d'] > 0))
    require(independent == 2516, 'changed independent-child cover')
    raw = positions(K18,main_only=False)
    P = positions(K18)
    g = next(graph_groups(P))
    qs = quotas(K18,g['H'])
    q = next(q for q in qs if q['ids'] == [1,2,3,4,5])
    triangles = all_triangles(g['adj'],q['mask'])
    require(q['fixed'] == 1 and q['lower'] == 3, 'wrong mandatory quota')
    require(len(raw['V']) == 1417 and len(P['V']) == 1416, 'wrong former OPEN graph')
    require(not triangles and q['mask'].bit_count() == 12, 'triangle obstruction failed')
    result = {'scope':'Conditional minimal-four branch; not a general matrix cover',
              'core15_hash':digest(core()), 'former_rank18_core':K18,
              'rank17_independent_children':independent,
              'raw_positions':len(raw['V']), 'main_positions':len(P['V']),
              'edges':sum(a.bit_count() for a in g['adj'])//2,
              'graph_hash':g['graph_hash'],
              'mandatory_quota':{k:v for k,v in q.items() if k != 'mask'},
              'quota_positions':q['mask'].bit_count(), 'quota_triangles':len(triangles),
              'state':'CLOSED_BY_QUOTA; SUBSUMED_BY_K15',
              'spectral_catalog_replayed':False,
              'spectral_exclusions_added':0, 'general_58_decided':False}
    out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k != 'former_rank18_core'},indent=2))
    return result


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    run(parser.parse_args().out)
