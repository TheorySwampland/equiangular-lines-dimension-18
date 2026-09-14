"""Exact small-resultant grids for R(0), R(1), R(-1).
From Q > 7d/4 + (122/100)log|R(0)| + (498/1000)log|R(1)R(-1)|.
Grids are conservative: rational log lower bounds may retain extra tuples.
"""
from functools import lru_cache
from fractions import Fraction as F
from auxiliary import log_scaled

@lru_cache(None)
def grid(d,Q):
    gap=F(Q)-F(7*d,4)
    if gap<=0:return []
    if gap>F(7,2):return None # resource policy: skip this optional cut entirely
    lim=1000*gap
    out=[];u=1
    while True:
        lu=1220*log_scaled(F(u))[0]
        if lu>=lim:break
        z=1
        while lu+498*log_scaled(F(z))[0]<lim:z+=1
        M=z-1
        for a in range(1,M+1):
            for b in range(1,M//a+1):
                if (a-b)%2:continue # integer polynomials have R(1)==R(-1) mod 2
                for su in (-1,1):
                    for sa in (-1,1):
                        for sb in (-1,1):out.append((su*u,sa*a,sb*b))
        u+=1
    return sorted(out)

if __name__=='__main__':
    for d,Q in [(9,16),(10,18),(10,19),(11,20),(11,21),(10,20)]:
        rows=grid(d,Q);print(d,Q,len(rows),len({(v+w)//2-u for u,v,w in rows}))
