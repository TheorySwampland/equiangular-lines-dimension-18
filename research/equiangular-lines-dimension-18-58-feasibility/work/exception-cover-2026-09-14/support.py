"""Exact root support from the same global auxiliary function.
For a degree-d exception-coprime R with square trace Q, each root rho obeys
f(rho^2) < Q - 7(d-1)/4. Above 5, f is strictly increasing.
"""
from functools import lru_cache
from fractions import Fraction as F
from pathlib import Path
import json
from auxiliary import interval,log_scaled
HERE=Path(__file__).resolve().parent

@lru_cache(None)
def point_lower(y):
    data=json.loads((HERE/'auxiliary.json').read_text());lo=F(y)
    for p,w in zip(data['polynomials'],data['weights_numerator']):
        a,b=interval(p,F(y),F(y));assert a==b and a!=0
        lo-=F(w,1000)*log_scaled(abs(a))[1]
    return lo

@lru_cache(None)
def radius(d,Q):
    threshold=F(Q)-F(7*(d-1),4)
    for k in range(36,81):
        r=F(k,16)
        if point_lower(r*r)>threshold:return k,16
    return 5,1

if __name__=='__main__':
    for d,Q in [(5,9),(8,20),(9,21),(10,21),(11,20),(11,21)]:
        n,v=radius(d,Q);print(d,Q,f'{n}/{v}',float(F(n,v)),float(point_lower(F(n,v)**2)),float(F(Q)-F(7*(d-1),4)))
