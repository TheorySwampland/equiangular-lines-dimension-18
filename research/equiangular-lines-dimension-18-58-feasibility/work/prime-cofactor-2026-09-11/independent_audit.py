"""Optional independent ambient-root and exact linear-algebra audit.

This audit uses SymPy, but does not import the producer's matrix arithmetic
or its Cartan reflection enumerator. It verifies the numerical root data and
histogram tables, not the general ADE classification theorem.
"""
from itertools import product,combinations
from pathlib import Path
import json,time
import sympy as sp

HERE=Path(__file__).resolve().parent


def exceptional():
    raw=[]
    for i,j in combinations(range(8),2):
        for a,b in product((-2,2),repeat=2):
            v=[0]*8;v[i]=a;v[j]=b;raw.append(tuple(v))
    raw += [v for v in product((-1,1),repeat=8) if sum(t<0 for t in v)%2==0]
    out={}
    for rank in (6,7,8):
        rs=[v for v in raw if (rank==8 or v[6]+v[7]==0) and (rank>=7 or v[5]+v[6]==0)]
        positive={v for v in rs if next(x for x in v if x)>0}
        simple=[]
        for r in sorted(positive):
            if not any(tuple(x-y for x,y in zip(r,a)) in positive for a in positive):simple.append(r)
        assert len(simple)==rank
        B=sp.Matrix(simple)/2;C=B*B.T
        assert set(C).issubset({-1,0,2}) and C.det()=={6:3,7:2,8:1}[rank]
        weights=C.inv()*B
        rows=[]
        for j in range(rank):
            z=weights.row(j);norm=(z*z.T)[0]
            if norm>sp.Rational(3,2):continue
            hs=[sum(z[i]*r[i]/2 for i in range(8)) for r in rs]
            assert set(hs).issubset({-1,0,1})
            rows.append((str(norm),sum(h==1 for h in hs)))
        expected={6:[('4/3',16)]*2,7:[('3/2',27)],8:[]}[rank]
        assert sorted(rows)==sorted(expected)
        out[f'E{rank}']={'ambient_roots':len(rs),'simple_roots':simple,
            'cartan_determinant':int(C.det()),'weights_norm_and_height_count':rows}
    return out


def histograms(norms,m):
    # Loop over zero count first. No calls to verify_prime.histograms.
    result=[]
    for n0 in range(59):
        for n1 in range(59-n0):
            n2=58-n0-n1
            if n1*norms[0]+n2*norms[1]!=16*m:continue
            if n1*norms[0]**2+n2*norms[1]**2 <= 24*m+sp.Rational((16*m)**2,82):
                result.append([n0,n1,n2])
    return result


def run():
    start=time.monotonic();generated=json.loads((HERE/'verification.json').read_text())
    finite=generated['prime_arithmetic'];checks=0
    for m in (1,5,7):
        assert sorted(histograms((2,4),m))==sorted(finite['binary_histograms'][str(m)]);checks+=1
    for m in (3,5,7):
        for key,norm in [('norm2_class',sp.Rational(4,3)),('norm4_class',sp.Rational(8,3))]:
            assert sorted(histograms((norm,4),m))==sorted(finite['ternary_histograms'][str(m)][key]);checks+=1
    roots=exceptional()
    # Direct all-mod-3 rank by reduction of all minors, not Gaussian modular elimination.
    counts={}
    for a,b,c,d,e,f in product(range(3),repeat=6):
        C=sp.Matrix([[a,b,c],[b,d,e],[c,e,f]])
        if C.det()%3:r=3
        elif any(C.extract(I,J).det()%3 for I in combinations(range(3),2) for J in combinations(range(3),2)):r=2
        elif any(C):r=1
        else:r=0
        counts[r]=counts.get(r,0)+1
    assert {str(k):v for k,v in counts.items()}==finite['ternary_rank_histogram']
    out={'verified':True,'histogram_sets_independently_rebuilt':checks,
         'exceptional_root_models':roots,'mixed_minor_rank_histogram':counts,
         'scope':'Independent finite arithmetic and root data; no general 58-line solution or Lean formalization',
         'sympy':sp.__version__,'seconds':time.monotonic()-start}
    (HERE/'independent-audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(out,ensure_ascii=False,indent=2));return out

if __name__=='__main__':run()
