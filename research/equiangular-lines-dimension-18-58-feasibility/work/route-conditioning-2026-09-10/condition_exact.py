"""Exact reconstruction and verification INCLUDING fixed triangle moments.

Unlike the earlier rationalizer, both T and T^2 equations are enforced exactly.
This is a feasibility certificate of a finite relaxation, never a line system.
"""
from pathlib import Path
import sys,json,time,hashlib,argparse
from fractions import Fraction as F
from math import comb
import numpy as np
import sympy as sp
HERE=Path(__file__).resolve().parent;OLD=HERE.parent/'route-reset-2026-09-10';sys.path.insert(0,str(OLD))
from local_moment_probe import classes,matrix,edges,encode,append
from verify_local_moment_witness import verify
from global_triangle_probe import check as triangle_check
from global_tensor_probe import exact_check as h2_check
from global_harmonic4_probe import exact_check as h4_check

def equations(T,N=59,localize=False):
 cs={m:classes(m) for m in range(1,8)};ids={};n=0
 for m,c in cs.items():
  for i in range(len(c['reps'])):ids[m,i]=n;n+=1
 def idx(m,mask):return ids[m,int(cs[m]['ids'][mask])]
 rows=[]
 for m,c in cs.items():
  row=[F(0)]*(n+1)
  for i,size in enumerate(c['sizes']):row[ids[m,i]]=F(size,1<<len(edges(m)))
  row[-1]=1;rows.append(row)
  if m<7:
   for mask in c['reps']:
    S=matrix(m,mask);row=[F(0)]*(n+1);row[idx(m,mask)]=F(1,1<<len(edges(m)))
    for umask in range(1<<(m-1)):
     u=np.array([1]+[1-2*((umask>>(j-1))&1) for j in range(1,m)])
     row[idx(m+1,encode(append(S,u)))]-=F(1,1<<len(edges(m+1)))
    rows.append(row)
 # Exact zero-probability faces from local Gram failure, independent of probe.
 from verify_local_moment_witness import psd_ldl
 for m,c in cs.items():
  for j,mask in enumerate(c['reps']):
   S=matrix(m,mask);G=[[F(int(S[a,b]),5)+int(a==b) for b in range(m)] for a in range(m)]
   if not psd_ldl(G)[0]:
    row=[F(0)]*(n+1);row[ids[m,j]]=1;rows.append(row)
 first=[F(0)]*(n+1);first[idx(3,0)]=F(1,2);first[-1]=F(T,comb(N,3));rows.append(first)
 second=[F(0)]*(n+1)
 for r in range(4):
  m=6-r;A=(0,1,2);B=tuple(range(r))+tuple(range(3,m))
  weight=F(comb(3,r)*comb(N-3,3-r),comb(N,3)*(1<<len(edges(m))))
  for mask in range(1<<len(edges(m))):
   S=matrix(m,mask)
   def sign(ind):
    i,j,k=ind;return S[i,j]*S[j,k]*S[k,i]
   if sign(A)==1 and sign(B)==1:second[idx(m,mask)]+=weight
 second[-1]=F(T,comb(N,3))**2;rows.append(second)
 if localize:
  from triangle_localizing import equations as local_equations
  rows.extend([r+[F(0)] for r in local_equations(T,N)])
 return cs,ids,rows

def reconstruct(source,out,denominator=10**14):
 js=json.loads(Path(source).read_bytes());T=js['triangle_count'];cs,ids,rows=equations(T,localize=js.get('localize',False))
 n=len(ids);rawx=js['x'];R,pivots=sp.Matrix(rows).rref();assert n not in pivots
 x=[F(round(y*denominator),denominator) for y in rawx];free=[j for j in range(n) if j not in pivots]
 for i,p in enumerate(pivots):x[p]=F(R[i,n])-sum(F(R[i,j])*x[j] for j in free)
 assert all(z>=0 for z in x)
 assert all(sum(r[i]*x[i] for i in range(n))==r[-1] for r in rows)
 data={'localize':js.get('localize',False),'mixed_tensor4':js.get('mixed_tensor4',False),'symmetric_tensor6':js.get('symmetric_tensor6',False),'scope':'Specified seven-point rooted+joint2+joint4 relaxation with fixed integer triangle count; NOT a line configuration','N':59,'dimension':18,'max_points':7,'harmonic_degree':8,'triangle_count':T,'class_representatives':{m:c['reps'] for m,c in cs.items()},'relative_densities':{m:[str(x[ids[m,j]]) for j in range(len(c['reps']))] for m,c in cs.items()},'equation_rank':len(pivots),'free_coordinates':len(free),'denominator_parameter':denominator}
 Path(out).write_text(json.dumps(data,indent=2)+'\n');return data

def check(path):
 began=time.monotonic();raw=Path(path).read_bytes();js=json.loads(raw);T=js['triangle_count'];cs,ids,rows=equations(T,localize=js.get('localize',False))
 assert js['class_representatives']=={str(m):c['reps'] for m,c in cs.items()}
 values={int(m):list(map(F,v)) for m,v in js['relative_densities'].items()};x=[v for m in range(1,8) for v in values[m]]
 assert all(sum(r[i]*x[i] for i in range(len(x)))==r[-1] for r in rows)
 local=verify(cs,values,59,18,8);tri=triangle_check(path);h2=h2_check(path);h4=h4_check(path)
 assert tri['passes_global_triangle_variance'] and F(tri['variance'])==0
 assert F(tri['mean_fraction_positive_triangles'])==F(T,32509)
 assert h2['passes'] and h4['passes']
 extra={}
 if js.get('localize'):
  from triangle_localizing import check as local_check
  extra['triangle_localizing']=local_check(path);assert extra['triangle_localizing']['passed']
 if js.get('mixed_tensor4'):
  from mixed_tensor4 import exact_check as mixed_check
  ans=mixed_check(path);assert ans['passes'];extra['mixed_tensor4']=ans['detail']
 if js.get('symmetric_tensor6'):
  from symmetric_tensor6 import exact_check as sym6_check
  ans=sym6_check(path);assert ans['passes'];extra['symmetric_tensor6']=ans['detail']
 if js.get('frame_localizing'):
  from frame_localizing import exact_check as frame_check
  ans=frame_check(path);assert ans['passes'];extra['frame_localizing']=[v['detail'] for v in ans['blocks']]
 return {'verified':True,'additional_checks':extra,'input_sha256':hashlib.sha256(raw).hexdigest(),'scope':js['scope'],'triangle_count':T,'exact_triangle_variance':tri['variance'],'triangle_mean':tri['mean_fraction_positive_triangles'],'local_psd_blocks':local['psd_blocks'],'total_psd_blocks':local['psd_blocks']+3+int(js.get('mixed_tensor4',False))+int(js.get('symmetric_tensor6',False))+4*int(js.get('frame_localizing',False)),'population_groups':local['population_groups'],'integer_inequalities_checked':local['integer_inequalities_checked'],'global_harmonic2':h2['detail'],'global_harmonic4':h4['detail'],'seconds':time.monotonic()-began}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('--out',default='condition-witness.json');p.add_argument('--verify-only',action='store_true');a=p.parse_args()
 if not a.verify_only:reconstruct(a.source,a.out)
 ans=check(a.source if a.verify_only else a.out);Path(a.out+'.verification.json').write_text(json.dumps(ans,indent=2)+'\n');print(json.dumps(ans,indent=2))
