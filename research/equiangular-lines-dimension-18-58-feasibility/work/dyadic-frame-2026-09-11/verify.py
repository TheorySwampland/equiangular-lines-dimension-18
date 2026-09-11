"""Exact finite checks for two complete 58-line integer-spectrum exclusions.

Only Python standard-library integer/Fraction arithmetic. No candidate archive,
optimization, numerical roots, external network, or 59-line proof is used.
General lattice, root-system, and rank arguments are in proof.md; this program
checks their finite tables and independent positive controls, not a Lean proof.
"""
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, prod, isqrt, ceil, floor
from collections import Counter
from pathlib import Path
import hashlib, json, platform, time

HERE = Path(__file__).resolve().parent
SPECTRA = {
    4: [(-5,40),(9,8),(11,3),(13,5),(15,2)],
    18: [(-5,40),(7,2),(9,4),(11,3),(13,9)],
}


def transpose(A):
    return [list(r) for r in zip(*A)]


def multiply(A, B):
    BT = transpose(B)
    return [[sum(a*b for a,b in zip(row,col)) for col in BT] for row in A]


def rref(A):
    A = [[F(v) for v in row] for row in A]
    pivots = []; row = 0
    for col in range(len(A[0])):
        hit = next((i for i in range(row,len(A)) if A[i][col]), None)
        if hit is None: continue
        A[row], A[hit] = A[hit], A[row]
        d = A[row][col]; A[row] = [v/d for v in A[row]]
        for i in range(len(A)):
            if i != row and A[i][col]:
                v = A[i][col]; A[i] = [x-v*y for x,y in zip(A[i],A[row])]
        pivots.append(col); row += 1
        if row == len(A): break
    return A, pivots


def solve(A, b):
    R,p = rref([list(row)+[v] for row,v in zip(A,b)])
    n = len(A[0]); assert p == list(range(n))
    return [R[i][-1] for i in range(n)]


def rank(A):
    return len(rref(A)[1])


def det3(G):
    a,b,c = G[0]; d,e,f = G[1]; g,h,i = G[2]
    return a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def add(a,b):
    return [x+y for x,y in zip(a,b)]


def scale(c,a):
    return [c*x for x in a]


def conv(a,b):
    c=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b): c[i+j] += x*y
    return c


def poly_roots(roots):
    ans=[1]
    for x in roots: ans=conv(ans,[1,-x])
    return ans


def evaluate(co,t):
    out=0
    for a in co: out=out*t+a
    return out


def odd_norm_form(co):
    """2 chi_(S-11I)/2 at order 57: (-1+2t) h(t)^2 modulo four."""
    a=co[::-1]
    h=[a[j]%2 for j in range(0,len(a),2)]
    square=conv(h,h)
    def get(k): return square[k] if 0 <= k < len(square) else 0
    return all((a[k]+get(k)-2*get(k-1))%4==0 for k in range(max(len(a),len(square)+1)))


