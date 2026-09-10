"""Fixed-triangle semidefinite probe using an explicit log-det barrier.

Floating-point optimization is only a candidate generator. Exact certification
is performed by a separate script. No old spectra or deletion records are used.
"""
from pathlib import Path
import sys,json,pickle,time,argparse
from fractions import Fraction as F
from itertools import combinations
import numpy as np
import scipy.linalg as la
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'route-reset-2026-09-10'
sys.path.insert(0,str(OLD))

def load_model(T=None, extra_equalities=(), mixed=False, localize=False, sym6=False):
 with open(HERE/'model-cache.pkl','rb') as f:cs,offs,E,b,bounds,blocks,names,setup=pickle.load(f)

 if mixed:
  with open(HERE/'mixed4-cache.pkl','rb') as f:mix=pickle.load(f)
  blocks=blocks+[mix['coefficient_block']];names=names+[['mixed_tensor4',0]]

 if sym6:
  with open(HERE/'sym6-cache.pkl','rb') as f:sym=pickle.load(f)
  blocks=blocks+[sym['coefficient_block']];names=names+[['symmetric_tensor6',0]]
 E=E.copy();b=b.copy()
 for i,z in enumerate(bounds):
  if z==(0,0):
   row=np.zeros(len(bounds));row[i]=1;E=np.vstack([E,row]);b=np.r_[b,0.]
 if T is not None:
  B=blocks[names.index(['global_triangle',0])];z=float(F(T,32509))
  E=np.vstack([E,B[:,0,1],B[:,1,1]]);b=np.r_[b,z,z*z]
 if localize:
  if T is None:raise ValueError('localization needs fixed T')
  from triangle_localizing import equations
  rows=np.array(equations(T),dtype=float)
  E=np.vstack([E,rows]);b=np.r_[b,np.zeros(len(rows))]
 for row,rhs in extra_equalities:E=np.vstack([E,row]);b=np.r_[b,rhs]
 Z=la.null_space(E,rcond=1e-12);x0=la.lstsq(E,b,cond=1e-12)[0]
 assert np.max(abs(E@x0-b))<1e-10
 old=json.loads((OLD/'witnesses.json').read_text())['joint4']
 xold=np.array([float(F(v)) for m in range(1,8) for v in old['relative_densities'][str(m)]])
 y0=Z.T@(xold-x0)
 mats=[];meta=[];facial=[]
 for name,B in zip(names,blocks):
  C=np.concatenate([np.einsum('v,vij->ij',x0,B)[None],np.einsum('vz,vij->zij',Z,B)])
  flat=C.reshape((-1,B.shape[1]));_,sv,Vh=la.svd(flat,full_matrices=False)
  U=Vh[sv>max(1e-12,1e-11*max(sv))].T
  if not U.shape[1]:continue
  D=np.einsum('ia,pij,jb->pab',U,C,U)
  witness=D[0]+np.einsum('p,pij->ij',y0,D[1:]);scale=max(1e-5,float(la.eigvalsh(witness)[-1]))
  D/=scale;mats.append(D);meta.append(name);facial.append([name,B.shape[1],U.shape[1]])
 # Nonnegative local pattern probabilities, omitting exact zero faces.
 L0=[];LD=[]
 for i,bnd in enumerate(bounds):
  if bnd==(0,0):continue
  L0.append(x0[i]);LD.append(Z[i])
 return {'cs':cs,'offsets':offs,'E':E,'b':b,'bounds':bounds,'blocks':blocks,'names':names,'x0':x0,'Z':Z,'y0':y0,'mats':mats,'L0':np.array(L0),'LD':np.array(LD),'facial':facial}

def barrier_model(mats,L0,LD):
 p=LD.shape[1]+1;groups={}
 for D in mats:
  k=D.shape[-1];der=np.concatenate([D[1:],-np.eye(k)[None]])
  groups.setdefault(k,[]).append((D[0],der))
 G=[]
 for k,rows in groups.items():G.append((np.stack([r[0] for r in rows]),np.stack([r[1] for r in rows])))
 L=np.column_stack([LD,-np.ones(len(LD))]);nu=len(L0)+sum(len(A)*A.shape[-1] for A,D in G)
 def evaluate(w,mu,derivatives=True):
  s=L0+L@w
  if min(s)<=0:return None
  val=-w[-1]-mu*np.log(s).sum()
  if derivatives:
   grad=-mu*(L.T@(1/s));grad[-1]-=1
   hess=mu*((L/s[:,None]).T@(L/s[:,None]))
  for A,D in G:
   M=A+np.einsum('p,apij->aij',w,D)
   try:C=np.linalg.cholesky(M)
   except np.linalg.LinAlgError:return None
   val-=2*mu*np.log(np.diagonal(C,axis1=1,axis2=2)).sum()
   if derivatives:
    inv=np.linalg.inv(M);V=np.einsum('aij,apjk->apik',inv,D)
    grad-=mu*np.einsum('apii->p',V)
    hess+=mu*np.einsum('apij,aqji->pq',V,V,optimize=True)
  return (val,grad,hess) if derivatives else val
 return evaluate,nu

