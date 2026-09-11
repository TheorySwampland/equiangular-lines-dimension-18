"""Complete modular covers for the two difficult ternary lattices.

Every symmetry is checked on its exact Gram before it may identify cases.
No claim is made that the supplied symmetries are the full automorphism group.
"""
from itertools import combinations,permutations,product
from pathlib import Path
import json
from catalogue import bil,lattice_automorphisms
from graph import product_graph,induced,ordered,bits

HERE=Path(__file__).resolve().parent


def inner_matrix(S,G):
    return [[bil(u,v,G)for v in S]for u in S]


def projective_rows(H,p):
    groups={}
    for i,row in enumerate(H):
        v=tuple(x%p for x in row)
        first=next((x for x in v if x),None)
        key=tuple(x*pow(first,-1,p)%p for x in v)if first else v
        groups.setdefault(key,[]).append(i)
    zero=groups.pop((0,)*len(H),[])
    return zero,list(groups.values())


def projection_classes(H):
    zero,classes=projective_rows(H,3)
    assert len(zero)==12 and sorted(map(len,classes))==[18]*4
    for a,ca in enumerate(classes):
        assert all(H[i][j]%3==0 for i in ca for j in ca)
        for cb in classes[a+1:]:
            assert all(H[i][j]%3!=0 for i in ca for j in cb)
    return zero,classes


def d3_cover(H,lattice,solve):
    zero,classes=projection_classes(H)
    Q=inner_matrix(lattice['shells'][6],lattice['gram'])
    assert all(x%3==0 for row in Q for x in row)
    result=[]
    for cl in classes:
        ps=zero+cl
        left=set(ps);blocks=[]
        while left:
            component={min(left)};todo=list(component)
            while todo:
                i=todo.pop()
                for j in ps:
                    if H[i][j] and j not in component:
                        component.add(j);todo.append(j)
            blocks.append(sorted(component));left-=component
        assert sorted(map(len,blocks))==[10,10,10]
        for block in blocks:
            assert all(abs(H[i][j])==3 for i,j in combinations(block,2))
            HH=[[H[i][j]for j in block]for i in block]
            A=product_graph(HH,Q)
            result.append({'types':block,**solve(A,8,'scaled_D3_block')})
    assert all(x['excluded']for x in result)
    return {'mod3_nonzero_classes':4,'blocks_per_class':3,
            'block_size':10,'block_extension_bound':7,'total_extension_bound':21,
            'decisions':result}


def transformed(v,U):
    return tuple(sum(v[i]*U[i][j]for i in range(3))for j in range(3))


