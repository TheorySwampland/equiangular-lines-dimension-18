"""Independent symbolic coverage audit, without importing the main verifier."""
from itertools import permutations, product
from math import isqrt
from pathlib import Path
import json
import sympy as sp


def run():
    if not __debug__:
        raise RuntimeError('Do not disable assertions')
    representatives = [sp.Matrix([[4,1,1],[1,4,-1],[1,-1,4]]),
                       sp.Matrix([[4,1,1],[1,4,-2],[1,-2,4]]),
                       sp.Matrix([[4,1,2],[1,4,2],[2,2,4]])]
    orbit = set()
    for G in representatives:
        for perm in permutations(range(3)):
            H = G.extract(perm, perm)
            for signs in product((-1,1), repeat=3):
                D = sp.diag(*signs)
                K = D*H*D
                orbit.add((int(K[0,1]),int(K[0,2]),int(K[1,2])))
    independently_retained = set()
    for a,b,c in product(range(-3,4),repeat=3):
        G = sp.Matrix([[4,a,b],[a,4,c],[b,c,4]])
        if not G.is_positive_definite or not any(v%2 for v in (a,b,c)):
            continue
        determinant = int(G.det())
        while determinant % 2 == 0:
            determinant //= 2
        if isqrt(determinant)**2 == determinant:
            independently_retained.add((a,b,c))
    assert independently_retained == orbit and len(orbit)==28
    kernel_counts=[]
    for G,p in zip(representatives,(5,3,3)):
        tested=0
        for entries in product(range(p),repeat=3):
            if not any(entries):
                continue
            v=sp.Matrix(entries)
            if any(int(a)%p for a in G*v):
                continue
            tested+=1
            assert int((v.T*G*v)[0])%(2*p*p)!=0
        assert tested==p*p-1
        kernel_counts.append(tested)
    out={'verified':True,'symbolic_Gram_triples':343,'exact_signed_permutation_orbit_size':len(orbit),
         'all_nonzero_kernel_vectors_checked':kernel_counts,
         'scope':'Independent finite coverage and odd-prime obstruction audit; no main verifier imported.'}
    Path(__file__).with_name('independent-audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))
    return out

if __name__=='__main__':
    run()
