"""Exact finite checks for the norm-three cofactor / high-multiplicity theorem.

The written proof supplies the universal geometry and ADE classification.
No optimizer, floating roots, old spectral candidate list or network is used.
"""
from fractions import Fraction as F
from itertools import product, combinations
from functools import lru_cache
from math import isqrt
from pathlib import Path
import json, time, hashlib

HERE=Path(__file__).resolve().parent

def inverse(A):
    n=len(A);B=[[F(x) for x in row]+[F(i==j) for j in range(n)] for i,row in enumerate(A)]
    for j in range(n):
        k=next(k for k in range(j,n) if B[k][j]);B[j],B[k]=B[k],B[j]
        q=B[j][j];B[j]=[v/q for v in B[j]]
        for i in range(n):
            if i!=j:
                q=B[i][j];B[i]=[v-q*w for v,w in zip(B[i],B[j])]
    return [r[n:] for r in B]

def dot(a,b):return sum(x*y for x,y in zip(a,b))
def quad(a,B):return dot(a,[dot(r,a) for r in B])

def cartan(kind,n):
    A=[[2*int(i==j) for j in range(n)] for i in range(n)]
    if kind=='A':edges=[(i,i+1) for i in range(n-1)]
    elif kind=='D':edges=[(i,i+1) for i in range(n-3)]+[(n-3,n-2),(n-3,n-1)]
    else:
        assert kind=='E' and n in (6,7,8)
        edges=[(0,2),(1,3),(2,3)]+[(i,i+1) for i in range(3,n-1)]
    for i,j in edges:A[i][j]=A[j][i]=-1
    return A

@lru_cache(None)
def roots(kind,n):
    A=cartan(kind,n);found={tuple(int(i==j) for i in range(n)) for j in range(n)};pending=list(found)
    while pending:
        v=pending.pop()
        for j in range(n):
            w=list(v);w[j]-=dot(A[j],v);w=tuple(w)
            if w not in found:found.add(w);pending.append(w)
    expected=n*(n+1) if kind=='A' else 2*n*(n-1) if kind=='D' else {6:72,7:126,8:240}[n]
    assert len(found)==expected
    assert all(quad(v,A)==2 for v in found)
    return sorted(found)

def signed_pairs(h,k):
    """(H_ij, S_ij) with one globally oriented nonzero F3 square class."""
    if h%3 and k%3 and h%3!=k%3:return []
    residue=h%3 if h%3 and k%3 else 0
    return [(z,s) for z in range(-isqrt(h*k),isqrt(h*k)+1) for s in (-1,1)
       if (z*z-h*k)%4==0 and z%3==residue and (3*s-z)**2<=(15-h)*(15-k)]

def height_table():
    options=[];diagrams=[];weights=[]
    for kind,ns in [('A',range(1,12)),('D',range(4,12)),('E',range(6,9))]:
        for n in ns:
            C=cartan(kind,n);I=inverse(C);rs=roots(kind,n)
            diagrams.append([kind,n,len(rs)])
            assert all(v>=0 for row in I for v in row)
            assert all(I[i][i]+2*I[i][j]+I[j][j]>F(3,2) for i in range(n) for j in range(n))
            for j in range(n):
                if I[j][j]<=F(3,2):
                    assert max(abs(r[j]) for r in rs)==1
                    a=(kind+str(n),n,I[j][j],sum(r[j]==1 for r in rs))
                    options.append(a);weights.append([kind,n,j,str(a[2]),a[3]])
    options=sorted(set(options));all_configs=[];admissible=[]
    def visit(start,left_rank,left_norm,selected):
        if selected:
            all_configs.append(selected)
            r=sum(v[1] for v in selected);q=sum((v[2] for v in selected),F(0))
            # Rank11 in the lift requires z itself to lie in the root span.
            if r<=10 or q==F(3,2):admissible.append(selected)
        for i in range(start,len(options)):
            v=options[i]
            if v[1]<=left_rank and v[2]<=left_norm:visit(i,left_rank-v[1],left_norm-v[2],selected+[v])
    visit(0,11,F(3,2),[])
    large=[c for c in admissible if sum(v[3] for v in c)>=19]
    assert large==[[('A1',1,F(1,2),1),('D10',10,F(1),18)],[('E7',7,F(3,2),27)]]
    I=inverse(cartan('E',7));j=next(j for j in range(7) if I[j][j]==F(3,2))
    parity_checks=0
    for a in product((0,1),repeat=7):
        coords=[dot(row,a) for row in I]
        if coords[j].denominator==1:assert all(q.denominator==1 for q in coords)
        parity_checks+=1
    # A1 root and all eighteen D10 height-one roots, each repeated twice.
    row_energy=2*F(8,3)**2+36*F(4,3)**2
    assert row_energy==F(704,9)>16*F(8,3)
    return {'diagrams':diagrams,'root_count':sum(v[2] for v in diagrams),'weights':weights,
      'all_component_combinations':len(all_configs),'geometrically_admissible_combinations':len(admissible),
      'large_cases':[[[k,n,str(q),c] for k,n,q,c in row] for row in large],
      'E7_dual_parities':parity_checks,'D10_A1_row_energy':str(row_energy),'available_energy':'128/3'}

