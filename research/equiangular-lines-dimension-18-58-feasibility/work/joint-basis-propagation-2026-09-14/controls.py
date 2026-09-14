"""Finite soundness, damage-rejection, and actual-matrix controls."""
from __future__ import annotations
from copy import deepcopy
from itertools import combinations
from pathlib import Path
import argparse, gzip, json, random, time
from geometry import HERE, core, positions, graph_groups, joint_triples, require
from quota_terminal import bits, has_small_clique, color, propagate
from audit import Auditor, clique_exists
import exact
import completion
import construction


def graph_controls():
    rng=random.Random(581515)
    checks=0;instances=0;planted=0
    for n in range(4,11):
        for _ in range(12):
            adj=[0]*n
            for i in range(n):
                for j in range(i):
                    if rng.randrange(2):adj[i]|=1<<j;adj[j]|=1<<i
            for _ in range(8):
                P=rng.randrange(1<<n);vertices=list(bits(P))
                for k in range(5):
                    truth=any(all(adj[i]>>j&1 for i,j in combinations(t,2)) for t in combinations(vertices,k))
                    require(has_small_clique(adj,P,k)==truth==clique_exists(adj,P,k), 'small-clique control')
                    checks+=1
            quotas=[{'lower':rng.randrange(1,5),'mask':rng.randrange(1<<n)} for _ in range(3)]
            selected=[] if rng.randrange(2) else [rng.randrange(n)]
            P=(1<<n)-1
            for v in selected:P&=adj[v]
            valid=[]
            for Q in range(1<<n):
                if Q&~P:continue
                full=Q|sum(1<<i for i in selected)
                vs=list(bits(full))
                if not all(adj[i]>>j&1 for i,j in combinations(vs,2)):continue
                if all((full&q['mask']).bit_count()>=q['lower'] for q in quotas):valid.append(Q)
            result,deletions,conflict=propagate(adj,P,quotas,selected)
            require(all(not(Q&~result) for Q in valid), 'valid clique lost by propagation')
            require(conflict is None or not valid, 'false quota contradiction')
            bound=color(adj,result)['bound']
            require(all(Q.bit_count()<=bound for Q in valid), 'invalid coloring bound')
            planted+=len(valid);instances+=1
    return {'graphs':instances,'small_clique_queries':checks,'quota_feasible_cliques_preserved':planted}


def known_matrix_control():
    W,G=construction.build()
    ids=construction.BASIS+construction.EXTRA_CORE
    K=exact.submatrix(G,ids)
    P=positions(K,main_only=False)
    groups=list(graph_groups(P));require(len(groups)==1, 'known full-rank graph classes')
    graph=groups[0];lookup={tuple(h):i for i,h in enumerate(graph['H'].tolist())}
    seed=[]
    for j in range(57):
        if j in ids:continue
        h=[G[i][j] for i in ids];h=[v*h[0] for v in h];seed.append(lookup[tuple(h)])
    maximum,nodes=completion.maximum_clique(graph['adj'],seed)
    require(len(maximum)==33 and len(graph['adj'])==99, 'actual known57 control')
    require(exact.psd_rank(G)==(True,18), 'known Gram not rank18 PSD')
    return {'actual_lines':57,'rank':18,'fixed_core':24,'complete_positions':99,'maximum_extension':33,'python_nodes':nodes,
            'minimum_four_assumption_used':False}


def rejects(directory):
    aud=Auditor();count=0
    def rejection(f):
        nonlocal count
        try:f()
        except (ValueError,IndexError,KeyError):count+=1
        else:raise ValueError('damaged certificate was accepted')
    proof=json.loads(gzip.decompress((directory/'proof-tree.json.gz').read_bytes()))
    P=aud.positions(core())
    bad=deepcopy(proof);bad['children'].pop();rejection(lambda:aud.joint(P,bad))
    bad=deepcopy(proof);bad['children'][-1]=bad['children'][0];rejection(lambda:aud.joint(P,bad))
    bad=deepcopy(proof['quota']);bad['lower']+=1;rejection(lambda:aud.quota(core(),P['H'],bad))
    bad=deepcopy(proof['quota']);bad['ids'][1]=bad['ids'][0];rejection(lambda:aud.quota(core(),P['H'],bad))
    bad=core();bad[0][1]=bad[1][0]=0;rejection(lambda:positions(bad))
    rejection(lambda:joint_triples(positions(core()),max_raw=0))
    # A triangle with quota three: none of its vertices is deletable.
    adj=[6,5,3];qs=[(3,7)]
    bad={'selected':[],'target':3,'initial_size':3,'state':'CLOSED','kind':'QUOTA',
         'deletions':[[0,0]],'remaining_size':2,'conflict':0}
    rejection(lambda:aud.graph_proof(adj,qs,3,bad))
    bad={'selected':[],'target':4,'initial_size':3,'state':'CLOSED','kind':'COLOR','bound':1,'colors':[0,0,0]}
    rejection(lambda:aud.graph_proof(adj,[],4,bad))
    bad['state']='OPEN';rejection(lambda:aud.graph_proof(adj,[],4,bad))
    return {'damaged_or_guard_cases_rejected':count}


def run(directory):
    st=time.monotonic();result={'graph':graph_controls(),'known':known_matrix_control(),'rejection':rejects(directory),
                              'verified':True,'seconds':time.monotonic()-st}
    (directory/'controls.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2),flush=True)
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);a=p.parse_args();run(a.directory)
