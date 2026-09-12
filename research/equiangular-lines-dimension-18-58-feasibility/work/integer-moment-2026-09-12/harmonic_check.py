"""Exact small-block verification using the Klein four anchor symmetries.

The involutions (01) and (23) commute. Their +/- character spaces give an
integer orthogonal basis. No floating eigenspaces, tolerance, or numerical
PSD test is used here. The full matrices are checked to commute first.
"""
from math import gcd,lcm
from fractions import Fraction as F
from exact_model import geometry,positive_definite,moments


def character_bases():
    B,types,V,A,U,_=geometry();active=[i for i,u in enumerate(U) if u];ids={a:i for i,a in enumerate(active)};lookup={t:i for i,t in enumerate(types)}
    def permutation(p):
        out=[]
        for a in active:
            T,s=types[a];t=tuple(sorted(p[i] for i in T));ss=[0]*4
            for i in range(4):ss[p[i]]=s[i]
            out.append(ids[lookup[t,tuple(ss)]])
        return out
    g=permutation([1,0,2,3,4]);h=permutation([0,1,3,2,4]);n=len(active)
    assert all(g[g[i]]==h[h[i]]==i and g[h[i]]==h[g[i]] for i in range(n))
    basis=[[] for _ in range(4)];done=set()
    for i in range(n):
        if i in done:continue
        orbit={i,g[i],h[i],g[h[i]]};done|=orbit
        for a in range(2):
            for b in range(2):
                v={}
                for x,y,j in [(0,0,i),(1,0,g[i]),(0,1,h[i]),(1,1,g[h[i]])]:v[j]=v.get(j,0)+(-1)**(a*x+b*y)
                v={j:x for j,x in v.items() if x}
                if v:
                    d=gcd(*v.values());basis[2*a+b].append({j:x//d for j,x in v.items()})
    allv=sum(basis,[]);assert len(allv)==n
    assert all(sum(a.get(j,0)*x for j,x in b.items())==0 for i,a in enumerate(allv) for b in allv[:i])
    for a in allv:assert sum(x*x for x in a.values())>0
    return active,(g,h),basis


def blocks(M,permutations,basis):
    n=len(M);assert all(M[i][j]==M[j][i] for i in range(n) for j in range(i))
    for p in permutations:assert all(M[p[i]][p[j]]==M[i][j] for i in range(n) for j in range(n))
    for group in basis:
        yield [[sum(x*y*M[i][j] for i,x in a.items() for j,y in b.items()) for b in group] for a in group]


def all_finite(p,q,last=39):
    active,perms,basis=character_bases();D=lcm(*(x.denominator for x in p),*(x.denominator for x in q.values()));pi=[int(x*D) for x in p];idx={i:k for k,i in enumerate(active)};n=len(active)
    assert all(not p[i] for i,u in enumerate(geometry()[4]) if not u)
    M0=[[0]*n for _ in range(n)]
    for i in active:M0[idx[i]][idx[i]]=pi[i]
    for (i,j,s),v in q.items():
        if i in idx and j in idx:
            a,b=idx[i],idx[j];M0[a][b]+=48*int(v*D)
            if a!=b:M0[b][a]+=48*int(v*D)
    # The omitted augmented constant is the sum of all type coordinates.
    assert all(sum(M0[idx[i]])==49*pi[i] for i in active)
    results=[]
    for k,M in [(0,M0)]:
        checks=[positive_definite(B) for B in blocks(M,perms,basis)];results.append({'degree':k,'blocks':checks})
    for k,M in moments(p,q,last):
        if k==0:continue
        checks=[positive_definite(B) for B in blocks(M,perms,basis)];results.append({'degree':k,'blocks':checks})
    assert [r['degree'] for r in results]==list(range(last+1))
    return {'degrees':results,'character_block_dimensions':list(map(len,basis)),'full_matrix_dimension':n,'all_commutation_relations_checked':True,
            'congruence':'Integer orthogonal character bases of the two commuting anchor transpositions; rank is checked by orthogonality.'}
