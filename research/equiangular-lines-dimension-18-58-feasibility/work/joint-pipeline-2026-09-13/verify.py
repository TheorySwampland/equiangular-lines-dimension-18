"""Fresh controls and finite audits. Does not certify global 58 nonexistence."""
from __future__ import annotations
import sys,json,time,hashlib,random,subprocess,itertools
from pathlib import Path
from fractions import Fraction as F
import numpy as np
import sympy as sp
from common_matrix import *
from spectrum import init,advance,locate,matrix_polynomial,interlacing_screen
from pipeline import orbit_audit,pivot_data,pivot_branch,compile_solver
import construction,completion,exact

BASE='2534dfeb63ce5bf2ee8af74e31a23e72c6268872'
SOURCES={
'route-review-2026-09-12/exact.py':'6c0bfd88aa517947972d5dec03f4c912be76cf91',
'route-review-2026-09-12/completion.py':'6ad86613990ca9269260b221ca4040c87fa53549',
'route-review-2026-09-12/construction.py':'b36e6a7cf4a620e6afe0b4d9558d8facb506da59',
'high-factor-frontier-2026-09-11/enumerate_factor.py':'cbad57ce83075c7453c062290a09597778696f18',
'pillar-kernel-2026-09-12/decision.cpp':'3158224e1488f8346646d314d0db8a34c5830cf8'}


def source_check():
    for p,expected in SOURCES.items():
        raw=(HERE.parent/p).read_bytes();actual=hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()
        assert actual==expected,(p,actual)
    return SOURCES


def spectrum_controls():
    rows=[]
    for n,T,Q in [(3,0,0),(4,2,4),(5,1,7),(5,1,9),(6,0,10),(7,1,11)]:
        states=[]
        for force in (False,True):
            z=init(n,T,Q);z['use_forced_completion']=force;advance(z,100000,60);assert z['complete'];states.append(z)
        assert sorted(states[0]['leaves'])==sorted(states[1]['leaves'])
        chunk=init(n,T,Q)
        while not chunk['complete']:
            advance(chunk,7,60);chunk=json.loads(json.dumps(chunk))
        assert sorted(chunk['leaves'])==sorted(states[1]['leaves'])
        rows.append({'n':n,'T':T,'Q':Q,'polynomials':len(chunk['leaves']),'nodes_unforced':states[0]['visited'],'nodes_forced':states[1]['visited']})
    z=init(4,2,4);advance(z,10000,60);seen=set();nonintegral=0
    for bits in range(64):
        G=5*np.eye(4,dtype=np.int64)
        for b,(i,j) in enumerate(itertools.combinations(range(4),2)):G[i,j]=G[j,i]=1-2*((bits>>b)&1)
        p=matrix_polynomial(G.tolist(),shift=2);coeff=list(map(int,p.all_coeffs()));assert locate(z,coeff)=='emitted';seen.add(tuple(coeff))
        nonintegral+=any(f.degree()>1 for f,m in p.factor_list()[1])
    assert seen==set(map(tuple,z['leaves']))
    # The inherited irreducible generator must agree on its narrower scope.
    import enumerate_factor as old
    f=old.enum(5,1,9,HERE/'audit-factor.json')
    all5=init(5,1,9);advance(all5,10000,60)
    irr=[p for p in all5['leaves'] if sp.Poly.from_list(p,sp.Symbol('x')).is_irreducible]
    assert sorted(irr)==f['polynomials'] and len(irr)>0
    bases=basis_frontier();assert len(bases)==8
    normalized=set()
    for bits in range(64):
        G=5*np.eye(4,dtype=np.int64)
        for b,(i,j) in enumerate(itertools.combinations(range(4),2)):G[i,j]=G[j,i]=1-2*((bits>>b)&1)
        signs=np.r_[1,G[0,1:]];G=signs[:,None]*G*signs[None,:];normalized.add(tuple(map(tuple,G)))
    assert set(tuple(map(tuple,B)) for B in bases)==normalized
    return {'complete_comparisons':rows,'actual_four_line_matrices':64,'noninteger_spectrum_controls':nonintegral,'irreducible_factor_count':len(irr),'complete_rank_four_basis_prefixes':len(bases)}


