"""Independent finite audit by multiplicity recursion and direct matrix algebra.

This checks finite implications, not the general written geometry or a Lean proof.
The count recursion groups by size instead of selecting ten sorted entries.
"""
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations
import hashlib,json,time
import sympy as s
from sympy.polys.matrices import DomainMatrix
import verify as primary
HERE=Path(__file__).resolve().parent

def alternative_counts():
    out=[]
    def visit(size,slots,total,square,chosen):
        if size==0:
            if total==0 and square<=364:
                out.append(tuple([0]*slots+sorted(chosen)))
            return
        if total<0 or total>size*slots or square>364:return
        for k in range(min(slots,total//size,(364-square)//(size*size))+1):
            visit(size-1,slots-k,total-k*size,square+k*size*size,chosen+[size]*k)
    visit(19,10,52,0,[])
    assert len(out)==len(set(out))==4357
    return sorted(out)

def run():
    start=time.monotonic();old=primary.run();rows=alternative_counts()
    raw=primary.count_domain()
    assert rows==raw['before']
    filtered=[]
    for v in rows:
        # Clear denominators with exact SymPy rationals, separately from Fraction.
        a=sum(s.Rational(x,27-x) for x in v)
        if a<=s.Rational(13,5) and sum(x*x for x in v)<=358:filtered.append(v)
    assert filtered==raw['final']
    signs=[(1,)+tuple(1 if i in I else -1 for i in range(5)) for I in combinations(range(5),2)]
    ranks=[DomainMatrix.from_Matrix(s.Matrix([signs[i] for i in J])).convert_to(s.GF(3)).rank() for J in combinations(range(10),7)]
    assert ranks==[5]*120
    inverses=0
    for rec in old['inverse_controls']:
        ns=rec['counts'];M=s.Matrix([[s.Rational(24,ns[i]) if i==j else s.Rational(8,9) for j in range(len(ns))] for i in range(len(ns))])
        answer=16*sum(M.inv())
        assert answer==s.Rational(rec['rank_lower_bound']);inverses+=1
    G=s.Matrix(old['nine_point_obstruction']['gram']);z=s.Matrix(old['nine_point_obstruction']['integer_unit_coefficients'])
    assert G.rank()==8 and (z.T*G*z)[0]==1
    assert all(c>=0 for c in (-G).charpoly().all_coeffs())
    # Independently derive the second-moment and coupling equations symbolically.
    S,E,T=s.symbols('S E T');P=(52**2-S)/2
    gap=s.expand(4756-(9940+8*S)/9-s.Rational(208**2,13))
    assert gap==s.Rational(8,9)*(364-S)
    h=s.symbols('h');four_k=s.expand(36*52-36*E+6*(P+2*h)-2*P)
    assert s.expand(four_k/4-(468-9*E+P+3*h))==0
    # An equality count vector for the Bessel capacity is not a realization.
    boundary=(3,3,3,3,3,3,7,9,9,9)
    assert sum(boundary)==52 and sum(s.Rational(x,27-x) for x in boundary)==s.Rational(13,5)
    # The accepted finite domain has genuine slack examples; an impossible
    # size-13 pillar cannot be accidentally accepted at total 52.
    assert all(max(v)<=12 and sum(x>0 for x in v)>=8 for v in filtered)
    result={'verified':True,'independent_count_method':'multiplicity by size, descending; no ten-entry prefix enumeration',
      'unfiltered_vectors':len(rows),'remaining_vectors':len(filtered),'rational_inverse_checks':inverses,
      'independent_mod3_ranks':len(ranks),'nine_point_gram_independently_verified':True,
      'symbolic_second_moment_identities':2,'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
      'seconds':time.monotonic()-start,'scope':'Independent finite arithmetic, not a proof assistant formalization or general 58-line exclusion'}
    (HERE/'independent-audit.json').write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':print(json.dumps(run(),indent=2))
