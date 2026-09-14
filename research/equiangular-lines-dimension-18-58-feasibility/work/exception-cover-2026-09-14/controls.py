"""Small independent controls for the new general spectral cover.
No control's success is substituted for a complete high-degree run.
"""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import hashlib,itertools,json,random,subprocess,sys,time
import sympy as sp
from auxiliary import verify,library,X,interval,log_scaled
from global_cover import decompose,prepare,run_domain
from support import radius,point_lower
from evaluation import grid
from polynomial import moments,multiply,power,divides,children,exact_finish,real_poly
HERE=Path(__file__).resolve().parent


def decomposition_audit():
    L,ds,calls=decompose();dp={(0,0,0):1}
    for f in reversed(L):
        out=Counter();d,t,q=f['degree'],f['trace'],f['square_trace']
        for (n,T,Q),v in dp.items():
            for e in range((18-n)//d+1):
                if Q+e*q>21:break
                out[n+e*d,T+e*t,Q+e*q]+=v
        dp=out
    expected={}
    for (n,t,q),v in dp.items():
        d,T,Q=18-n,1-t,21-q
        if (d==0 and T==Q==0) or (d>0 and 4*Q>7*d and T*T<=d*Q and (T*T-Q)%2==0):expected[d,T,Q]=v
    assert expected=={tuple(d['domain']):len(d['multiplicities']) for d in ds}
    lib={tuple(f['polynomial']) for f in L}
    assert lib=={tuple(a*(-1)**i for i,a in enumerate(f)) for f in lib}
    E=sp.Poly.from_list(next(f['polynomial'] for f in L if f['degree']==8),X).as_expr();z=sp.Symbol('z')
    assert sp.cancel(z**8*E.subs(X,z+1/z)-sp.cyclotomic_poly(60,z))==0
    # The non-linear low exception factors are checked by exact factorization.
    assert all(sp.Poly.from_list(list(f),X).is_irreducible for f in lib)
    a=json.loads((HERE/'auxiliary.json').read_text())
    for f in a['polynomials']:
        p=sp.Poly.from_list(f,X);assert p.count_roots(0,5)==p.degree() and p.eval(5)!=0
    assert max(F(i[1]) for i in a['critical_intervals'])<5
    supports=[]
    for d,T,Q in expected:
        if not d:continue
        n,v=radius(d,Q)
        if (n,v)!=(5,1):assert F(n,v)**2>5 and point_lower(F(n,v)**2)>F(Q)-F(7*(d-1),4)
        supports.append([d,T,Q,n,v])
    return {'headers':len(expected),'multiplicity_vectors':sum(expected.values()),'independent_dp_states':len(dp),'recursive_calls':calls,'irreducible_exception_factors':len(L),'cyclotomic_60_identity':True,'support_certificates':supports}


def small_spectra(out,exe,fs,ts):
    L=[f['polynomial'] for f in library()];rows=[]
    for j,key in enumerate([(3,1,7),(4,0,8),(4,2,10),(5,1,9),(5,0,10),(5,1,13),(6,0,12),(7,1,13)]):
        n,t,q=key;ref=exact_finish(n,[1,-t,(t*t-q)//2],budget=1000000,seconds=120)
        assert ref['complete_outside_cuts']
        expected=sorted(p for p in ref['leaves'] if not any(divides(f,p) for f in L))
        for mode in (0,1,2):
            got=run_domain(list(key),out/f'small-{j}-{mode}',exe,fs,ts,seconds=120,nodes=1000000,energy=mode!=0,newton=mode!=0,evaluation=mode!=0,support=mode!=0,reflection=mode==2 and t==0)
            assert got['complete'] and got['polynomials']==expected,(key,mode)
        rows.append({'domain':key,'all_real_polynomials':len(ref['leaves']),'exception_coprime':len(expected)})
    # Direct coefficient boxes: the constant term has |product roots|<= (Q/n)^(n/2).
    boxes=[]
    for n,t,q in ((3,1,7),(4,0,8)):
        if n==3:
            M=int((F(q,n)**n)**F(1,2))+1
            vals=[[1,-t,(t*t-q)//2,c] for c in range(-M,M+1)]
        else:
            # |e3|<=C(4,3)*(Q/3)^(3/2) is a conservative finite bound.
            M=20;D=4;vals=[[1,-t,(t*t-q)//2,c,d] for c in range(-M,M+1) for d in range(-D,D+1)]
        real=sorted(p for p in vals if real_poly(p))
        ref=exact_finish(n,[1,-t,(t*t-q)//2],budget=100000,seconds=30);assert real==sorted(ref['leaves'])
        boxes.append({'domain':[n,t,q],'box_size':len(vals),'real_count':len(real)})
    return {'full_domains':rows,'direct_boxes':boxes}


def graph_control():
    here=HERE.parent/'route-review-2026-09-12';sys.path.insert(0,str(here))
    import construction,completion,exact
    blobs={'exact.py':'6c0bfd88aa517947972d5dec03f4c912be76cf91','completion.py':'6ad86613990ca9269260b221ca4040c87fa53549','construction.py':'b36e6a7cf4a620e6afe0b4d9558d8facb506da59'}
    for p,b in blobs.items():
        raw=(here/p).read_bytes();assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==b
    W,G=construction.build();B=exact.submatrix(G,construction.BASIS);V,C,D,A=completion.sphere(B)
    lookup={tuple(v):i for i,v in enumerate(V)};ids={}
    for j in range(57):
        if j in construction.BASIS:continue
        v=[G[i][j] for i in construction.BASIS];v=[a*v[0] for a in v];ids[j]=lookup[tuple(v)]
    mask=(1<<len(V))-1
    for j in construction.EXTRA_CORE:mask&=A[ids[j]]
    allowed=[i for i in range(len(V)) if mask>>i&1];graph,order=completion.reorder(A,allowed)
    seed=[order.index(i) for j,i in ids.items() if j not in construction.EXTRA_CORE]
    best,nodes=completion.maximum_clique(graph,seed);assert len(best)==33 and len(graph)==99
    # Exact reconstruction: no false 58 witness is inferred from a spectral row.
    vectors=[V[order[i]] for i in best];CC=exact.mul(vectors,C)
    assert all(sum(a*b for a,b in zip(v,w))==5*D for v,w in zip(vectors,CC))
    assert all(abs(sum(a*b for a,b in zip(CC[i],vectors[j])))==D for i in range(33) for j in range(i))
    # All 64 small actual Seidel matrices, many with noninteger spectra.
    noninteger=0;seen=set()
    for bits in range(64):
        G4=sp.eye(4)*5
        for b,(i,j) in enumerate(itertools.combinations(range(4),2)):G4[i,j]=G4[j,i]=1-2*((bits>>b)&1)
        P=sp.Poly((G4/2-2*sp.eye(4)).charpoly(X).as_expr(),X)
        assert all(a.q==1 for a in P.all_coeffs());coeff=list(map(int,P.all_coeffs()));assert moments(coeff,4)[:3]==[4,2,4]
        seen.add(tuple(coeff));noninteger+=any(f.degree()>1 for f,e in P.factor_list()[1])
    assert len(seen)==3 and noninteger==48
    return {'known_lines':57,'rank':18,'basis_positions':len(V),'fixed_core':24,'graph_vertices':99,'maximum_extension':33,'clique_nodes':nodes,'actual_small_matrices':64,'noninteger_spectra':noninteger,'source_blobs':blobs}


def main():
    out=HERE/'control-run';out.mkdir(exist_ok=True);t=time.monotonic();result={'auxiliary':verify(),'decomposition':decomposition_audit()};exe,fs,ts=prepare(out)
    result['spectra']=small_spectra(out,exe,fs,ts);print('SMALL SPECTRA PASS',flush=True)
    result['matrix']=graph_control();result['seconds']=time.monotonic()-t
    (out/'verification.json').write_text(json.dumps(result,indent=2)+'\n');print('CONTROL PASS',result['seconds'],flush=True)
if __name__=='__main__':main()
