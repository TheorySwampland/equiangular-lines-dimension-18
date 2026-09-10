"""Exact global triangle-count covariance, absent from a rooted-only cone."""
from math import comb
from fractions import Fraction as F
from pathlib import Path
import json
from local_moment_probe import classes,matrix,edges

def check(path):
    js=json.loads(Path(path).read_text());N=js['N']
    vals={int(m):list(map(F,v)) for m,v in js['relative_densities'].items()}
    cs={m:classes(m) for m in range(1,7)}
    mean=vals[3][int(cs[3]['ids'][0])]/2;second=F(0);parts=[]
    for r in range(4):
        m=6-r;A=(0,1,2);B=tuple(range(r))+tuple(range(3,6-r));prob=F(0)
        for mask in range(1<<len(edges(m))):
            S=matrix(m,mask)
            def sign(ind):
                i,j,k=ind;return S[i,j]*S[j,k]*S[k,i]
            if sign(A)==1 and sign(B)==1:prob+=vals[m][int(cs[m]['ids'][mask])]/(1<<len(edges(m)))
        weight=F(comb(3,r)*comb(N-3,3-r),comb(N,3));second+=weight*prob
        parts.append({'overlap':r,'probability':str(prob),'weight':str(weight)})
    variance=second-mean*mean
    return {'N':N,'mean_fraction_positive_triangles':str(mean),'second_moment':str(second),'variance':str(variance),'passes_global_triangle_variance':variance>=0,'parts':parts}
