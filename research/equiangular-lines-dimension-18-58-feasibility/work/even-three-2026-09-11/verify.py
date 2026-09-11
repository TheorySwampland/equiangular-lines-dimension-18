"""Exact finite tables for the uniform m=8, |R(0)|=3 exclusion.

The infinite geometric arguments are in proof.md, not inferred from tests.
No optimizer, numerical roots, old deletion list, or 58-line construction.
"""
from fractions import Fraction as F
from itertools import product,combinations
from math import isqrt
from pathlib import Path
import sys,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'prime-cofactor-2026-09-11'))
from rational import inverse,det,rank,rank_mod,mm,transpose
from root_height import cartan,roots,ambient_E7_control


def dot(a,b):return sum(x*y for x,y in zip(a,b))
def quad(v,M):return dot(v,[dot(r,v) for r in M])

def oriented(h,k):
    return [x for x in range(-isqrt(h*k),isqrt(h*k)+1)
        if (x*x-h*k)%12==0 and (3-x)**2<=(15-h)*(15-k)]

def signed(h,k):
    # Both nonzero residue classes have been globally switched to labels +1.
    return sorted({s*x for x in oriented(h,k) for s in (-1,1)
                   if (s*x-h%3)%3==0})

def height_table_rank9():
    rows=[];diagrams=[]
    for kind,ns in [('A',range(1,10)),('D',range(4,10)),('E',range(6,9))]:
        for n in ns:
            C=cartan(kind,n);I=inverse(C);rs=roots(kind,n)
            diagrams.append((kind,n,len(rs)))
            # No dominant weight with >=2 fundamental summands fits the budget.
            assert all(I[i][i]+2*I[i][j]+I[j][j]>F(3,2)
                       for i in range(n) for j in range(n))
            for i in range(n):
                if I[i][i]<=F(3,2):
                    assert max(abs(r[i]) for r in rs)==1
                    rows.append((kind+str(n),n,I[i][i],sum(r[i]==1 for r in rs)))
    choices=sorted(set(rows));configs=[]
    def visit(start,r,e,chosen):
        if chosen:configs.append(chosen)
        for i in range(start,len(choices)):
            q=choices[i]
            if q[1]<=r and q[2]<=e:visit(i,r-q[1],e-q[2],chosen+[q])
    visit(0,9,F(3,2),[])
    large=[c for c in configs if sum(v[3] for v in c)>16]
    assert large==[[('E7',7,F(3,2),27)]]
    C=cartan('E',7);I=inverse(C)
    j=next(j for j in range(7) if I[j][j]==F(3,2))
    assert det(C)==2
    # If z.u is integral, every coordinate of u in the root basis is integral.
    coeff=[]
    for row in I:
        options=[a for a in (0,1) if all((v-a*z).denominator==1 for v,z in zip(row,I[j]))]
        assert options;coeff.append(options[0])
    return {'diagrams':len(diagrams),'roots':sum(q[2] for q in diagrams),
        'active_component_multisets':len(configs),'max_height_count_outside_E7':16,
        'E7_height_count':27,'E7_determinant':2,'dual_pairing_row':list(map(str,I[j])),
        'dual_row_reductions':coeff,'ambient_control':ambient_E7_control()}


def homogeneous_42():
    # M diag4, off -2,1,4; every direction repeated <=2.
    n=42;rows=[]
    for repeated in (0,1):
        negative=(81-n)//3-5*repeated
        row_sum=4+4*repeated-2*negative+(n-1-repeated-negative)
        rows.append((repeated,negative,row_sum,row_sum**2-24*row_sum))
    assert rows==[(0,13,6,-108),(1,8,24,0)]
    # Consequently every point is doubled. W=3I+J-3A, W^2=12W,
    # W1=12 and order21 imply A1=4 and A²=3I-2A+J.
    # Polynomial coefficients after A1=4: W²-12W=9(A²+2A-3I-J).
    assert [9,18,-27,-9]==[9*x for x in [1,2,-3,-1]]
    assert -2+1==-1 # an edge would have -1 common neighbours
    return {'row_cases':rows,'forced_duplicate_classes':21,'impossible_edge_common_neighbors':-1}


