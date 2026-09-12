"""Check a genuine coarse integer-count distribution, not a line construction."""
from fractions import Fraction as F
from pathlib import Path
import json
from count_check import orbit_moments


def check(p,q,data):
    groups,mu,M,C=orbit_moments(p,q);caps=[24,24,6,49,30,12,8,12,49,8];hw=[1,1,0,0,0,1,1,0,0,0]
    assert data['caps']==caps and data['h_weights']==hw and data['sum']==49 and data['h_range']==[12,16]
    atoms=[]
    for rec in data['atoms']:
        v=rec['counts'];w=F(rec['weight']);assert len(v)==10 and all(type(x) is int for x in v)
        assert w>0 and all(0<=x<=c for x,c in zip(v,caps)) and sum(v)==49 and v[0]==0
        assert 12<=sum(a*b for a,b in zip(hw,v))<=16
        atoms.append((v,w))
    assert len({tuple(n) for n,w in atoms})==len(atoms)
    assert sum(w for n,w in atoms)==1
    for i in range(10):
        assert sum(w*n[i] for n,w in atoms)==mu[i]
        for j in range(10):assert sum(w*n[i]*n[j] for n,w in atoms)==M[i][j]
    return {'atoms':len(atoms),'first_moments_checked':10,'second_moments_checked':100,
            'minimum_weight':str(min(w for n,w in atoms)),'constant_moment_checked':True,
            'consequence':'Every degree-at-most-two inequality in these coarse counts that is valid on this WEAK integer domain also holds for the witness.',
            'not_implied':['A single deterministic orbit-count vector','A joint distribution of the 104 individual type counts','Any simultaneous rank-nine residual Gram realization','Validity of all stronger count bounds derived from geometry']}
