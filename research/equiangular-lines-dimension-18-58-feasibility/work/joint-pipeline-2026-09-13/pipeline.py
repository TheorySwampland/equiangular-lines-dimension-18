"""One exact pilot: spectral frontier -> C12 core -> all anchors -> basis leaves.

The general spectrum frontier stays OPEN. The C12 pilot is a conditional
structural branch, not a replacement for a complete general basis cover.
"""
from __future__ import annotations
from pathlib import Path
import json,math,subprocess,time
import numpy as np
import sympy as sp
from common_matrix import cycle_core,positions,graph,extend,greedy_coloring,HERE,basis_frontier,witness
from probe_cycle import key
from spectrum import init,advance,interlacing_screen


def square_classes(d):
    lookup={int(x):math.prod(int(p) for p,e in sp.factorint(int(x)).items() if e%2) if x else 0 for x in set(d)}
    return np.array([lookup[int(x)] for x in d],dtype=np.int64)


def orbit_audit(P):
    """Explicit core automorphism transporters, not a presumed orbit count."""
    G=np.array(cycle_core());orbits={}
    for i,h in enumerate(P['H']):orbits.setdefault(key(h),[]).append(i)
    for ids in orbits.values():
        rep=P['H'][ids[0]];rsg=1 if int(rep[:6]@np.array([1,1,1,-1,-1,-1]))>0 else -1;rep=rep*rsg
        for i in ids:
            h=P['H'][i];sg=1 if int(h[:6]@np.array([1,1,1,-1,-1,-1]))>0 else -1;h=h*sg
            perm=[]
            for start in (0,3):
                available=list(range(start,start+3))
                for j in range(start,start+3):
                    a=next(a for a in available if h[a]==rep[j]);available.remove(a);perm.append(a)
            tail=next([6+(s+e*j)%12 for j in range(12)] for s in range(12) for e in (-1,1) if all(h[6+(s+e*j)%12]==rep[6+j] for j in range(12)))
            perm+=tail
            assert len(set(perm))==18 and np.array_equal(G[np.ix_(perm,perm)],G)
            assert np.array_equal(h[perm],rep)
    return sorted(orbits.items())


def pivot_data(Q,cls):
    A=Q['adj'];d=Q['d'];V=Q['V'];allowed=np.isin(square_classes(d),[0,cls])
    pivots=[i for i in range(len(d)) if allowed[i] and d[i]>0 and Q['orient'][i]>0]
    pivots.sort(key=lambda i:(-int(A[i,allowed].sum()),-int(d[i]),i))
    order={tuple(V[i]):j for j,i in enumerate(pivots)}
    po=np.array([order.get(tuple(v),-1) for v in V])
    return pivots,allowed,po


def pivot_branch(Q,pivots,allowed,po,j):
    p=pivots[j];ids=np.flatnonzero(allowed & Q['adj'][p] & ((Q['d']==0)|(po>=j)))
    B=Q['adj'][np.ix_(ids,ids)]
    order=sorted(range(len(ids)),key=lambda i:(-int(B[i].sum()),i))
    return p,ids[order],B[np.ix_(order,order)]


def original_plane_energy(Q,P0):
    v=Q['H'][:,:18][:,P0['basis']]
    return 5*P0['D']-np.einsum('ij,ij->i',v@P0['C'],v)


def write_instance(path,B,Q,ids,p,P0,anchor_energy):
    edges=np.argwhere(np.triu(B,1));en=original_plane_energy(Q,P0)
    text=f'{len(B)} {len(edges)}\n'+''.join(f'{a} {b}\n' for a,b in edges)
    text+=f"{Q['D']} {P0['D']} {int(Q['d'][p])} {int(anchor_energy+en[p])}\n"
    text+=''.join(f"{int(Q['d'][i])} {int(en[i])}\n" for i in ids)
    path.write_text(text)


def compile_solver(out:Path):
    subprocess.run(['g++','-O3','-std=c++17',str(HERE/'decision_joint.cpp'),'-o',str(out)],check=True)