def a2_cover(H,VP,lattice,d3,solve):
    G=lattice['gram'];S=lattice['shells'][6];Q=inner_matrix(S,G)
    zero,classes=projection_classes(H)
    qzero,qclasses=projective_rows(Q,3)
    assert len(qzero)==6 and sorted(map(len,qclasses))==[6,6]
    assert qzero==[i for i,r in enumerate(S)if r[2]==0]
    assert all(bil(r,r,G)==6 for r in S)
    # A single nonzero modular class plus the radical is exactly a 3 D3 shell.
    sublattices=[]
    target=d3['gram'];target_shell=d3['shells'][6]
    for cl in qclasses:
        available={S[i]for i in qzero+cl}
        basis=None
        for u,v,w in permutations(sorted(available),3):
            U=(u,v,w)
            if all(bil(U[i],U[j],G)==target[i][j]for i in range(3)for j in range(3)):
                image={transformed(r,U)for r in target_shell}
                if image==available:
                    basis=U;break
        assert basis is not None
        sublattices.append(basis)
    # Otherwise both classes occur. Plane positions are exactly zero P classes.
    nz=[i for i in range(len(H))if i not in zero]
    V=[(p,q)for p in zero for q in qzero]
    V += [(p,q)for p in nz for q in range(len(S))if q not in qzero]
    assert len(V)==936
    A=product_graph(H,Q,V)
    pv=V[:72];pindex={v:i for i,v in enumerate(pv)}
    full_index={v:i for i,v in enumerate(V)}
    blocks=[[i for i in zero if any(VP[i][6*b:6*b+6])]for b in range(3)]
    assert [len(b)for b in blocks]==[4]*3
    assert all(H[i][j]==0 for a,b in combinations(blocks,2)for i in a for j in b)
    directions=[i for i in qzero if next(x for x in S[i]if x)>0]
    assert len(directions)==3
    # Normal axis contribution is 4/3 for every mixed residual; hence <=12.
    assert G[2][2]==4 and G[0][2]==G[1][2]==0
    assert all(abs(S[i][2])==1 for i in range(len(S))if i not in qzero)
    assert 12*(4-3)==4*3 and 13*(4-3)>4*3
    options={}
    for b,ps in enumerate(blocks):
        for q in directions:
            indices=[pindex[p,r]for p in ps for r in qzero if S[r]==S[q]or S[r]==tuple(-x for x in S[q])]
            for k in (2,3,4):
                options[b,q,k]=[tuple(c)for c in combinations(indices,k)
                                if all(A[i]>>j&1 for i,j in combinations(c,2))]
            assert [len(options[b,q,k])for k in (2,3,4)]==[16,8,2]
            assert not any(all(A[i]>>j&1 for i,j in combinations(c,2))for c in combinations(indices,5))
    anchors=set()
    for qs in permutations(directions):
        for ks in ((4,4,2),(4,2,4),(2,4,4),(4,3,3),(3,4,3),(3,3,4)):
            for choice in product(*(options[b,qs[b],ks[b]]for b in range(3))):
                mask=sum(1<<i for part in choice for i in part)
                assert mask.bit_count()==10
                anchors.add(mask)
    assert len(anchors)==3456
    # Signed projection actions; validate full H, not just the 72-plane graph.
    actions=json.loads((HERE/'symmetry.json').read_text())['actions']
    plane_actions=[]
    for perm,sign in actions:
        assert sorted(perm)==list(range(84)) and set(sign)<={-1,1}
        assert all(H[i][j]==sign[i]*sign[j]*H[perm[i]][perm[j]]for i in range(84)for j in range(84))
        mapping=[]
        for p,q in pv:
            r=S.index(tuple(sign[p]*x for x in S[q]))
            mapping.append(pindex[perm[p],r])
        plane_actions.append(tuple(mapping))
    q_automorphisms=lattice_automorphisms(G)
    for U in q_automorphisms:
        assert all(bil(U[i],U[j],G)==G[i][j]for i in range(3)for j in range(3))
        mapping=tuple(pindex[p,S.index(transformed(S[q],U))]for p,q in pv)
        plane_actions.append(mapping)
    plane_actions=sorted(set(plane_actions))
    for perm in plane_actions:
        assert sorted(perm)==list(range(72))
        assert all(bool(A[i]>>j&1)==bool(A[perm[i]]>>perm[j]&1)for i in range(72)for j in range(72))
    # Enumerate orbits without assuming any precomputed orbit representative.
    left=set(anchors);orbits=[]
    while left:
        seed=min(left);orbit={seed};todo=[seed]
        while todo:
            vs=list(bits(todo.pop()))
            for perm in plane_actions:
                image=sum(1<<perm[i]for i in vs)
                assert image in anchors
                if image not in orbit:
                    orbit.add(image);todo.append(image)
        left-=orbit
        fixed=list(bits(seed));common=(1<<len(V))-1
        for i in fixed:
            common &= A[i]
        B=induced(A,bits(common))
        decision=solve(B,12,'A2_plus_4_anchor')
        assert decision['excluded']
        orbits.append({'size':len(orbit),'anchor':[pv[i]for i in fixed],
                       'common_neighbors':len(B),**decision})
    assert sorted(o['size']for o in orbits)==[72,144,216,432,432,864,1296]
    return {'mod3_shell_class_sizes':[6,6,6],
            'single_class_scaled_D3_embeddings':sublattices,
            'maximum_mixed_residual_points':12,
            'required_plane_points_for_22':10,
            'plane_anchor_count':len(anchors),'orbit_sizes':[o['size']for o in orbits],
            'projection_generators_checked':len(actions),
            'lattice_automorphisms_checked':len(q_automorphisms),
            'decisions':orbits}
