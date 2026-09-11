"""Frozen finite core checks from the prior binary-residual artifact.

Used only for the m=3 merge. The general argument is proof.md section 7.
The complete old binary verifier was also rerun separately this session.
"""
from fractions import Fraction as F
from itertools import product, combinations
from pathlib import Path
import json


def rank(A):
    B=[list(map(F,row)) for row in A]
    if not B:return 0
    n=len(B);m=len(B[0]);r=0
    for j in range(m):
        i=next((i for i in range(r,n) if B[i][j]),None)
        if i is None:continue
        B[r],B[i]=B[i],B[r];q=B[r][j]
        B[r]=[x/q for x in B[r]]
        for i in range(r+1,n):
            q=B[i][j]
            if q:B[i]=[a-q*b for a,b in zip(B[i],B[r])]
        r+=1
        if r==n:break
    return r


def binary_rank(A):
    rows=[sum((int(x)&1)<<j for j,x in enumerate(row)) for row in A]
    basis={}
    for v in rows:
        while v:
            j=v.bit_length()-1
            if j in basis:v^=basis[j]
            else:basis[j]=v;break
    return len(basis)


def dot(a,b):return sum(x*y for x,y in zip(a,b))


def matmul(A,B):return [[dot(a,b) for b in zip(*B)] for a in A]


def psd(A):
    B=[list(map(F,row)) for row in A];n=len(B)
    for k in range(n):
        q=B[k][k]
        if q<0:return False
        if q==0:
            if any(B[k][j] for j in range(k+1,n)):return False
        else:
            for i in range(k+1,n):
                for j in range(i,n):
                    B[j][i]=B[i][j]=B[i][j]-B[k][i]*B[k][j]/q
    return True


def tetrahedra():
    rows=[r for r in product((-1,1),repeat=4) if sum(r)==0]
    results={5:0,6:0};total=0
    D=[[4*int(i==j)-1 for j in range(4)] for i in range(4)]
    for X in product(rows,repeat=4):
        if any(sum(row[j] for row in X) for j in range(4)):continue
        total+=1;XT=list(zip(*X));B=[D[i]+list(X[i]) for i in range(4)]+[list(XT[i])+D[i] for i in range(4)]
        assert psd(B)
        r=rank(B);assert r in results;results[r]+=1
        assert (r==5)==(rank(X)==1)
        assert sum(v*v for row in X for v in row)==16
    assert total==90 and results=={5:18,6:72}
    return {'balanced_cross_grams':total,'combined_ranks':results,'three_blocks_minimum_dimension':15}


def core_control():
    """A genuine 24-line Gram and all allowed zero-root-projection labels."""
    roots=[(1,1,0),(1,-1,0),(1,0,1),(1,0,-1),(0,1,1),(0,1,-1)]
    tetra=((1,1,1),(1,-1,-1),(-1,1,-1),(-1,-1,1))
    vs=[];pvec=[]
    for idx,r in enumerate(roots):
        pair=idx//2;side=idx%2;base=3+5*pair
        for t in tetra:
            v=list(r)+[0]*15
            v[base]=t[0];v[base+1+2*side]=t[1];v[base+2+2*side]=t[2]
            vs.append(v);pvec.append(r)
    G=[[dot(u,v) for v in vs] for u in vs];K=[[dot(u,v) for v in pvec] for u in pvec]
    assert all(G[i][i]==5 for i in range(24))
    assert all(abs(G[i][j])==1 for i in range(24) for j in range(i))
    assert rank(G)==18 and rank(K)==3 and binary_rank(K)==2
    assert matmul(K,K)==[[16*x for x in row] for row in K]
    assert matmul(G,K)==[[16*x for x in row] for row in K]
    labels=[]
    for active,sgn in product(range(3),(-1,1)):
        others=[j for j in range(3) if j!=active]
        for options in product(range(4),repeat=4):
            v=[0]*18;v[3+5*active]=sgn
            for block,j in enumerate(others):
                for side in (0,1):
                    o=options[2*block+side];v[3+5*j+1+2*side+o//2]=(-1,1)[o%2]
            assert dot(v,v)==5 and all(abs(dot(v,u))==1 for u in vs)
            labels.append(v)
    assert len(labels)==len({tuple(v) for v in labels})==1536
    # Exhaustively recover balanced sign patterns on a tetrahedron.
    columns=list(zip(*tetra));balanced=[v for v in product((-1,1),repeat=4) if sum(v)==0]
    assert set(balanced)=={tuple(s*x for x in col) for col in columns for s in (-1,1)}
    plane=((1,0),(-1,0),(0,1),(0,-1));triples=0
    for a,b,c in product(plane,repeat=3):
        triples+=1;assert tuple(a[j]+b[j]+c[j] for j in range(2))!=(0,0)
    assert (4*8)//3==10 and 3*10==30<34
    return {'actual_core_lines':24,'core_rank':18,'projection_rank':3,'binary_projection_rank':2,
            'directed_zero_projection_labels':len(labels),'per_plane_triples':triples,
            'conditional_external_bound':30,'required_external_points':34,
            'not_a_58_line_construction':True,'requires_all_external_root_projections_zero':True}


def run():
    out={'verified':True,'scope':'Finite m3 core checks, not new theorem discovery',
         'tetrahedra':tetrahedra(),'core':core_control()}
    Path(__file__).with_name('m3-verification.json').write_text(json.dumps(out,indent=2)+'\n')
    return out
if __name__=='__main__':print(json.dumps(run(),indent=2))
