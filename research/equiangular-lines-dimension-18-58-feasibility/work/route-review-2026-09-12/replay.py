"""Exact replay of the route reassessment, including a complete fixed-core result.

No claim of global 58-line nonexistence. Does not import spectral candidate
lists, small-cofactor exclusions, or an optimization solver.
"""
from pathlib import Path
import json,time,hashlib,random
from exact import submatrix,det
from construction import build,BASIS,EXTRA_CORE
from completion import sphere,reorder,maximum_clique
from global_core import run as global_checks

HERE=Path(__file__).resolve().parent

def clique_controls():
    rng=random.Random(180058);tests=0
    for n in range(1,10):
        for _ in range(12):
            adj=[0]*n
            for i in range(n):
                for j in range(i):
                    if rng.randrange(2):adj[i]|=1<<j;adj[j]|=1<<i
            exact=max((k.bit_count() for k in range(1<<n) if all((k^(1<<i))&~adj[i]==0 for i in range(n) if k>>i&1)),default=0)
            result,_=maximum_clique(adj,[]);assert len(result)==exact;tests+=1
    return tests

def run():
    start=time.monotonic();global_result=global_checks();W,G=build();B=submatrix(G,BASIS)
    assert det(B)==28311552
    V,C,D,A=sphere(B);assert D==12 and len(V)==548
    lookup={tuple(v):i for i,v in enumerate(V)};original={}
    for j in range(57):
        if j in BASIS:continue
        b=[G[i][j] for i in BASIS];b=[x*b[0] for x in b];original[j]=lookup[tuple(b)]
    assert len(original)==39
    core_ids=[original[j] for j in EXTRA_CORE]
    P=set(range(len(V)))
    for i in core_ids:P={j for j in P if A[i]>>j&1}
    assert len(P)==99
    rows,ids=reorder(A,P);newid={v:i for i,v in enumerate(ids)}
    seed=[newid[original[j]] for j in original if j not in EXTRA_CORE]
    best,nodes=maximum_clique(rows,seed)
    assert len(seed)==len(best)==33 and nodes==264123
    # The six-simplex in dimension five is a separate exact completion control.
    simplex=[[6*int(i==j)-1 for j in range(5)] for i in range(5)]
    sv,_,_,sa=sphere(simplex);assert len(sv)==1;sc,_=maximum_clique(sa,[]);assert len(sc)==1
    assert clique_controls()==108
    Bwrong=[row[:] for row in B];Bwrong[0][0]=0
    try:sphere(Bwrong)
    except AssertionError:pass
    else:raise AssertionError('indefinite seed was not rejected')
    data={'verified':True,'scope':'Universal elementary core reductions and a CONDITIONAL fixed-24-core maximum of 57; not a solution of general 58',
      'baseline_commit':'14bda2c359ceefeea16c7dd36f425f9e1db32da8',
      'global_core':global_result,'known_seed':{'line_count':57,'rank':18,'coordinate_scale':'G=W W^T/18','is_new_construction':False},
      'fixed_core':{'basis_indices':BASIS,'extra_core_indices':EXTRA_CORE,'core_size':24,'core_rank':18,
      'basis_determinant':int(det(B)),'inverse_denominator':D,'signatures_examined':1<<17,
      'norm_five_signatures':len(V),'vertices_after_extra_core':len(ids),'remaining_clique_number':len(best),
      'branch_nodes':nodes,'maximum_containing_core':24+len(best),'universal_core_forcing_proved':False,
      'core_gram':submatrix(G,BASIS+EXTRA_CORE),'signature_pool_sha256':hashlib.sha256(json.dumps(V,separators=(',',':')).encode()).hexdigest()},
      'independent_small_controls':{'brute_force_graphs':108,'simplex_completion':6,'indefinite_seed_rejected':True},
      'mathematics_not_Lean_formalized':True,'seconds':time.monotonic()-start}
    (HERE/'verification.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n');return data
if __name__=='__main__':
    result=run();print(json.dumps({k:v for k,v in result.items() if k not in ('global_core','fixed_core')},ensure_ascii=False,indent=2));print('Fixed-core verification:',{k:v for k,v in result['fixed_core'].items() if k!='core_gram'})
