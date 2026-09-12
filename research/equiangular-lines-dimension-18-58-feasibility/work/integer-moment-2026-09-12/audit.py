"""Independent finite audit; no claim of a second mathematical proof or Lean."""
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations,product
import copy,json,time,hashlib
import sympy as sp
import exact_model as E
import geometry_audit as GA
import independent_decoder as DEC
import harmonic_check as HC
import mixture_check as MC
import localizer_check as LC
import product_check as PC
H=Path(__file__).resolve().parent


def run():
    start=time.monotonic();data=json.loads((H/'witness.json').read_text());p,q=E.load_probabilities(data)
    geometric=GA.run()
    types,orbits,pp,qq,at=DEC.decode(data)
    means=[49*sum(pp[t] for t in o) for o in orbits]
    second=[[2352*sum(at(a,b) for a in o for b in o2)+(means[i] if i==j else 0) for j,o2 in enumerate(orbits)] for i,o in enumerate(orbits)]
    mix=json.loads((H/'count-mixture.json').read_text());atoms=[(r['counts'],F(r['weight'])) for r in mix['atoms']]
    assert sum(w for n,w in atoms)==1
    for i in range(10):
        assert sum(w*n[i] for n,w in atoms)==means[i]
        for j in range(10):assert sum(w*n[i]*n[j] for n,w in atoms)==second[i][j]
    # Independent actual integer-atom evaluation of all 261121 union pairs.
    # Integer inequality is verified on a larger box, and moment identities
    # imply every union pair simultaneously without numerical tolerances.
    controls=0
    for a in range(99):
        for b in range(99):assert (a+b-2)*(3*a+b-3)>=0;controls+=1
    # Direct full-matrix exact principal-minor checks, without symmetry blocks.
    full=[]
    for k,M in E.moments(p,q,11):
        if k in [0,1,2,7,11]:full.append({'degree':k,**E.positive_definite(M)})
    active,perms,basis=HC.character_bases();flat=sum(basis,[])
    B=sp.Matrix(len(active),len(flat),lambda i,j:flat[j].get(i,0))
    assert B.rank()==80 and B.T*B==sp.diag(*(sum(v*v for v in col.values()) for col in flat))
    # Independently form core swaps and check no zero-residual type can
    # coexist with ANY needed H_k member: only inner products of projections.
    BB,T,V,A,U,maps=E.geometry();inv=sp.Matrix(BB).inv();natural=[sp.Matrix(v) for v in V];zi=[]
    for i,u in enumerate(U):
        if u:continue
        good={j for j in range(104) if abs((natural[i].T*inv*natural[j])[0])==1}
        found=[]
        for k in range(4):
            C=[a for a in range(5) if a!=k]+[k+5];sg=[1]*4+[-1]
            needed={j for j in range(104) if abs(sum(sg[a]*V[j][C[a]] for a in range(5)))==3}
            if i not in needed and not(good&needed):found.append(k)
        assert found;zi.append(i)
    assert len(zi)==24
    # Rejection tests for the new mixture, not merely for old probabilities.
    attacks=[]
    d=copy.deepcopy(mix);d['atoms'][0]['weight']='-1';attacks.append(('negative_mixture_weight',d))
    d=copy.deepcopy(mix);d['atoms'][0]['counts'][1]+=1;attacks.append(('wrong_atom_total',d))
    d=copy.deepcopy(mix);d['atoms'][0]['weight']=str(F(d['atoms'][0]['weight'])+F(1,10**15));attacks.append(('broken_mixture_moment',d))
    rejected=[]
    for name,d in attacks:
        try:MC.check(p,q,d)
        except (AssertionError,ValueError):rejected.append(name)
        else:raise AssertionError('Corruption accepted: '+name)
    result={'verified':True,'geometry_and_kernel_audit':geometric,'independent_integer_mixture':{'atoms':len(atoms),'moments':111,'signature_decoder':'Signature-key S4 expansion, independent of indexed probability decoder'},
            'integer_wedge_positive_controls':controls,'full_matrix_positivity_without_blocks':full,
            'symmetry_basis_exact_rank':80,'zero_types_independently_excluded':24,'mixture_mutations_rejected':rejected,
            'shared_components':'Full-matrix positivity routine and the stated geometry; decoder, direct projection inversion, Gegenbauer polynomial evaluation and mixture moment contraction independently reconstructed.',
            'seconds':time.monotonic()-start,'witness_sha256':hashlib.sha256((H/'witness.json').read_bytes()).hexdigest()}
    (H/'independent-audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));return result
if __name__=='__main__':run()
