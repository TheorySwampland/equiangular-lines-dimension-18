"""Exact finite and coordinate checks for the complete ID-27 proof.

General spectral projection, frame identities, root decomposition, and ADE
classification arguments are in proof-27.md. This checker does not claim to
formalize those theorems; it verifies all finite tables and arithmetic without
an optimizer and independently of the exploratory residual-basis LP.
"""
from fractions import Fraction as F
from itertools import product, combinations, combinations_with_replacement, permutations
from math import gcd,isqrt
from pathlib import Path
import json,time
import sympy as s
P=Path(__file__).resolve().parent

def check_case_two():
    # Independent cofactor formulas for the 3x3 Gram matrices.
    bases=[];tested=0
    for a,b,c in combinations_with_replacement((2,3),3):
        for d,e,f in product(range(-2,3),repeat=3):
            tested+=1
            det=a*b*c+2*d*e*f-a*f*f-b*e*e-c*d*d
            if a*b<=d*d or det<=0:continue
            adj=[[b*c-f*f,e*f-c*d,d*f-b*e],
                 [e*f-c*d,a*c-e*e,d*e-a*f],
                 [d*f-b*e,d*e-a*f,a*b-d*d]]
            if F(sum(map(sum,adj)),det)!=F(5,2):continue
            G=[[a,d,e],[d,b,f],[e,f,c]];vec=[]
            for z in product(*[range(-isqrt(3*t),isqrt(3*t)+1) for t in (a,b,c)]):
                height=F(sum(adj[i][j]*z[j] for i in range(3) for j in range(3)),det)
                norm=F(sum(z[i]*adj[i][j]*z[j] for i in range(3) for j in range(3)),det)
                if height==1 and norm in (2,3):vec.append(z)
            assert set(vec)=={tuple(G[i][j] for i in range(3)) for j in range(3)}
            sep=next((i,j) for i in range(3) for j in range(i+1,3) if G[i][j]==0 and all(z[i]*z[j]==0 for z in vec))
            assert 18*G[sep[0]][sep[1]]-4==-4
            bases.append({'gram':G,'all_admissible_pairing_columns':[list(z) for z in vec],
                          'separating_entry':list(sep),'actual_frame_entry':0,'required_frame_entry':-4})
    assert tested==500 and len(bases)==4
    return {'checked_coefficient_boxes':tested,'positive_bases_with_height_norm':len(bases),'bases':bases}

def run():
    st=time.monotonic()
    feasible=[]
    for k in range(11):
        for r in range(1,5):
            b1=(18-k)*r-18-3*k;b0=40-4*k-b1
            if min(b0,b1)>=0:feasible.append((r,k,b0,b1))
    assert {(r,k) for r,k,_,_ in feasible}==({(1,0)}|{(2,k) for k in range(4)}|{(3,k) for k in range(7)}|{(4,k) for k in (5,6,7)})
    # The unit-root lemma forces k=6 whenever B1 is nonempty (r>=2).
    leftovers=[t for t in feasible if t[3]==0 or t[1]==6]
    assert leftovers==[(1,0,40,0),(3,6,16,0),(4,6,4,12)]
    # A5*: norms in each coset differ by even integers.
    minima=[F(j*(6-j),6) for j in range(6)]
    assert all((F(5)-v)/2 not in range(10) for v in minima)
    # All integer norm-five vectors in the D5 dual, up to signed permutation.
    ints=[v for v in product(range(-2,3),repeat=5) if sum(a*a for a in v)==5]
    patterns=sorted({tuple(sorted(map(abs,v))) for v in ints})
    assert patterns==[(0,0,0,1,2),(1,1,1,1,1)]
    # Half-integral D5 dual vectors cannot have norm five by residues mod8.
    assert (4*5)%8 != 5%8
    roots5=[]
    for i,j in combinations(range(5),2):
        for a,b in product((-1,1),repeat=2):
            v=[0]*5;v[i]=a;v[j]=b;roots5.append(v)
    lam=[2,1,0,0,0]
    heightone=[v for v in roots5 if sum(a*b for a,b in zip(v,lam))==1]
    assert [v for v in heightone if v[0]]==[[1,-1,0,0,0]]
    assert (18-2*4, -2*2*1)==(10,-4)
    assert all(sum(v) in (-2,0,2) for v in roots5)
    # A3*: the norm-five coset is the middle (half-integral) coset.
    a3=[v for v in product((-3,-1,1,3),repeat=4) if sum(v)==0 and sum(a*a for a in v)==20]
    assert len(a3)==24 and set(a3)==set(permutations((3,1,-1,-3)))
    lam=s.Matrix([s.Rational(v,2) for v in (3,1,-1,-3)])
    T=18*(s.eye(4)-s.ones(4)/4)-2*lam*lam.T
    records=[]
    for i,j in combinations(range(4),2):
        height=lam[i]-lam[j];n=-T[i,j]
        records.append({'pair':[i,j],'height':int(height),'multiplicity':int(n)})
    assert [(v['height'],v['multiplicity']) for v in records]==[(1,6),(2,3),(3,0),(1,4),(2,3),(1,6)]
    assert all(sum(v)!=0 for v in product((-1,1),repeat=3))
    # Independent binary-code check of the six C sign patterns in four axes.
    tested=0;possible=[]
    for subset in combinations(range(16),6):
        tested+=1
        if all((a^b).bit_count() in (2,3) for a,b in combinations(subset,2)):
            possible.append(subset)
    assert tested==8008 and not possible
    # The two possible C6 cycle decompositions give the same contradiction.
    def cycle(n):
        A=s.zeros(n)
        for i in range(n):A[i,(i+1)%n]=A[(i+1)%n,i]=1
        return A
    assert (4*s.eye(6)-2*cycle(6)).rank()==5
    assert (4*s.eye(3)-2*cycle(3))*s.ones(3,1)==s.zeros(3,1)
    # Case II: no residual unit may occur, and only r=3 survives trace counting.
    assert [(r,18*r-38) for r in range(1,6) if 0<=18*r-38<=40]==[(3,16),(4,34)]
    assert 34>20
    out={'verified':True,'scope':'Exact finite tables and coordinate arithmetic for proof-27.md; general ADE classification is an explicit mathematical input',
         'case_one_parameter_domain':[list(v) for v in feasible],
         'case_one_after_unit_lemma':[list(v) for v in leftovers],
         'A5_dual_coset_minima':list(map(str,minima)),
         'D5_dual_integer_norm5_patterns':[list(v) for v in patterns],
         'A3_height_and_frame_counts':records,
         'six_sign_patterns_in_four_axes':{'subsets_tested':tested,'admissible':len(possible)},
         'case_two_basis_classification':check_case_two(),
         'seconds':time.monotonic()-st}
    (P/'geometry-verification.json').write_text(json.dumps(out,indent=2)+'\n')
    return out
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Verification must not be run with -O')
    print(json.dumps(run(),indent=2))
