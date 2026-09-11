"""Standard-library verification of two complete parent exclusions and a face.

The finite deletion domains are independently regenerated from nonnegative
spectral measures and the correct 57-order determinant congruence. The
geometric inequalities and completeness arguments are proved in proof.md.
"""
from fractions import Fraction as F
from itertools import product
from math import prod

SPECS={3:([-8,-1,0,1,2],[40,7,6,2,3]),4:([-8,-1,0,1,2],[40,8,3,5,2]),18:([-8,-2,-1,0,1],[40,2,4,3,9])}
EXPECTED={3:[[-1,9],[0,4],[0,8],[3,1],[3,5],[4,0],[4,4],[7,1],[8,0]],4:[[-2,8],[2,0],[2,4],[6,0]],18:[[-6,-8],[-2,-4],[-2,0],[2,0]]}

def mul(a,b):
    c=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):c[i+j]+=x*y
    return c

def poly(roots):
    a=[1]
    for r in roots:a=mul(a,[1,-r])
    return a

def evaluate(a,t):
    v=0
    for x in a:v=v*t+x
    return v

def congruence57(coeff):
    a=coeff[::-1]
    if any(a[j]%2 for j in range(1,len(a),2)):return False
    h=[a[j]%2 for j in range(0,len(a),2)];sq=mul(h,h)
    return all((v+(sq[i] if i<len(sq) else 0)-2*(sq[i-1] if 0<=i-1<len(sq) else 0))%4==0 for i,v in enumerate(a))

def domain(ident):
    roots,ms=SPECS[ident];m=poly(roots)
    prefix=[2,2*(m[1]+F(-11,2)),2*(m[2]+m[1]*F(-11,2)+F(89,2))]
    assert all(F(z).denominator==1 for z in prefix);prefix=list(map(int,prefix))
    forced=poly([r for r,k in zip(roots,ms) for _ in range(k-1)])
    bounds=((-6,2),(-8,0)) if ident==18 else ((-2,8),(0,9))
    den=[2*prod(t-u for u in roots if t!=u) for t in roots]
    rows=[];box=0;residues=[]
    for a,b in product(range(4),repeat=2):
        if congruence57(mul(forced,prefix+[a,b])):residues.append([a,b])
    for a in range(bounds[0][0],bounds[0][1]+1):
        for b in range(bounds[1][0],bounds[1][1]+1):
            box+=1;h=prefix+[a,b];w=[F(evaluate(h,t),d) for t,d in zip(roots,den)]
            if min(w)<0 or not w[0] or not congruence57(mul(forced,h)):continue
            assert sum(w)==1 and sum(t*v for t,v in zip(roots,w))==F(-11,2)
            assert sum(t*t*v for t,v in zip(roots,w))==F(89,2)
            rows.append({'tail':[a,b],'weights':w,'physical':[(t*2+16)*v for t,v in zip(roots[1:],w[1:])]})
    assert [r['tail'] for r in rows]==EXPECTED[ident]
    return {'prefix':prefix,'box_count':box,'residues':residues,'rows':rows}

def ldl(A):
    B=[list(map(F,r)) for r in A];rank=0
    for k in range(len(B)):
        pivot=B[k][k]
        if pivot<0:return False,rank
        if not pivot:
            if any(B[k][j] for j in range(k+1,len(B))):return False,rank
        else:
            rank+=1
            for i in range(k+1,len(B)):
                for j in range(i,len(B)):B[j][i]=B[i][j]=B[i][j]-B[k][i]*B[k][j]/pivot
    return True,rank

def run():
    dom={i:domain(i) for i in SPECS}
    w3=[r['weights'][3] for r in dom[3]['rows']]
    assert set(w3)=={F(0),F(1,9)}
    support=F(2)/F(1,9);Q=4*support;bound=24*2+F(36**2,82)
    assert support==18 and Q-bound==F(336,41)>0
    # Independent compression proof gives at most fifteen supported vectors.
    cap=24//(F(2**2,2)+F(3**2,16)-1)
    assert cap==15
    w18=[r['weights'][2] for r in dom[18]['rows']]
    assert w18==[0,0,F(1,7),0]
    s18=F(4)/F(1,7);p=dom[18]['rows'][2]['physical']
    assert p==[0,2,0,3] and s18==28
    assert 24*13//(25-13)==26
    assert (5*s18)**2-13*s18*(s18+24)==672
    assert 24//(F(2**2,4)+F(3**2,9)-1)==24
    g=[r['physical'] for r in dom[4]['rows']];mm=SPECS[4][1][1:]
    assert g==[[0,4,1,0],[2,0,3,0],[F(4,3),2,1,F(2,3)],[F(8,3),0,1,F(4,3)]]
    permitted=[]
    for k in range(13):
        n=[k,16,24-2*k,18+k]
        assert sum(n)==58
        tau=[sum(a*row[j] for a,row in zip(n,g)) for j in range(4)]
        assert tau==[112,48,90,40]
        slack=24*3+F(48**2,82)-sum(a*row[1]**2 for a,row in zip(n,g))
        assert slack==F(168,41)-8*k
        if slack>=0:permitted.append(k)
    assert permitted==[0]
    n=[0,16,24,18];tau=[112,48,90,40]
    L=[[24*int(i==j)*mm[i]+F(tau[i]*tau[j],82)-sum(a*row[i]*row[j] for a,row in zip(n,g)) for j in range(4)] for i in range(4)]
    ok,rank=ldl(L);assert ok and rank==2
    a=[F(1,4),F(2),F(0),F(1)]
    assert all(sum(row[j]*a[j] for j in range(4))==0 for row in L)
    shift=sum(x*y for x,y in zip(tau,a))/82
    coef=[(sum(x*y for x,y in zip(row,a))-shift)/24 for row in g]
    assert coef[1:]==[F(-1,16),F(1,8),0]
    return {'verified':True,'domain_box_count':sum(d['box_count'] for d in dom.values()),'deletion_type_counts':{str(i):len(d['rows']) for i,d in dom.items()},'residue_classes':{str(i):d['residues'] for i,d in dom.items()},'ID3':{'support_size':18,'required_diagonal_square_sum':72,'upper_bound':str(bound),'contradiction_gap':str(Q-bound),'alternative_supported_count_upper_bound':15},'ID18':{'forced_count':28,'ambient_support_dimension':13,'relative_count_upper_bound':26,'integer_trace_gap':672,'stronger_block_count_upper_bound':24},'ID4':{'remaining_parameter':[0],'type_counts':[0,16,24,18],'inequality':'168/41-8*k >=0','bessel_rank':rank,'exact_null_vector':list(map(str,a)),'equality':'2 F_C-F_B=4 E9+32 E11+16 E15','whole_parent_excluded':False}}

if __name__=='__main__':
    import json
    if not __debug__:raise RuntimeError('Verification requires assertions enabled')
    print(json.dumps(run(),indent=2))