def positive():
    assert oriented(3,3)==[-3,3] and oriented(3,8)==[0] and oriented(3,11)==[-3,3]
    assert signed(4,4)==[-2,4] and signed(4,7)==[-2,4]
    # h4 present: >=1 per row for each h4/h7 neighbour after scaling by four.
    assert (48*4-4**2)//4+1==45 and 7*45<384
    assert 384%7!=0
    energy=9*(24*8+F(128**2,82))
    counts=[]
    for a,b in product(range(59),repeat=2):
        if a+b<=58 and 8*a+11*b==384 and 64*a+121*b<=energy:
            counts.append((58-a-b,a,b))
    assert counts==[(13,37,8),(10,48,0)]
    assert min(a for _,a,_ in counts)>=37 and (37+1)//2>16
    assert signed(8,8)==[-4,2,8] and signed(8,11)==[-4,2,8]
    assert signed(11,11)==[-7,-1,5]
    # Positive h11 lift has norm5/2. Its E7 projection must be a height-one root.
    assert F(11,6)+F(2,3)==F(5,2)
    remainder=set()
    for h in signed(11,11):
        for root_inner in range(-2,3):
            x=F(h,3)-(2*root_inner-F(4,3))
            if abs(x)<=1:remainder.add(x)
    assert remainder=={F(-1),F(1)}
    # A unit h3 axis leaves a 42-point homogeneous rank7 frame.
    assert 16*7/F(8,3)==42
    return {'positive_no_unit_counts':counts,'energy_upper':str(energy),
        'E7_remainder_pairings':list(map(str,sorted(remainder))),
        'unit_axis_homogeneous':homogeneous_42()}


def negative_class_one():
    assert signed(1,1)==[1] and signed(1,4)==[-2] and signed(1,13)==[1]
    assert signed(13,13)==[-5,1] and signed(4,13)==[-2,4]
    # Presence of h1 leaves only h13 vectors, all norm4, in seven dimensions.
    assert 16*7//4==28 and 28>3*7//2
    G=[[F(4),F(-2)],[F(-2),F(4)]];I=inverse(G)
    ys9=[y for y in product((0,-6,6),repeat=2) if quad(y,I)<=9]
    ys13=[y for y in product((-2,4),repeat=2) if quad(y,I)<=13]
    assert ys9==[(0,0)] and len(ys13)==3
    assert {quad(y,I) for y in ys13}=={F(4)}
    assert 16*6/3==32 and F(8*6,9-6)==16
    assert (32-2*3)//2==13 and 13>10
    # Single h4 direction. Split h13 into projection coefficient +1 / -1/2.
    tuples=[]
    for n4,u,v,n9 in product(range(13),range(5),range(11),range(59)):
        if n4>0 and n4+u+v+n9<=58 and 4*(n4+u)+v==48 and 4*n4+13*(u+v)+9*n9==384:
            tuples.append((n4,u,v,n9))
    assert tuples==[(7,4,4,28),(8,3,4,29),(9,2,4,30),(10,1,4,31),(11,0,4,32)]
    assert all(2*u-v!=n4 for n4,u,v,n9 in tuples)
    # If a h9 vector is parallel to the h4 axis, all h9 are parallel and u=0.
    assert 4*12+9*2+13*10<384
    # With h4 absent, the h13 row requires 4n9-5n0=118.
    absent=[]
    for n0,n9 in product(range(59),repeat=2):
        n13=58-n0-n9
        if n13>=0 and 9*n9+13*n13==384 and 4*n9-5*n0==118:absent.append((n0,n9,n13))
    assert not absent and 384%9!=0
    return {'two_simplex_root_projection_norms':list(map(str,[quad(y,I) for y in ys13])),
        'single_axis_integer_tuples':tuples,'all_fail_cross_frame_identity':True,
        'orthogonal_complement_required_dimension':13,'available_dimension':10}


def negative_class_two():
    assert signed(5,5)==[-1,5] and signed(5,8)==[-4,2]
    G=[[F(6*int(i==j)-1) for j in range(3)] for i in range(3)];I=inverse(G)
    qa=[quad(y,I) for y in product((-4,2),repeat=3)]
    qb=[quad(y,I) for y in product((-3,3),repeat=3)]
    assert min(qa)==4 and min(qb)==5
    assert quad((-1,-1,-1),I)==1
    assert 58*F(4,3)<16*5
    # One h5 direction: finite equations for the +/- inner-product populations.
    one=[]
    for n5,a,b,n9 in product(range(1,7),range(59),range(59),range(59)):
        if n5+a+b+n9>58:continue
        if 5*n5+8*(a+b)+9*n9==384 and 25*n5+16*a+4*b+9*n9==240:
            one.append((n5,a,b,n9))
    assert one==[(1,1,43,3)]
    # Two directions: eliminate e from the three exact frame equations.
    # n5+b+e=16 and 4n5+4a+b+16c+9d=96 yield 2a-b-4c-4n5=72.
    assert 36+2*2==40 and 40//2>16
    assert F(5,6)+F(2,3)==F(3,2)<2
    # Without h5: h9 row implies n9>=28. Trace forces n9 multiple8.
    no5=[]
    energy=9*(192+F(128**2,82))
    for a,b in product(range(59),repeat=2):
        if a+b<=58 and b>=28 and 8*a+9*b==384 and 64*a+81*b<=energy:no5.append((58-a-b,a,b))
    assert no5==[(15,3,40),(14,12,32)]
    assert F(3*40,16).denominator!=1
    # n9=32: each row has one partner with residual inner product +/-2.
    rows=[]
    for dup,badA,negative in product((0,1),range(13),range(32)):
        if 8*dup+4*badA==8 and 31+2*dup+2*badA-2*negative==33:
            rows.append((dup,badA,negative))
    assert rows==[(0,2,1),(1,0,0)]
    assert all(a+c==1 for a,b,c in rows) and 32//2>10
    return {'three_anchor_projection_minima':[str(min(qa)),str(min(qb))],
        'one_direction_population':one,'two_direction_norm8_population_lower':40,
        'no_norm5_populations':no5,'norm9_row_patterns':rows,
        'forced_orthogonal_residual_pairs':16,'available_dimension':10}