def known_control():
    W,G=construction.build();B=exact.submatrix(G,construction.BASIS)
    V,C,D,adj=completion.sphere(B);lookup={tuple(v):i for i,v in enumerate(V)}
    ids={}
    for j in range(57):
        if j in construction.BASIS:continue
        v=[G[i][j] for i in construction.BASIS];v=[x*v[0] for x in v];ids[j]=lookup[tuple(v)]
    extras=[ids[j] for j in construction.EXTRA_CORE];mask=(1<<len(V))-1
    for i in extras:mask &= adj[i]
    allowed=[i for i in range(len(V)) if mask>>i&1];A,order=completion.reorder(adj,allowed)
    seed=[order.index(i) for j,i in ids.items() if j not in construction.EXTRA_CORE]
    best,nodes=completion.maximum_clique(A,seed)
    K=exact.submatrix(G,construction.BASIS+construction.EXTRA_CORE);P=positions(K);Q=graph(P)
    old_index=[lookup[tuple(v)] for v in Q['H'][:,:18]]
    assert set(old_index)==set(allowed)
    assert all(bool(Q['adj'][i,j])==bool(adj[a]>>b&1) for i,a in enumerate(old_index) for j,b in enumerate(old_index))
    assert len(best)==33 and len(Q['adj'])==99
    invmap={v:i for i,v in enumerate(old_index)}
    actual=witness(K,P,Q,[invmap[order[i]] for i in best]);assert len(actual)==57
    G56=[row[:56] for row in G[:56]];p=matrix_polynomial(G56);assert all(a.q==1 for a in p.all_coeffs())
    screen=interlacing_screen(K,[list(map(int,p.all_coeffs()))],[])
    assert len(screen['emitted_kept'])==1 and not screen['empty_certified']
    return {'actual_lines':57,'rank':18,'basis_positions':len(V),'fixed_core':24,'graph_vertices':len(allowed),'maximum_extension':len(best),'nodes':nodes,'known_56_spectrum':list(map(int,p.all_coeffs())),'independent_full_graph_equal':True}


def c12_control():
    K=cycle_core();P0=positions(K);orbits=orbit_audit(P0)
    _,ids=orbits[0];P1=positions(extend(K,P0['H'][ids[0]]));Q=graph(P1);pivots,allowed,po=pivot_data(Q,1)
    tested=[]
    for j in (0,19,439):
        p=pivots[j];K1=extend(K,P0['H'][ids[0]]);K2=extend(K1,Q['H'][p]);R=graph(positions(K2))
        candidates={}
        for i,h in enumerate(Q['H']):candidates.setdefault(tuple(h),[]).append(i)
        mapping=[]
        for h,v in zip(R['H'],R['V']):
            matches=candidates[tuple(h[:19])];v1=h[P1['basis']]
            dot=int(v1@P1['C']@Q['V'][p]);diff=int(h[19])*Q['D']-dot
            orient=1 if diff>=0 else -1
            hits=[i for i in matches if Q['d'][i]==0 or Q['orient'][i]==orient]
            assert len(hits)==1;mapping.append(hits[0])
        assert len(set(mapping))==len(mapping) and set(mapping)==set(np.flatnonzero(Q['adj'][p]))
        assert np.array_equal(R['adj'],Q['adj'][np.ix_(mapping,mapping)])
        tested.append({'pivot':j,'full_rank_core':20,'rank':18,'fresh_positions':len(mapping)})
    empty_screen=interlacing_screen(K,[],[[1,-1,-10]])
    assert not empty_screen['empty_certified'] and empty_screen['has_unresolved_spectral_wildcard']
    return {'rank':P0['rank'],'positions':len(P0['H']),'orbits':len(orbits),'all_transporters_checked':True,'fresh_full_rank_checks':tested,'missing_spectral_prefix_never_dropped':True}