def run(out:Path,nodes:int=300000,seconds:float=2.0,pivot_limit:int=440):
    out.mkdir(parents=True,exist_ok=True);st=time.monotonic()
    state=init(18,1,21);advance(state,10000,60)
    (out/'spectrum-state.json').write_text(json.dumps(state,separators=(',',':'))+'\n')
    K=cycle_core();P0=positions(K);orbits=orbit_audit(P0)
    screen=interlacing_screen(K,state['leaves'],state['pending'])
    rows=[];selected=None;general_frontier=basis_frontier()
    for k,(label,indices) in enumerate(orbits):
        a=indices[0];P=positions(extend(K,P0['H'][a]));Q=graph(P);cl=square_classes(Q['d']);groups=[]
        # Exact adjacency implies positive residuals of an edge share a class.
        assert not np.any(Q['adj'] & (Q['d'][:,None]>0) & (Q['d'][None,:]>0) & (cl[:,None]!=cl[None,:]))
        for c in sorted(set(map(int,cl))-{0}):
            ids=np.flatnonzero((cl==0)|(cl==c));C=Q['adj'][np.ix_(ids,ids)]
            colors=greedy_coloring(C);ub=max(colors,default=-1)+1
            groups.append({'class':c,'vertices':len(ids),'colors':ub,'state':'CLOSED_COLOR' if ub<39 else 'OPEN'})
        rows.append({'orbit':k,'size':len(indices),'anchor':P0['H'][a].tolist(),'vertices':len(Q['d']),'groups':groups})
        if k==0:selected=(Q,int(P0['d'][a]),P,extend(K,P0['H'][a]))
    Q,anchor_energy,P1,K1=selected;pivots,allowed,po=pivot_data(Q,1);results=[]
    exe=out/'decision_joint';compile_solver(exe)
    for j in range(min(pivot_limit,len(pivots))):
        p,ids,B=pivot_branch(Q,pivots,allowed,po,j);col=greedy_coloring(B);ub=max(col,default=-1)+1
        row={'pivot':j,'vertex':p,'vertices':len(ids),'colors':ub,'state':'CLOSED_COLOR' if ub<38 else 'OPEN'}
        if ub>=38:
            f=out/'instance.txt';write_instance(f,B,Q,ids,p,P0,anchor_energy)
            res=json.loads(subprocess.run([str(exe),str(f),'38',str(seconds),str(nodes),'1'],capture_output=True,text=True,check=True).stdout)
            row['search']=res
            if res['found_target']:
                # Return the full clique for independent common-Gram validation.
                row['graph_clique']=[p]+[int(ids[i]) for i in res['clique']]
                G=witness(K1,P1,Q,row['graph_clique']);assert len(G)==58
                (out/f'witness-{j}.json').write_text(json.dumps(G)+'\n');row['state']='ACTUAL_58_GRAM_VERIFIED'
            elif res['complete']:row['state']='CLOSED_SEARCH'
        results.append(row)
        result={'scope':'C12 conditional pilot; global core cover NOT executed','general_basis_frontier':[{'core':B,'dimension':18,'state':'OPEN_AT_RANK_4'} for B in general_frontier],
                'spectrum':{'visited':state['visited'],'emitted_basic':len(state['leaves']),'pending':len(state['pending']),'complete':state['complete'],'after_C12_interlacing':len(screen['emitted_kept']),'wildcard_retained':screen['has_unresolved_spectral_wildcard']},
                'core':{'size':18,'rank':P0['rank'],'signatures':P0['total_signs'],'positions':len(P0['V']),'orbits':rows},
                'pilot_basis':{'orbit':0,'square_class':1,'total':len(pivots),'processed':len(results),'leaves':results,'not_processed':list(range(len(results),len(pivots)))},'seconds':time.monotonic()-st}
        (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
        if j%50==0:print('basis',j,'open',sum(r['state']=='OPEN' for r in results),flush=True)
    print('DONE',result['spectrum'],'open basis',sum(r['state']=='OPEN' for r in results),'s',result['seconds'],flush=True)
    return result

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,default=HERE/'run');ap.add_argument('--nodes',type=int,default=300000);ap.add_argument('--seconds',type=float,default=2);ap.add_argument('--pivots',type=int,default=440);a=ap.parse_args()
    run(a.out,a.nodes,a.seconds,a.pivots)
