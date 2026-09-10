"""Universal truncated frame-spectrum support constraints, without spectra.

H=5F-16I on R^18 has tr(H^2)=65, hence -9I<H<9I. Therefore
tr((I +/- H/9) p(H/9)^2)>=0 for every cubic p. The two resulting 4x4
matrices use only seven-point counts. Coefficients and verification are exact.
"""
from pathlib import Path
import sys,json,math
from fractions import Fraction as F
import numpy as np
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'route-reset-2026-09-10'))
from local_moment_probe import classes,matrix,edges
from verify_local_moment_witness import psd_ldl

def coefficients(N=59,dimension=18):
 cs={m:classes(m) for m in range(1,8)};offset={};nv=0
 for m,c in cs.items():offset[m]=nv;nv+=len(c['reps'])
 gram=[[F(0)]*nv for _ in range(8)];gram[0][0]=F(dimension)
 for k in range(1,8):
  for m in range(1,k+1):
   weight=(-1)**(k-m)*math.comb(N-m-1,k-m)
   for i,rep in enumerate(cs[m]['reps']):
    countscale=F(math.comb(N,m)*cs[m]['sizes'][i],1<<len(edges(m)))
    S=matrix(m,rep)+5*np.eye(m,dtype=np.int64)
    tr=int(np.trace(np.linalg.matrix_power(S,k)))
    gram[k][offset[m]+i]+=weight*countscale*tr
 moment=[[sum(F(math.comb(k,j)*(-16)**(k-j))*gram[j][v] for j in range(k+1)) for v in range(nv)] for k in range(8)]
 return moment

def blocks(rank=18):
 moment=coefficients();moment[0]=[F(rank)]+[F(0)]*83
 out=[]
 for sign in (1,-1):
  B=[[[moment[i+j][v]/9**(i+j)+sign*moment[i+j+1][v]/9**(i+j+1) for j in range(4)] for i in range(4)] for v in range(84)]
  out.append(B)
 return out

def check(path,rank=18):
 js=json.loads(Path(path).read_text());x=[F(v) for m in range(1,8) for v in js['relative_densities'][str(m)]];mo=coefficients();mom=[sum(c*v for c,v in zip(row,x)) for row in mo];out=[]
 for sign,B in zip((1,-1),blocks(rank)):
  M=[[sum(B[v][i][j]*x[v] for v in range(84)) for j in range(4)] for i in range(4)]
  good,detail=psd_ldl(M);out.append({'sign':sign,'passes':good,'detail':detail,'matrix':[list(map(str,r)) for r in M]})
 return {'rank_parameter':rank,'conditional_rank_assumption':rank<18,'passes':all(t['passes'] for t in out),'moments':list(map(str,mom)),'simple_plus_slack':str(9*mom[6]+mom[7]),'simple_minus_slack':str(9*mom[6]-mom[7]),'blocks':out}
if __name__=='__main__':print(json.dumps(check(sys.argv[1]),indent=2))