def energy_controls():
    k,R=sp.symbols('k R');delta=17*(k+24)-25*k
    expr=delta*R**2+(k+24)*(290-R)**2-820*k*(290-R)+17*82**2*k-4756*delta
    assert sp.expand(expr-((432-7*k)*R**2-240*(58-k)*R+1344*(58-k)))==0
    delta=16*42-25*18
    expr=delta*R**2+2*42*(290-R)**2-820*2*18*(290-R)+2*16*82**2*18-2*4756*delta
    assert sp.expand(expr-(306*R**2-19200*R+264960))==0
    checked=0
    # Independent exact instances of the general trace-projection inequality.
    for bits in range(64):
        G=sp.eye(4)*5
        for b,(i,j) in enumerate(itertools.combinations(range(4),2)):G[i,j]=G[j,i]=1-2*((bits>>b)&1)
        for k0 in (2,3):
            B=G[:k0,:k0];V=G[:k0,:];R0=20-sp.trace(B.inv()*V*V.T);m=4-k0;dd=k0*(k0+24)-25*k0
            value=dd*R0**2+m*(k0+24)*(20-R0)**2-10*m*28*k0*(20-R0)+m*k0*28**2*k0-m*112*dd
            assert value<=0;checked+=1
    return {'symbolic_specializations':2,'actual_matrix_projection_checks':checked}


def solver_controls():
    exe=HERE/'audit-decision';compile_solver(exe);rng=random.Random(5818);cases=0
    for n in range(1,11):
        for _ in range(6):
            B=np.zeros((n,n),bool)
            for i in range(n):
                for j in range(i):B[i,j]=B[j,i]=rng.random()<0.5
            target=rng.randrange(1,n+1);truth=any(all(B[i,j] for i,j in itertools.combinations(c,2)) for c in itertools.combinations(range(n),target))
            e=np.argwhere(np.triu(B,1));f=HERE/'audit-instance.txt';f.write_text(f'{n} {len(e)}\n'+''.join(f'{i} {j}\n' for i,j in e)+'1 1 0 0\n'+'0 0\n'*n)
            r=json.loads(subprocess.run([str(exe),str(f),str(target),'10','1000000','0'],capture_output=True,text=True,check=True).stdout)
            assert r['complete'] and r['found_target']==truth
            if truth:assert len(r['clique'])==target and all(B[i,j] for i,j in itertools.combinations(r['clique'],2))
            cases+=1
    # Exercise the actual C++ interval predicate against exact rational minima.
    cpp=HERE/'audit-predicate.cpp';cpp.write_text('#define main hidden_main\n#include "decision_joint.cpp"\n#undef main\nint main(){long long a,b,c,l,h,d;while(std::cin>>a>>b>>c>>l>>h>>d)std::cout<<misses(a,b,c,l,h,d)<<"\\n";}\n')
    pred=HERE/'audit-predicate';subprocess.run(['g++','-O2','-std=c++17',str(cpp),'-o',str(pred)],check=True,capture_output=True)
    tests=[];expected=[]
    for _ in range(2000):
        a=rng.randrange(1,500);b=rng.randrange(-20000,20000);c=rng.randrange(-100000,300000);d=rng.randrange(1,1000);l=rng.randrange(0,100000);h=l+rng.randrange(0,100000)
        x=min(F(h,d),max(F(l,d),F(-b,2*a)));v=a*x*x+b*x+c
        tests.append(f'{a} {b} {c} {l} {h} {d}');expected.append(v>0)
    values=list(map(int,subprocess.run([str(pred)],input='\n'.join(tests)+'\n',capture_output=True,text=True,check=True).stdout.split()))
    # The predicate is conservative when an everywhere-positive quadratic straddles its vertex.
    assert len(values)==len(expected) and all(not found or truth for found,truth in zip(values,expected))
    return {'brute_force_graphs':cases,'exact_cpp_interval_tests':len(values)}


def main():
    st=time.monotonic();out={'baseline':BASE,'source_blobs':source_check()}
    for name,f in [('spectrum',spectrum_controls),('known',known_control),('C12',c12_control),('energy',energy_controls),('solver',solver_controls)]:
        out[name]=f();print(name,out[name],flush=True)
        (HERE/'verification.json').write_text(json.dumps(out,indent=2)+'\n')
    out['seconds']=time.monotonic()-st;(HERE/'verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print('PASS',out['seconds'],flush=True)
if __name__=='__main__':main()
