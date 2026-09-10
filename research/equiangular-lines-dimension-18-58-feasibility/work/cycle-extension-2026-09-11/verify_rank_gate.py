"""Exact positive and negative controls for the rank-update/range gate."""
from pathlib import Path
import json
import numpy as np
import sympy as s
from verify_cycle_extension import psd_rank
P=Path(__file__).resolve().parent

def run():
    rng=np.random.default_rng(580020);controls=0;positive=0;negative=0;rank_boundary=0
    for n in (4,5,6):
        for trial in range(8):
            W=s.Matrix(rng.integers(-2,3,size=(n,3)).tolist())
            A=s.Matrix(rng.integers(-2,3,size=(n,n-2)).tolist())
            R=s.Rational(2,3)*W*W.T+A*A.T
            if not psd_rank(R)[0] or R.det()==0:continue
            Z=R-s.Rational(2,3)*W*W.T;E=W.T*R.inv()*W
            L=s.Rational(3,2)*s.eye(3)-E
            ok,rz=psd_rank(Z);ol,rl=psd_rank(L)
            assert ok and ol and n-rz==3-rl
            rank_boundary+=1
            for mode in (0,1):
                C=A*s.Matrix(rng.integers(-2,3,size=(n-2,2)).tolist()) if mode==0 else s.Matrix(rng.integers(-2,3,size=(n,2)).tolist())
                M=W.T*R.inv()*C
                direct=all(v.T*C==s.zeros(1,2) for v in Z.nullspace())
                reduced=all(v.T*M==s.zeros(1,2) for v in L.nullspace())
                assert direct==reduced
                controls+=1;positive+=int(direct);negative+=int(not direct)
    assert positive and negative
    out={'verified':True,'rational_range_controls':controls,'positive':positive,'negative':negative,'singular_rank_boundaries':rank_boundary,
         'scope':'Independent exact controls of the rank and cross-block identities, not line systems'}
    (P/'rank-gate-controls.json').write_text(json.dumps(out,indent=2)+'\n');return out
if __name__=='__main__':print(run())
