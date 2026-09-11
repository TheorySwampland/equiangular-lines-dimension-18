"""Finite arithmetic for the m=8, |R(0)|=2 theorem.

No optimizer is used. This is not a replacement for proof.md, ADE
classification, or the cited 1/3-line bound. Fractions are exact.
"""
from fractions import Fraction as F
from itertools import product, combinations
from math import isqrt

TYPES={1:(0,3,4,7,8),-1:(0,1,4,5,8,9)}

def pairs(a,b,sign):
    """All normalized H_ij and original Seidel signs satisfying both Grams."""
    if not a or not b:return [(0,s) for s in (-1,1)]
    residue=(3 if sign==1 else 1) if a%2 and b%2 else (2 if (a+b)%2 else 0)
    lim=isqrt(a*b)
    return [(z,s) for z in range(-lim,lim+1) for s in (-1,1)
            if z%4==residue and z*z<=a*b and (2*s-z)**2<=(10-a)*(10-b)]

def cartan(kind,n):
    C=[[2*int(i==j) for j in range(n)] for i in range(n)]
    if kind=='A':ed=[(i,i+1) for i in range(n-1)]
    elif kind=='D':ed=[(i,i+1) for i in range(n-2)]+[(n-3,n-1)]
    else:ed=[(i,i+1) for i in range(n-2)]+[(2,n-1)]
    for i,j in ed:C[i][j]=C[j][i]=-1
    return C

def rank2(A):
    rows=[sum((int(v)%2)<<j for j,v in enumerate(row)) for row in A];basis={}
    for r in rows:
        while r:
            k=r.bit_length()-1
            if k in basis:r^=basis[k]
            else:basis[k]=r;break
    return len(basis)

def modular_pivot_control():
    checks=0
    for a,b,c,d,e,f in product(range(4),repeat=6):
        if a%2==0:continue
        H=[[a,b,c],[b,d,e],[c,e,f]]
        if any((H[i][k]*H[j][l]-H[i][l]*H[j][k])%4
               for i,j in combinations(range(3),2) for k,l in combinations(range(3),2)):continue
        inv=pow(a,-1,4)
        assert all((H[i][j]-inv*H[i][0]*H[0][j])%4==0 for i in range(3) for j in range(3))
        if d%2==0 and f%2==0:assert e==0
        checks+=1
    assert checks>0
    return checks

