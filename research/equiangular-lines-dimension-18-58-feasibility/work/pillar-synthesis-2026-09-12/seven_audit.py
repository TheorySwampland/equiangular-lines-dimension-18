"""Independent seven-point coefficient audit by ordered flags.

Unlike seven_model's subset contraction and orbit-size marginals, this uses
all 7! orderings for each representative and an independent physical inverse.
"""
from pathlib import Path
from fractions import Fraction as F
from itertools import permutations,combinations,product
from collections import Counter
from math import factorial
import json,time
import sympy as sp
import seven_model as main
HERE=Path(__file__).resolve().parent

def run():
    start=time.monotonic();model=main.make();geo={}
    for k in (4,5):
        for anchor in main.classes(k)[0]:
            S=[[0 if i==j else 1 for j in range(k)] for i in range(k)]
            for b,(i,j) in enumerate(combinations(range(1,k),2)):
                if anchor>>b&1:S[i][j]=S[j][i]=-1
            inv=sp.Matrix([[5 if i==j else S[i][j] for j in range(k)] for i in range(k)]).inv()
            vectors=[sp.Matrix((1,)+z) for z in product((1,-1),repeat=k-1)]
            pr=[[F((u.T*inv*v)[0])/5 for v in vectors] for u in vectors]
            norm=[1-pr[i][i] for i in range(len(vectors))]
            geo[k,anchor]=(pr,norm)
    entries=0;orders=0
    for cid,rep in enumerate(main.classes(7)[0]):
        S=main.matrix(7,rep);hist=Counter()
        for p in permutations(range(7)):
            ori=(1,)+tuple(S[p[0]][p[i]] for i in range(1,7))
            T=[[S[p[i]][p[j]]*ori[i]*ori[j] for j in range(7)] for i in range(7)]
            for k in (4,5):
                anchor=sum((T[i][j]<0)<<b for b,(i,j) in enumerate(combinations(range(1,k),2)))
                if (k,anchor) not in geo:continue
                i=sum((T[k][j]<0)<<(k-1-j) for j in range(1,k))
                j=sum((T[k+1][b]<0)<<(k-1-b) for b in range(1,k))
                hist[k,anchor,i,j,T[k][k+1]]+=1
            orders+=1
        for (k,anchor),(pr,norm) in geo.items():
            m=len(norm);c=58-k;M0=sum(count for (kk,a,i,j,t),count in hist.items() if (kk,a)==(k,anchor))
            pairs={(i,j,t):F(count,factorial(7)) for (kk,a,i,j,t),count in hist.items() if (kk,a)==(k,anchor)}
            mu=[sum(n for (i,j,t),n in pairs.items() if i==u) for u in range(m)]
            for degree in range(3):
                off=int(degree==0);size=m+off;B=[[F(0)]*size for _ in range(size)]
                if off:
                    B[0][0]=F(M0,factorial(7))
                    for i in range(m):B[0][i+1]=B[i+1][0]=mu[i]
                for i in range(m):B[i+off][i+off]+=mu[i]*norm[i]**degree/c
                for (i,j,t),prob in pairs.items():
                    x=F(t,5)-pr[i][j]
                    h=1 if degree==0 else x if degree==1 else ((18-k)*x*x-norm[i]*norm[j])/(17-k)
                    B[i+off][j+off]+=F(c-1,c)*h*prob
                assert B==model[k,anchor,degree][cid],(cid,k,anchor,degree)
                entries+=size*size
    result={'verified':True,'seven_point_orderings':orders,'exact_matrix_entries_compared':entries,
      'method':'Ordered seven-point flags and separate SymPy physical Gram inverses',
      'scope':'Independent coefficient implementation, not an actual 58-line construction or full geometric consistency',
      'seconds':time.monotonic()-start}
    (HERE/'seven-independent-audit.json').write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':print(json.dumps(run(),indent=2))
