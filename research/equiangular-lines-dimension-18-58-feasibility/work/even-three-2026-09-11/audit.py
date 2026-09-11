"""Separate SymPy and ambient-coordinate audit of the new finite tables.

Does not import verify.py or the rational/root helper modules. This is an
independent finite-arithmetic audit, not a second proof of the main theorem.
"""
from itertools import product,combinations
from pathlib import Path
from fractions import Fraction
import json,sympy as s
HERE=Path(__file__).resolve().parent

def run():
    got=json.loads((HERE/'verification.json').read_text());tested=0
    for sign,table in got['pair_tables'].items():
        for name,old in table.items():
            h,k=map(int,name.split(','))
            new=[x for x in range(-16,17) if x*x<=h*k
                 and (x*x-h*k)%3==0 and (x*x-h*k)%4==0
                 and (x-3)**2<=(15-h)*(15-k)]
            assert new==old;tested+=1
    # Ambient E7 simple roots, independently of Cartan reflection generation.
    B=s.Matrix([[1,-1,-1,-1,-1,-1,-1,1],[2,2,0,0,0,0,0,0],[-2,2,0,0,0,0,0,0],
                [0,-2,2,0,0,0,0,0],[0,0,-2,2,0,0,0,0],[0,0,0,-2,2,0,0,0],[0,0,0,0,-2,2,0,0]])/2
    C=B*B.T;assert C.det()==2 and C.is_positive_definite
    z=s.Matrix([0,0,0,0,0,1,s.Rational(1,2),s.Rational(-1,2)])
    assert (z.T*z)[0]==s.Rational(3,2)
    q=B*z;alpha=C.inv()*q
    assert all(v.q==1 for v in q) and all(v.q==1 for v in 2*alpha)
    dual_checks=0
    for labels in product((0,1),repeat=7):
        u=C.inv()*s.Matrix(labels)
        height=(q.T*u)[0]
        assert (height.q==1)==all(v.q==1 for v in u);dual_checks+=1
    simplex_checks=0
    for n,a in [(1,5),(2,6),(3,6)]:
        C=a*s.eye(n)-s.ones(n)
        for y in product((-4,2,-3,3),repeat=n):
            x=C.inv()*s.Matrix(y)
            assert C*x==s.Matrix(y)
            assert (s.Matrix(y).T*x)[0]>=0;simplex_checks+=1
    # Re-derive single-axis negative branch equations, not the saved enumeration.
    n4,u,v,n9=s.symbols('n4 u v n9')
    solution=s.solve([4*(n4+u)+v-48,4*n4+13*(u+v)+9*n9-384,2*u-v-n4],[n4,n9,u],dict=True)[0]
    assert solution[u]==v/4+4
    assert solution[u].subs(v,4)==5
    cases=[vv for vv in (0,4,8) if solution[n9].subs(v,vv).q==1]
    assert cases==[4]
    aa,b,c,d,e,n5=s.symbols('aa b c d e n5')
    equations=[n5+b+e-16,4*n5+4*aa+b+16*c+9*d-96,
               5*n5+8*(aa+b+c)+9*(d+e)-384]
    solved=s.solve(equations,[aa,d,e],dict=True)[0]
    assert s.expand(solved[aa]-(36+b/2+2*c+2*n5))==0
    matching=s.diag(*([s.Matrix([[2,-2],[-2,2]])]*16))
    assert matching.rank()==16 and matching.is_positive_semidefinite
    result={'verified':True,'pair_sets_recomputed':tested,'E7_dual_parity_labels':dual_checks,
       'simplex_inverse_controls':simplex_checks,'single_axis_forced_u':5,
       'two_simplex_elimination_checked':True,'residual_matching_rank':16}
    (HERE/'independent-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2));return result

if __name__=='__main__': run()