def run():
    if not __debug__:raise RuntimeError('Assertions must remain enabled.')
    tables={};npairs=0
    for sign,ts in TYPES.items():
        table={}
        for a,b in product(ts,repeat=2):
            v=pairs(a,b,sign);table[f'{a},{b}']=v;npairs+=len(v)
            if a and b:assert v
        tables[str(sign)]=table
    # Quantized row inequality for every potentially allowed nonzero entry.
    for x in range(-16,17,2):
        for s in (-1,1):assert x*x>=2*s*x
    for g2 in range(1,11):
        g=F(g2,2);assert (16-g)*g-22*g<0
    # Diagonal sets follow exactly from the modulo-four classes.
    assert TYPES[1]==tuple(x for x in range(11) if x%4 in (0,3))
    assert TYPES[-1]==tuple(x for x in range(11) if x%4 in (0,1))
    for sign,ts in TYPES.items():
        # A nonzero even row pairs by 2 mod4 with every odd row.
        for b in ts:
            if b%2:
                assert all(abs(z)==2 for z,s in pairs(4,b,sign))
        for b in ts:
            if b and b%2==0:
                assert all(F(z,2)**2-2*s*F(z,2)==0 for z,s in pairs(8,b,sign))
        for b in ts:
            if b%2 and not (sign==-1 and b==1):
                assert all(z==2*s for z,s in pairs(8,b,sign))
    assert {F(z,2)**2-2*s*F(z,2) for z,s in pairs(8,1,-1)}=={F(-1),F(3)}
    # Positive sign: high residuals form <=4 simplex directions; each group <=8.
    assert {2*s-z for z,s in pairs(7,7,1)}=={-1,3}
    assert all(z<=-1 for z,s in pairs(7,7,1) if 2*s-z==3)
    assert {z for z,s in pairs(3,3,1)}=={-1,3}
    assert {z for z,s in pairs(3,7,1)}=={-1,3}
    assert 4*8==32 and 3*8+7*32==248<256
    assert 2*40-96>-32
    assert 40+8*8>96
    positive_axis=[]
    for a,s in product(range(1,5),range(1,9)):
        n3=-8+a*(s-7);positive_axis.append((a,s,n3));assert n3<0
    # Negative sign, h1 anchor and its orthogonal complement.
    assert {z for z,s in pairs(1,1,-1)}=={1}
    assert {z for z,s in pairs(1,5,-1)}=={1}
    assert {z for z,s in pairs(1,9,-1)}=={-3,1}
    assert {(z-1)//4 for z,s in pairs(5,5,-1)}=={-1,0,1}
    assert {(z-1)//4 for z,s in pairs(5,9,-1)}=={-1,0}
    assert {(z-1)//4 for z,s in pairs(9,9,-1)}=={-1,0}
    unit_solutions=[]
    for bp,bm,d in product(range(3),range(3),range(59)):
        if bp-bm-d==0 and bp+bm+d==8:unit_solutions.append((bp,bm,d))
    assert unit_solutions==[]
    assert 2**2+2==6<8*2
    # Negative sign: common residual for h9 and with h5.
    assert {F(s)-F(z,2) for z,s in pairs(9,9,-1)}=={F(1,2)}
    assert {F(s)-F(z,2) for z,s in pairs(5,9,-1)}=={F(1,2)}
    assert {F(s)-F(z,2) for z,s in pairs(4,9,-1)}=={F(0)}
    n8=F(256-5*40,8);assert n8==7 and n8.denominator==1 and int(n8)%2
    assert (288-216)//4==18 and F(256-5*40-8*18,4)==-22
    assert (288-96)//3==64>58
    assert max(a*(s-3) for a,s in product(range(1,5),range(1,9)))==20<24
    assert max(160+4*a*(s-5) for a,s in product(range(1,5),range(1,6)))==160<256
    assert 256%5!=0
    # The no-odd-diagonal case is separate, not silently discarded.
    norm_counts=[]
    for n4 in range(59):
        n2=64-2*n4;n0=n4-6
        if min(n2,n0)>=0 and 4*n2+16*n4<=192+F(128**2,82):
            norm_counts.append([n0,n2,n4])
    assert norm_counts==[[a-6,64-2*a,a] for a in range(6,17)]
    graphs=[]
    for kind,ns in [('A',range(1,9)),('D',range(4,9)),('E',range(6,9))]:
        for n in ns:graphs.append([kind,n,rank2(cartan(kind,n))])
    assert [(k,n) for k,n,r in graphs if r<=2]==[('A',1),('A',2),('A',3),('D',4)]
    assert 3*4<32 and 6*4<32 and 2*32==16*4
    assert 8*4==32>28 # 28 is the cited theorem, not proved by this script.
    # The two-line lower estimate used in 4.2/4.4, with no numerical roots.
    lower_checks=0
    for o,a in product(range(1,59),range(59)):
        A=F(96-o-4*a,8)
        assert o-8*A-4*a==2*o-96
        lower_checks+=1
    return {'verified':True,'scope':'Finite arithmetic supporting proof.md; standard ADE and N_(1/3)(10)=28 are external theorem dependencies.',
            'uniform_result':{'zero_multiplicity':8,'excluded_nonzero_cofactor_constants':[-2,2]},
            'ordered_type_pair_count':sum(len(t) for t in tables.values()),'allowed_signed_entries':npairs,
            'mixed_mod4_pivot_instances':modular_pivot_control(),'positive_axis_cases':positive_axis,
            'negative_unit_count_solutions':unit_solutions,'no_odd_diagonal_counts':norm_counts,
            'ade_mod2_table':graphs,'two_low_direction_identity_checks':lower_checks,'pair_tables':tables,
            'classical_external_bound':{'angle_cosine':'1/3','dimension':10,'maximum':28,'required_contradictory_size':32}}

if __name__=='__main__':
    import json
    print(json.dumps(run(),indent=2))