def phase_one(model,cuts=(),start=None,epsilon=1e-8):
 mats=model['mats'];x0,Z=model['x0'],model['Z'];y0=model['y0'].copy() if start is None else start[:-1].copy()
 L0=model['L0'].copy();LD=model['LD'].copy()
 for row in cuts:
  l0=row@x0;ld=row@Z;scale=max(1e-6,np.linalg.norm(ld),abs(l0));L0=np.r_[L0,l0/scale];LD=np.vstack([LD,ld/scale])
 mn=min(np.min(L0+LD@y0),*(np.min(la.eigvalsh(D[0]+np.einsum('p,pij->ij',y0,D[1:]))) for D in mats))
 w=np.r_[y0,mn-1.0] if start is None else start.copy()
 w[-1]=min(w[-1],mn-1e-6)
 fun,nu=barrier_model(mats,L0,LD);trace=[];beg=time.monotonic()
 for mu in [1e-2,2e-3,4e-4,8e-5,1.6e-5,3.2e-6,6.4e-7,1.28e-7,2.56e-8,5.12e-9,1.024e-9,2.048e-10,4.096e-11]:
  for it in range(80):
   eva=fun(w,mu)
   if eva is None:raise ArithmeticError('bad starting point')
   val,g,H=eva
   try:step=la.solve(H,-g,assume_a='pos')
   except la.LinAlgError:step=la.lstsq(H,-g,cond=1e-14)[0]
   dec=-float(g@step)
   if dec<max(1e-13,mu*1e-6):break
   frac=1.
   for bt in range(65):
    f=fun(w+frac*step,mu,False)
    if f is not None and f<=val+.01*frac*(g@step):break
    frac*=.5
   if bt==64:break
   w+=frac*step
  item={'mu':mu,'newton_iterations':it+1,'margin':float(w[-1]),'stationary_gap_estimate_not_certificate':float(mu*nu),'seconds':time.monotonic()-beg};trace.append(item);print(item,flush=True)
  if w[-1]>epsilon or w[-1]+mu*nu<-epsilon:break
 return w,trace

def integer_separate(model,x,tolerance=1e-10):
 rows=[];worst=0.;total=0
 for name,B in zip(model['names'],model['blocks']):
  if isinstance(name[0],int) and name[-1]==0:
   c=59-name[0];d=B.shape[1]-1;mass=B[:,0,0]@x
   if mass<1e-14:continue
   for r in range(1,min(3,d//2)+1):
    for group in combinations(range(1,d+1),r):
     first=B[:,0,group].sum(axis=1);second=B[:,group,:][:,:,group].sum(axis=(1,2))
     mean=c*(first@x)/mass;j=max(0,min(c-1,int(np.floor(mean))))
     row=second-(2*j+1)/c*first+j*(j+1)/(c*c)*B[:,0,0]
     slack=row@x;worst=min(worst,slack);total+=1
     if slack<-tolerance:rows.append((slack,row,name,group,j))
 return sorted(rows,key=lambda a:a[0]),worst,total

def run(T,iterations=12,out=None,mixed=False,localize=False,sym6=False):
 m=load_model(T,mixed=mixed,localize=localize,sym6=sym6);trace=[];cuts=[];start=None;beg=time.monotonic()
 for stage in range(iterations):
  w,nt=phase_one(m,cuts,start);x=m['x0']+m['Z']@w[:-1]
  bad,worst,total=integer_separate(m,x);trace.append({'stage':stage,'newton':nt,'violated_integer_groups':len(bad),'worst_integer_slack':worst});print('STAGE',stage,'T',T,'margin',w[-1],'bad',len(bad),flush=True)
  if not bad or w[-1]<-1e-8:break
  cuts.extend(t[1] for t in bad[:100]);start=w
 result={'localize':localize,'symmetric_tensor6':sym6,'mixed_tensor4':mixed,'triangle_count':T,'N':59,'dimension':18,'max_points':7,'harmonic_degree':8,'method':'log determinant floating candidate generation','status':'candidate' if w[-1]>0 and not bad else 'unresolved_or_infeasible_numeric','margin':float(w[-1]),'x':x.tolist(),'relative_densities':{str(j):x[o:o+len(m['cs'][j]['reps'])].tolist() for j,o in m['offsets'].items()},'trace':trace,'seconds':time.monotonic()-beg,'facial_reduction':m['facial']}
 if out:Path(out).write_text(json.dumps(result,indent=2)+'\n')
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--T',type=int,default=18214);p.add_argument('--out',default='condition-probe.json');p.add_argument('--stages',type=int,default=12);p.add_argument('--mixed',action='store_true');p.add_argument('--localize',action='store_true');p.add_argument('--sym6',action='store_true');a=p.parse_args();print(run(a.T,a.stages,a.out,a.mixed,a.localize,a.sym6)['status'])