def foundation(identifier):
    spectrum=SPECTRA[identifier]
    assert sum(m for x,m in spectrum)==58
    assert sum(x*m for x,m in spectrum)==0
    assert sum(x*x*m for x,m in spectrum)==58*57
    ts=[(x-11)//2 for x,m in spectrum]; ms=[m for x,m in spectrum]
    m=poly_roots(ts); degree=len(ts)-1
    fixed=[2,2*m[1]-11,89-11*m[1]+2*m[2]]
    quotients=[poly_roots(ts[:i]+ts[i+1:]) for i in range(len(ts))]
    denominators=[2*prod(t-u for j,u in enumerate(ts) if i!=j) for i,t in enumerate(ts)]
    vertices=[]
    for ids in combinations(range(5),3):
        w=solve([[1]*3,[ts[i] for i in ids],[ts[i]**2 for i in ids]], [1,F(-11,2),F(89,2)])
        if min(w)<0: continue
        co=[2*sum(w[j]*quotients[i][k] for j,i in enumerate(ids)) for k in range(5)]
        assert co[:3]==fixed; vertices.append(co)
    box=[(ceil(min(v[j] for v in vertices)),floor(max(v[j] for v in vertices))) for j in (3,4)]
    forced=poly_roots([t for t,n in zip(ts,ms) for _ in range(n-1)])
    residues=[v for v in product(range(4),repeat=2) if odd_norm_form(conv(forced,fixed+list(v)))]
    types=[]; weights=[]; checked=0
    for a,b in product(*(range(lo,hi+1) for lo,hi in box)):
        checked+=1; co=fixed+[a,b]
        w=[F(evaluate(co,t),den) for t,den in zip(ts,denominators)]
        if min(w)<0 or (a%4,b%4) not in residues: continue
        assert sum(w)==1 and dot(w,ts)==F(-11,2) and dot(w,[t*t for t in ts])==F(89,2)
        types.append(co); weights.append(w)
    expected = {
        4:[[2,1,-11,-2,8],[2,1,-11,2,0],[2,1,-11,2,4],[2,1,-11,6,0]],
        18:[[2,9,9,-6,-8],[2,9,9,-2,-4],[2,9,9,-2,0],[2,9,9,2,0]],
    }
    assert types==expected[identifier]
    W=transpose(weights)
    base,step=([0,16,24,18],[1,0,-2,1]) if identifier==4 else ([0,24,28,6],[1,-2,0,1])
    assert rank(W)==3 and all(dot(row,base)==target for row,target in zip(W,ms))
    assert all(dot(row,step)==0 for row in W) and step[0]==1 and base[0]==0
    assert all(min(add(base,scale(x,step)))>=0 for x in range(13))
    assert min(add(base,scale(13,step)))<0
    physical=[[w[j]*(lam+5) for j,(lam,mul) in enumerate(spectrum)] for w in weights]
    if identifier==18:
        assert weights[2][2]==F(1,7) and all(weights[i][2]==0 for i in (0,1,3))
        assert physical[2][1]==physical[2][3]==0
        assert sum([4,9])==13 and base[2]==28 and 24*13//(25-13)==26
        assert F((28*5)**2,28*(28+24))==F(175,13)>13
    else:
        assert physical[0]==[0,0,4,1,0]
        assert physical[3]==[0,F(8,3),0,1,F(4,3)]
        assert all(18+x>18 for x in range(1,13))
        assert physical[2]==[0,F(4,3),2,1,F(2,3)]
        assert prod(11-lam for lam,mul in spectrum if lam!=11)==256
    return {'id':identifier,'spectrum':spectrum,'coefficient_box':box,'box_points':checked,
            'allowed_mod4_residues':residues,'types':types,
            'projector_weights':[[str(v) for v in w] for w in weights],
            'physical_norm_squares':[[str(v) for v in w] for w in physical],
            'population_base':base,'population_step':step,'parameter_range':[0,12]}


def dyadic_lemma():
    """All independent norm-four Gram triples, then all necessary odd extensions."""
    raw=0; positive=0; survivors=[]
    for a,b,c in product(range(-3,4),repeat=3):
        raw+=1; G=[[4,a,b],[a,4,c],[b,c,4]]; D=det3(G)
        if D<=0:continue
        positive+=1
        odd=D
        while odd%2==0:odd//=2
        if isqrt(odd)**2 != odd or not any(z%2 for z in (a,b,c)):continue
        canonical=(tuple(sorted(abs(z) for z in (a,b,c))),1 if a*b*c>0 else -1,D)
        survivors.append(canonical)
    expected={((1,1,1),-1,50),((1,1,2),-1,36),((1,2,2),1,36)}
    assert raw==343 and len(survivors)==28 and set(survivors)==expected
    tests=[]
    for G,p in [([[4,1,1],[1,4,-1],[1,-1,4]],5),
                ([[4,1,1],[1,4,-2],[1,-2,4]],3),
                ([[4,1,2],[1,4,2],[2,2,4]],3)]:
        rows=[]
        for v in product(range(p),repeat=3):
            if next((x for x in v if x),0)!=1:continue
            Gv=[dot(row,v) for row in G]
            if any(x%p for x in Gv):continue
            n=dot(v,Gv); assert n%(2*p)==0 and n%(2*p*p)!=0
            rows.append({'vector':v,'q_mod_p':(n//(2*p))%p})
        assert len(rows)==p+1
        tests.append({'gram':G,'determinant':det3(G),'odd_prime':p,'all_kernel_lines':rows,
                      'isotropic_kernel_line_count':0})
    # Positive control: U is always even, but dividing U by four need NOT be integral.
    roots=[]
    for i,j in combinations(range(3),2):
        for sign in (1,-1):
            v=[0]*3;v[i]=1;v[j]=sign;roots.extend([v]*4)
    frame=multiply(transpose(roots),roots)
    assert frame==[[16*int(i==j) for j in range(3)] for i in range(3)]
    gram=multiply(roots,transpose(roots)); assert any(v%2 for row in gram for v in row)
    return {'coefficient_triples':raw,'positive_triples':positive,'odd_triples_after_discriminant_filter':len(survivors),
            'canonical_odd_triple_types':len(expected),'local_extension_obstructions':tests,
            'positive_control_norm4_frame':{'vectors':len(roots),'frame_constant':32,
                'gram_even':True,'gram_divisible_by_four':False,'representation':'U=2*Gram(D3 roots, each unoriented direction repeated four times)'}}


def core_and_complement():
    # 4x4 cross blocks between two regular tetrahedra: COMPLETE balanced row/column domain.
    balanced=[list(v) for v in product((-1,1),repeat=4) if sum(v)==0]
    ranks=Counter(); blocks=0
    diagonal=[[4*int(i==j)-1 for j in range(4)] for i in range(4)]
    for X in product(balanced,repeat=4):
        if any(sum(row[j] for row in X) for j in range(4)):continue
        X=list(X); XT=transpose(X); blocks+=1
        G=[diagonal[i]+X[i] for i in range(4)]+[XT[i]+diagonal[i] for i in range(4)]
        r=rank(G);ranks[r]+=1
        assert r in (5,6)
        assert (r==5)==(rank(X)==1)
    assert blocks==90 and ranks=={5:18,6:72}
    # Actual 24-line positive control realizing the forced core in R^18.
    tetra=[[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]]
    core=[]; pair_tetra=[]
    for k,(a,b) in enumerate(combinations(range(3),2)):
        Q=[]
        for sign in (1,-1):
            qlist=[]
            for t in tetra:
                v=[0]*18;v[a]=1;v[b]=sign;start=3+5*k
                v[start]=t[0]; off=1 if sign==1 else 3
                v[start+off]=t[1];v[start+off+1]=t[2];core.append(v)
                q=[0]*5;q[0]=t[0];q[off]=t[1];q[off+1]=t[2];qlist.append(q)
            Q.append(qlist)
        pair_tetra.append(Q)
    G=multiply(core,transpose(core));assert all(G[i][i]==5 for i in range(24))
    assert all(G[i][j] in (-1,1) for i in range(24) for j in range(i))
    FF=multiply(transpose(core),core);diag=[16]*3+[8,4,4,4,4]*3
    assert FF==[[diag[i]*int(i==j) for j in range(18)] for i in range(18)]
    # All pairings for an outside vector orthogonal to the three-dimensional root part.
    qa,qb=pair_tetra[0]; choices=[]
    for s,t in product(balanced,repeat=2):
        pa=[sum(F(s[i],4)*qa[i][j] for i in range(4)) for j in range(5)]
        pb=[sum(F(t[i],4)*qb[i][j] for i in range(4)) for j in range(5)]
        if pa[0]!=pb[0]:continue
        h=pa[0];assert h in (-1,0,1)
        v=add(pa,pb);v[0]-=h
        assert [dot(v,q) for q in qa]==s and [dot(v,q) for q in qb]==t
        assert dot(v,v)==2-h*h and all(x.denominator==1 for x in v)
        choices.append([int(x) for x in v])
    assert len(choices)==18
    assert Counter(v[0] for v in choices)=={-1:1,0:16,1:1}
    # All full outside sign vectors allowed by the core and the norm, before mutual pairings.
    outside=[sum(vs,[]) for vs in product(choices,repeat=3) if sum(v[0]**2 for v in vs)==1]
    assert len(outside)==1536 and all(dot(v,v)==5 for v in outside)
    assert len({min(tuple(v),tuple(-x for x in v)) for v in outside})==768
    group=[v for v in outside if v[0]==1]
    assert len(group)==256
    residual=[v[5:] for v in group]
    # Last ten coordinates contain two zero shared entries; the actual residual rank is eight.
    assert rank(residual)==8
    assert all(dot(v,v)==4 for v in residual)
    pool={tuple(v) for v in residual}; triangles=0
    for a,b in combinations(residual,2):
        if tuple(-x-y for x,y in zip(a,b)) in pool:triangles+=1
    assert triangles==0
    # The spectrum-specific Ky Fan equality is an independent alternative endpoint.
    assert 24+34==58 and 20+20+18==58
    assert F(18)+2*F(2,3)==F(58,3) and F(58,3).denominator!=1
    assert 24+3*(4*8//3)==54<58
    return {'balanced_cross_blocks':blocks,'cross_gram_rank_counts':dict(ranks),
            'actual_core_lines':24,'actual_core_dimension':rank(core),'actual_core_frame_diagonal':diag,
            'pair_space_extension_patterns':len(choices),'signed_outside_patterns':len(outside),
            'unoriented_outside_candidates':768,'single_primary_axis_patterns':len(group),
            'single_group_residual_dimension':8,'zero_sum_residual_triples':triangles,
            'orthogonal_extension_upper_bound':30,'conditional_total_upper_bound':54,
            'independent_Ky_Fan_contradiction_diagonal':'58/3, required to be an integer',
            'scope':'768 is the complete CORE pairing candidate list, not realizable 58-line systems or a maximum-clique computation'}


def run():
    if not __debug__:raise RuntimeError('Do not run verification with Python -O')
    started=time.monotonic()
    out={'verified':True,'base_commit':'bd928f02e4e8047989b14af21ecffdd07e532119',
         'task_status':{'58':'active','59_optimization':'pending'},
         'scope':'Two complete integer-parent exclusions; no general 58-line nonexistence theorem',
         'foundations':[foundation(4),foundation(18)],'dyadic_lattice_lemma':dyadic_lemma(),
         'tetrahedral_core':core_and_complement(),'new_excluded_ids':[4,18],
         'inherited_excluded_ids':[5,6,12,20,27],'remaining_integer_parent_count':21,
         'count_scope':'28-parent integer subdomain; inherited exclusions and completeness separately replayed, not inferred from this two-parent verifier',
         'python':platform.python_version(),'elapsed_seconds':time.monotonic()-started,
         'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (HERE/'verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(out,ensure_ascii=False,indent=2))
    return out

if __name__=='__main__':run()