def E7_weak_model_audit():
    rs=[]
    for i,j in combinations(range(8),2):
        for a,b in product((-2,2),repeat=2):
            v=[0]*8;v[i]=a;v[j]=b
            if v[6]+v[7]==0 and next(x for x in v if x)>0:rs.append(tuple(v))
    rs += [v for v in product((-1,1),repeat=8) if sum(x<0 for x in v)%2==0
           and v[6]+v[7]==0 and v[0]>0]
    rs=sorted(set(rs));assert len(rs)==63
    def choose(available,selected):
        if len(selected)==7:return selected
        for ix,i in enumerate(available):
            ans=choose([j for j in available[ix+1:] if dot(rs[i],rs[j])==0],selected+[i])
            if ans:return ans
        return None
    removed=choose(list(range(63)),[]);assert removed is not None
    vs=[v for i,v in enumerate(rs) if i not in removed]+[(0,)*8]*2
    K=[[F(dot(u,v),4) for v in vs] for u in vs]
    assert all(x.denominator==1 for row in K for x in row)
    assert rank(K)==7 and mm(K,K)==[[16*x for x in row] for row in K]
    rr=rank_mod(K,2);assert rr==6
    # Find a concrete odd mixed third minor, rather than merely reporting rank.
    # Independent binary elimination selects invertible pivot row/column sets.
    A=[[int(x)%2 for x in row] for row in K];row_ids=list(range(58));cols=[];pivot=0
    for j in range(58):
        i=next((i for i in range(pivot,58) if A[i][j]),None)
        if i is None:continue
        A[i],A[pivot]=A[pivot],A[i];row_ids[i],row_ids[pivot]=row_ids[pivot],row_ids[i]
        for k in range(pivot+1,58):
            if A[k][j]:A[k]=[a^b for a,b in zip(A[k],A[pivot])]
        cols.append(j);pivot+=1
        if pivot==3:break
    I0=row_ids[:3];J0=cols;minor=[[K[i][j] for j in J0] for i in I0];d=det(minor)
    assert d.denominator==1 and int(d)%2
    return {'rank':7,'frame_constant':16,'norm2_points':56,'zero_points':2,
        'rank_mod2':rr,'mixed_third_minor_rows':I0,'mixed_third_minor_columns':J0,
        'mixed_third_minor':[[int(x) for x in r] for r in minor],'determinant':str(d),
        'violates_prime_cofactor_necessary_rank2':True,
        'meaning':'The E7 projection-only model does not satisfy the mixed-minor condition; not a line construction.'}


def run():
    if not __debug__:raise RuntimeError('Do not use -O')
    hpos=[0,3,4,7,8,11,12];hneg=[0,1,4,5,8,9,12,13]
    covers={}
    for sign,hs in [(1,hpos),( -1,hneg)]:
        hs=[h for h in hs if h not in (0,12)]
        cliques=[]
        for r in range(1,len(hs)+1):
            for sub in combinations(hs,r):
                if all(oriented(a,b) for a,b in combinations(sub,2)):
                    cliques.append(sub)
        covers[str(sign)]=[list(c) for c in cliques if not any(set(c)<set(d) for d in cliques)]
    assert covers=={'1':[[3,4,7],[3,8,11]],'-1':[[5,8,9],[1,4,9,13]]}
    tables={str(sign):{f'{h},{k}':oriented(h,k) for h in hs for k in hs}
        for sign,hs in [(1,hpos),(-1,hneg)]}
    assert oriented(12,12)==[0,6]
    assert 48*12-12**2!=6*11*12
    return {'verified':True,'scope':'Finite arithmetic for the uniform m=8, |R(0)|=3 theorem; geometric proof is essential.',
       'new_uniform_exclusion':{'zero_multiplicity':8,'cofactor_constants':[-3,3]},
       'pair_tables':tables,'maximal_type_supports':covers,'rank9_height_table':height_table_rank9(),
       'positive_cofactor':positive(),'negative_class_one':negative_class_one(),
       'negative_class_two':negative_class_two(),'E7_projector_audit':E7_weak_model_audit()}

if __name__=='__main__':
    result=run();(HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='pair_tables'},ensure_ascii=False,indent=2))