def positive():
    assert 7*58<48*10
    # A common unit h3 axis leaves a homogeneous rank r=m-1 projection.
    rows=[]
    for a in (0,1):
        n=54;c=(81-n)//3-5*a;s=4+4*a-2*c+(n-1-a-c)
        rows.append([a,c,s,s*s-24*s])
    assert rows==[[0,9,30,180],[1,4,48,1152]]
    assert 6*(12-1)>58
    assert {F(s)-F(z,3) for z,s in signed_pairs(11,11)}=={F(-2,3),F(4,3)}
    assert {F(s)-F(z,3) for z,s in signed_pairs(8,11)}=={F(1,3),F(-5,3)}
    assert all(F(3-6*k,3)!=0 for k in range(4))
    # At most two q11 directions, each supporting <=12 points.
    assert 8*58+3*24<48*12
    # Twelve points with identical q11 would make an 11-dimensional simplex.
    simplex=inverse([[12*int(i==j)-1 for j in range(11)] for i in range(11)])
    assert len(simplex)==11
    counts=[(60-11*b//8,b) for b in (8,16)]
    assert counts==[(49,8),(38,16)]
    assert all(a+b<=58 and 8*a+11*b==480 for a,b in counts)
    # E7 height-one projections leave unit vectors with odd integral pairings.
    rem={F(h+4,3)-2*v for h in (-7,-1,5) for v in range(-2,3) if abs(F(h+4,3)-2*v)<=1}
    assert rem=={F(-1),F(1)}
    return {'unit_axis_rank9_rows':rows,'no_unit_remaining_counts_n8_n11':counts,
      'three_q11_directions_incompatible_with_any_q8':True,'E7_remaining_pairings':list(map(str,sorted(rem))),
      'E7_total_projection_rank_bound':7,'required_projection_rank':10}

def negative_one():
    assert {z for z,s in signed_pairs(1,1)}=={1}
    assert {z for z,s in signed_pairs(1,4)}=={-2}
    assert {z for z,s in signed_pairs(1,13)}=={1}
    # h1: dimension m-1 cannot support 4(m-1) norm4 nonpositive vectors.
    assert all(F(2,3)*4*(m-1)>m-1 for m in range(10,18,2))
    C=[[F(4),F(-2)],[F(-2),F(4)]];I=inverse(C)
    ys9=[y for y in product((0,-6,6),repeat=2) if quad(y,I)<=9]
    ys13=[y for y in product((-2,4),repeat=2) if quad(y,I)<=13]
    assert ys9==[(0,0)] and len(ys13)==3 and all(quad(y,I)==4 for y in ys13)
    # Two independent h4 directions: all remaining nonzero norms are three.
    trace_cases=[]
    for m in range(10,18,2):
        n=F(16*(m-2),3);assert n.denominator!=1 or n>58;trace_cases.append([m,str(n)])
    # If any h9 lies on the single h4 axis all do; the u population vanishes.
    assert all(48+18+13*F(3*(m-1),2)<48*m for m in range(10,18,2))
    # Otherwise cross-frame and axis energy leave only u=4,v=0,n4=8.
    axis=[(n4,u,v) for n4,u,v in product(range(1,13),range(5),range(27)) if 2*u-v==n4 and 4*(n4+u)+v==48]
    assert axis==[(8,4,0)]
    assert 84+9*44==48*10 and 44*2!=16*(10-4)
    # The same identity at arbitrary integral m would give 24m=204.
    assert F(204,24).denominator!=1
    # Four u vectors form a regular tetrahedron, with any h9 projection norm1.
    signs=[s for s in product((-1,1),repeat=4) if sum(s)==0]
    assert len(signs)==6 and all(F(dot(s,s),4)==1 for s in signs)
    assert 12+F(16*(10-1),3)>58
    absent=[]
    for m,n0,n9 in product(range(10,18,2),range(59),range(59)):
        n13=58-n0-n9
        if n13>0 and 9*n9+13*n13==48*m and 4*n9-5*n0==118:absent.append((m,n0,n9,n13))
    assert not absent
    return {'two_h4_projection_count':trace_cases,'single_axis_cross_frame_solutions':axis,
      'last_trace_identity':'24*m=204','tetrahedral_signs':len(signs),'absent_h4_solutions':absent}

def negative_two():
    assert 9*58<48*12
    I=inverse([[F(6*int(i==j)-1) for j in range(3)] for i in range(3)])
    q8=[quad(y,I) for y in product((-4,2),repeat=3)]
    q9=[quad(y,I) for y in product((-3,3),repeat=3)]
    assert min(q8)==4 and min(q9)==5 and quad((-1,-1,-1),I)==1
    assert 58*F(4,3)<16*(10-3)
    # One h5 direction: b=12m-60+5n5+2a >=65.
    assert 120-60+5>58
    # Two h5 directions: a=12m-60+2n5+b/2+2c >=64.
    assert 120-60+4>58
    counts=[]
    for n8,n9 in product(range(59),repeat=2):
        if n8+n9<=58 and 8*n8+9*n9==480 and 28<=n9<=40:counts.append((58-n8-n9,n8,n9))
    assert counts==[(3,15,40),(2,24,32)]
    rows=[]
    for a,b,c in product((0,1),range(59),range(58)):
        if 31+8*a+4*b==39 and 31+2*a+2*b-2*c==33:rows.append((a,b,c))
    assert rows==[(0,2,1),(1,0,0)] and all(a+c==1 for a,b,c in rows)
    assert F(3*40,16).denominator!=1 and 32//2>18-10
    return {'three_h5_projection_minima':[str(min(q8)),str(min(q9))],
      'one_direction_population_lower':65,'two_direction_population_lower':64,
      'no_h5_counts':counts,'norm9_row_patterns':rows,'forced_residual_rank':16,'available_residual_dimension':8}

def run():
    if not __debug__:raise RuntimeError('Do not run with -O')
    start=time.monotonic()
    types=[(0,3,4,7),(0,3,8,11),(0,1,4,9,13),(0,5,8,9)]
    pairs={(h,k):signed_pairs(h,k) for ts in types for h,k in product(ts,repeat=2)}
    # The globally oriented rank-one F3 pairing, mod4 squares, and two Grams.
    assert len(pairs)==58
    result={'verified':True,'scope':'Finite arithmetic for all even m>=10 and |R(0)|=3; universal geometry is in proof.md',
      'ordered_pairs':len(pairs),'allowed_signed_pairs':sum(map(len,pairs.values())),
      'positive':positive(),'negative_square_class_one':negative_one(),'negative_square_class_two':negative_two(),
      'height_table':height_table(),'new_rule':'positive even m>=10 excludes |R(0)|=3',
      'inherited_rules_not_reproved_here':['odd m>=3 and norm3','m8 and norm3'],
      'external_dependency':'finite simply-laced root-system ADE classification',
      'not_a_58_line_construction':True,'not_Lean_formalized':True,'seconds':time.monotonic()-start}
    (HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('verified','ordered_pairs','allowed_signed_pairs','seconds')},indent=2))
    return result
if __name__=='__main__':run()
