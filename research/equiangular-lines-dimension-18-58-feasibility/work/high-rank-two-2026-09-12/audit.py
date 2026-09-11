"""Independent finite audit of the new row geometry, optional SymPy dependency.

Reconstructs the three-class table in rank/total-cardinality order, and checks
pair admissibility by two PSD determinants rather than the primary inequalities.
"""
from pathlib import Path
from itertools import product, combinations
from fractions import Fraction as F
import json, random, time
import sympy as s
import verify

HERE=Path(__file__).resolve().parent

def independent_classes():
    out=set();checks=0
    for m in range(1,18):
        for n in range(1,59):
            n4=8*m-n
            n2=n-n4
            if min(n2,n4)<0:continue
            for a in range(n//3+1):
                for b in range(a,(n-a)//2+1):
                    c=n-a-b
                    sizes=(a,b,c)
                    for norm in product((2,4),repeat=3):
                        if any(t==0 and g==4 for t,g in zip(sizes,norm)):continue
                        if sum(t for t,g in zip(sizes,norm) if g==4)!=n4:continue
                        checks+=1;good=True
                        for t,g in zip(sizes,norm):
                            if not t:continue
                            outside=n-t
                            if g==4:
                                if outside!=40:good=False;break
                            else:
                                repeat=F(32-outside,4)
                                if repeat.denominator!=1 or not 1<=repeat<=4:good=False;break
                                directions=F(t,repeat)
                                if directions.denominator!=1 or directions>m:good=False;break
                        if good:out.add((m,sizes,norm))
    return out,checks

def rational_seidel_controls():
    rng=random.Random(580912);x=s.Symbol('x');matrices=proj=identities=0
    for n in (2,4,6):
        for sample in range(8):
            S=s.zeros(n)
            for i,j in combinations(range(n),2):S[i,j]=S[j,i]=rng.choice((-1,1))
            G=S+5*s.eye(n);matrices+=1
            # Gershgorin ensures PSD for n<=6.
            factors=s.factor_list(G.charpoly(x).as_expr(),x)[1]
            f=s.Poly(s.prod(g for g,_ in factors),x)
            for p,_ in factors:
                p=s.Poly(p,x)
                if p.degree()!=1:continue
                lam=-p.nth(0)/p.nth(1)
                if lam<=0:continue
                q=f.exquo(p);Q=s.zeros(n)
                for coef in q.all_coeffs():Q=Q*G+coef*s.eye(n)
                P=Q/q.eval(lam);K=lam*P
                assert P*P==P and G*K==lam*K
                for i in range(n):
                    g=K[i,i]
                    assert sum(K[i,j]**2 for j in range(n) if i!=j)==(lam-g)*g
                    assert sum(S[i,j]*K[i,j] for j in range(n) if i!=j)==(lam-5)*g
                    identities+=2
                    if g>1:
                        # Collinear projected directions, allowing orientation reversal.
                        reps=sum(K[j,j]==g and K[i,j]**2==g*g for j in range(n))
                        assert reps*(g-1)<=4
                proj+=1
    return {'actual_Seidel_matrices':matrices,'rational_projectors':proj,'exact_row_identities':identities,
            'scope':'Actual small PSD Grams, not 58-line constructions.'}

def run():
    st=time.monotonic();main=verify.run()
    primary={(r['rank'],tuple(r['counts']),tuple(r['norms'])) for r in main['binary_classification']['allowed_necessary_patterns']}
    alternative,checks=independent_classes();assert alternative==primary
    paircount=0
    for sign,types in ((1,(0,3,4,7,8)),(-1,(0,1,4,5,8,9))):
        for a,b in product(types,repeat=2):
            got=[]
            for z,signS in product(range(-10,11),(-1,1)):
                if not a or not b:
                    if not z:got.append((z,signS))
                    continue
                residue=(3 if sign==1 else 1) if a%2 and b%2 else 2 if (a+b)%2 else 0
                if z%4!=residue:continue
                if s.Matrix([[a,z],[z,b]]).det()<0:continue
                if s.Matrix([[10-a,2*signS-z],[2*signS-z,10-b]]).det()<0:continue
                got.append((z,signS))
            assert got==main['half_integral_pairs'][str(sign)][f'{a},{b}'];paircount+=1
    m,a,axes,n3,n9=s.symbols('m a axes n3 n9')
    o=32-4*a
    assert s.expand(3*n3+7*(o-n3)+4*a*axes-(224-4*n3+4*a*(axes-7)))==0
    assert s.expand(3*o+96+4*a*axes-(192+4*a*(axes-3)))==0
    assert s.expand(5*(40-n9)+9*n9+8*18-(344+4*n9))==0
    # Rebuild each allowed even core as an adjacency matrix and measure its rank.
    cyclic=[]
    for part in main['all_high_even_multiplicities']['complete_even_cycle_partitions_of_18']:
        A=s.zeros(18);off=0
        for k in part:
            for j in range(k):A[off+j,off+(j+1)%k]=A[off+(j+1)%k,off+j]=1
            off+=k
        assert all(sum(A.row(i))==2 for i in range(18))
        rank=(8*s.eye(18)-4*A).rank()
        assert rank==18-len(part) and rank>=14
        cyclic.append([list(part),rank])
    out={'verified':True,'scope':'Independent finite checks; general geometry remains in proof.md',
         'rank_first_class_cases':checks,'class_table_size':len(alternative),
         'ordered_type_pairs':paircount,'symbolic_identities':3,'actual_cycle_core_ranks':cyclic,
         'actual_matrix_controls':rational_seidel_controls(),'seconds':time.monotonic()-st}
    (HERE/'independent-audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2));return out

if __name__=='__main__':run()
