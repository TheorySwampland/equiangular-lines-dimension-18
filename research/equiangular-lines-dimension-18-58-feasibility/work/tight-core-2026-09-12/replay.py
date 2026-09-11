"""Rebuild both cores, all lattice cases and every finite exclusion.

This proves a CONDITIONAL bound for the two specified 36-line cores.
It neither forces such a core in arbitrary 58 lines nor solves general 58.
"""
from pathlib import Path
from itertools import combinations
from random import Random
import argparse,hashlib,json,sys,time
from catalogue import catalogue
from model import cores
from cover import inner_matrix,d3_cover,a2_cover
from graph import product_graph,ordered,decide

HERE=Path(__file__).resolve().parent


def graph_controls():
    rng=Random(581836);tests=0
    for n in range(11):
        for _ in range(12):
            A=[0]*n
            for i,j in combinations(range(n),2):
                if rng.randrange(2):
                    A[i]|=1<<j;A[j]|=1<<i
            best=0
            for mask in range(1<<n):
                vs=[i for i in range(n)if mask>>i&1]
                if all(A[i]>>j&1 for i,j in combinations(vs,2)):
                    best=max(best,len(vs))
            for k in (max(1,best),best+1):
                out=decide(A,k)
                assert out['excluded']==(k>best)
                tests+=1
    return tests


def run(graph_sink=None):
    start=time.monotonic();decisions=[]
    def solve(A,target,label):
        B,order=ordered(A)
        result=decide(B,target)
        assert result['excluded'],(label,result)
        record={'label':label,'vertices':len(B),'edges':sum(r.bit_count()for r in B)//2,
                **result}
        decisions.append(record)
        if graph_sink is not None:
            graph_sink(B,target,label)
        return record
    core,second=cores()
    H=core['scaled_projection_gram'];VP=core['vectors']
    lattices,stats=catalogue()
    bydet={r['determinant']:r for r in lattices if r['determinant']in(12,108)}
    assert set(bydet)=={12,108}
    easy=[]
    for r in lattices:
        if r['determinant']in(12,108):
            continue
        Q=inner_matrix(r['shells'][6],r['gram'])
        outcome=solve(product_graph(H,Q),22,'full_shell')
        easy.append({'gram':r['gram'],'determinant':r['determinant'],
                     'shell_size':len(Q),**outcome})
    scaled_d3=d3_cover(H,bydet[108],solve)
    a2=a2_cover(H,VP,bydet[12],bydet[108],solve)
    assert len(easy)==50 and len(decisions)==69
    controls=graph_controls()
    digest=lambda o:hashlib.sha256(json.dumps(o,separators=(',',':'),sort_keys=True).encode()).hexdigest()
    result={'verified':True,
            'scope':'Conditional maximum 57 for the cyclic-Z6 and S3 Latin 36-line cores in dimension at most 18; NOT general 58 nonexistence.',
            'baseline_commit':'7803be750d23a9134e529e8f3124797b1f1517b9',
            'generic_reduction':'Any ETF(36,15) extension to dimension <=18 has a norm-six generated even residual lattice of rank <=3; rank may be padded to three.',
            'cores':{'cyclic':{'line_count':36,'rank':15,'frame_constant':12,
                               'all_signatures':16384,'projective_projections':len(VP),'projection_pool_sha256':digest(VP)},
                     'S3':{'line_count':36,'rank':15,'frame_constant':12,
                           'all_signatures':16384,'projective_projections':len(second['vectors']),
                           'signed_pool_contained_in_cyclic':True},
                     'attainment_controls':{'actual_57_line_systems':2,'rank':18,'pair_checks':3192}},
            'lattice_catalogue':{'classes':len(lattices),**stats,
                                  'gram_representatives':[r['gram']for r in lattices],
                                  'maximum_norm_six_shell_size':max(len(r['shells'][6])for r in lattices)},
            'fifty_direct_shell_exclusions':easy,
            'scaled_D3_cover':scaled_d3,'A2_plus_4_cover':a2,
            'graph_decision_count':len(decisions),'total_search_nodes':sum(d['nodes']for d in decisions),
            'small_graph_bruteforce_decisions':controls,
            'general_58_decided':False,'new_full_parent_spectra_excluded':0,
            'universal_five_line_templates_closed':0,
            'historical_frontier_recounted':False,
            'not_done':['Forcing either 36-line core in arbitrary 58 candidates',
                        'Classifying all 36-line tight-frame switching classes',
                        'Applying the new forbidden core to all universal five-line completions'],
            'not_formalized_in_Lean':True,'python':sys.version.split()[0],
            'seconds':time.monotonic()-start}
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=HERE/'verification.json')
    args=parser.parse_args();result=run()
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'verified':result['verified'],'scope':result['scope'],
                      'lattice_classes':result['lattice_catalogue']['classes'],
                      'graph_decisions':result['graph_decision_count'],
                      'search_nodes':result['total_search_nodes'],'seconds':result['seconds']},ensure_ascii=False,indent=2))
