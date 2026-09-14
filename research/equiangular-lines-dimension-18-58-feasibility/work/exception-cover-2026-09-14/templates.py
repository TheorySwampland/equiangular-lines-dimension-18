"""Fixed resultant energy tests for residuals coprime to the exception library."""
from functools import lru_cache
from itertools import product
from pathlib import Path
import json,sympy as sp
from auxiliary import library,X
HERE=Path(__file__).resolve().parent

@lru_cache(None)
def permitted_factors(co):
    """Every possible factor shared with a monic totally real residual is removed."""
    lib={tuple(r['polynomial']) for r in library_cached()}
    p=sp.Poly.from_list(co,X)
    if p.is_zero:return False
    for f,m in p.factor_list()[1]:
        f=f.monic();n=f.degree()
        if any(a.q!=1 for a in f.all_coeffs()):continue # not an algebraic integer factor
        if f.count_roots(-5,5)!=n:continue # not totally real on required support
        if tuple(map(int,f.all_coeffs())) not in lib:return False
    return True

@lru_cache(None)
def library_cached():return library()

def build():
    rows=[]
    for degree in (1,2,3,4):
        for tail in product(range(-3,4),repeat=degree):
            q=(1,)+tail
            if not permitted_factors(q):continue
            minus=list(q);minus[-1]-=1;plus=list(q);plus[-1]+=1
            stronger=permitted_factors(tuple(minus)) and permitted_factors(tuple(plus))
            rows.append({'q':list(q),'bound':'16/11-strict' if stronger else '1-weak'})
    return rows

def verify(rows):
    for row in rows:
        q=tuple(row['q']);assert len(q)>=2 and q[0]==1 and all(type(a)is int for a in q)
        assert permitted_factors(q)
        if row['bound']=='16/11-strict':
            for a in (-1,1):
                v=list(q);v[-1]+=a;assert permitted_factors(tuple(v))
        else:assert row['bound']=='1-weak'
    assert len({tuple(r['q']) for r in rows})==len(rows)
    return True

if __name__=='__main__':
    rows=build();verify(rows);(HERE/'templates.json').write_text(json.dumps(rows,indent=2)+'\n')
    print('TEMPLATES',len(rows),sum(r['bound']=='16/11-strict' for r in rows));print(rows)
