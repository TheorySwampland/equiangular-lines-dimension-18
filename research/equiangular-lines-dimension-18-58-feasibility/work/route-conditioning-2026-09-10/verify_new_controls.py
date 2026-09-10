"""Independent ambient-tensor and actual-configuration controls for new kernels."""
from pathlib import Path
import sys,json,time,tempfile
from fractions import Fraction as F
from itertools import combinations,permutations
from math import factorial,comb,prod
import numpy as np
import scipy.linalg as la
HERE=Path(__file__).resolve().parent;OLD=HERE.parent/'route-reset-2026-09-10';sys.path.insert(0,str(OLD))
from local_moment_probe import classes,matrix,edges,encode
from verify_local_moment_witness import psd_ldl
import mixed_tensor4 as mix
import symmetric_tensor6 as six
import frame_localizing as frame
import triangle_localizing as tri


def tensor_outer(vectors,atom):
 out=np.array(1,dtype=np.int64)
 for i in atom:out=np.multiply.outer(out,vectors[i])
 return out

def trace_pair(A,p):return np.trace(A,axis1=p[0],axis2=p[1])

def insert_delta(U,pairs,d,degree):
 # Explicit ambient coordinates, independent of Gram-kernel matchings.
 coords=np.indices((d,)*degree);mask=np.ones((d,)*degree,dtype=bool);paired=set()
 for i,j in pairs:mask&=(coords[i]==coords[j]);paired|={i,j}
 left=tuple(i for i in range(degree) if i not in paired)
 return mask.astype(np.int64)*(U[tuple(coords[i] for i in left)] if left else int(U))

def dot_int(A,B):
 bound=A.size*int(np.max(np.abs(A)))*int(np.max(np.abs(B)))
 return int(np.sum(A*B)) if bound<2**63 else sum(int(a)*int(b) for a,b in zip(A.flat,B.flat))

def mixed_control(V,S,d):
 H=(V@V.T)[None];den,AI,CO,*_=mix.projection(d);raws=[];proj=[];atoms=[]
 specs=[(0,mix.WORDS31[0]),(0,mix.WORDS22[0]),(0,mix.WORDS211[0]),(0,mix.WORDS211[2]),(0,mix.WORDS4[0])]
 for sig,word in specs:
  A,W=mix.atoms(S[None],tuple(range(3)),sig,word);atoms.append((A,W));T=sum(int(w)*tensor_outer(V,a) for a,w in zip(A,W[0]));raws.append(T)
  C=[trace_pair(T,p) for p in mix.PAIRS];tr=[int(np.trace(U)) for U in C]
  P=den*T
  for p in range(6):
   U=sum(-int(AI[p,q])*C[q]+int(CO[p,q])*tr[q]*np.eye(d,dtype=np.int64) for q in range(6))
   P+=insert_delta(U,[mix.PAIRS[p]],d,4)
  assert all(not np.any(trace_pair(P,p)) for p in mix.PAIRS);proj.append(P)
 for i,A in enumerate(proj):
  for j,B in enumerate(proj):
   K=int(mix.pair_kernel(H,atoms[i],atoms[j],d)[0]);assert dot_int(A,B)==den*K
 # Fully independent numerical least-squares projector for d=4 only.
 if d==4:
  C=np.zeros((6*d*d,d**4));coordinates=list(np.ndindex((d,)*4))
  for col,co in enumerate(coordinates):
   for p,((i,j),rest) in enumerate(zip(mix.PAIRS,mix.REST)):
    if co[i]==co[j]:C[p*d*d+co[rest[0]]*d+co[rest[1]],col]=1
  Cp=la.pinv(C,atol=1e-12,rtol=1e-12)
  for T,P in zip(raws,proj):assert np.max(abs(T.ravel()-Cp@(C@T.ravel())-P.ravel()/den))<1e-8
 return {'dimension':d,'exact_inner_products':len(proj)**2,'all_six_traces_zero':True,'independent_least_squares_projector':d==4}

def sym6_control(V,S,d):
 H=(V@V.T)[None];D=(d+8)*(d+6)*(d+4);Tlist=[];Alist=[]
 for part in six.TYPES:
  atoms=six.make_atoms(S[None],tuple(range(3)),0,part);Alist.append(atoms);T=np.zeros((d,)*6,dtype=np.int64)
  for atom,w in atoms.items():
   mult=prod(factorial(atom.count(i)) for i in set(atom))
   for perm in set(permutations(atom)):T+=int(w[0])*mult*tensor_outer(V,perm)
  U=np.trace(T,axis1=0,axis2=1);W=np.trace(U,axis1=0,axis2=1);q=int(np.trace(W));P=D*T
  for pairs,left in six.pairsets(6,1):P-=(d+6)*(d+4)*insert_delta(U,pairs,d,6)
  for pairs,left in six.pairsets(6,2):P+=(d+4)*insert_delta(W,pairs,d,6)
  for pairs,left in six.pairsets(6,3):P-=insert_delta(np.array(q),pairs,d,6)
  assert not np.any(np.trace(P,axis1=0,axis2=1));Tlist.append(P)
 inner=six.kernel_engine(H);coeff=[D,-2*(d+6)*(d+4),8*(d+4),-48]
 for i,A in enumerate(Alist):
  for j,B in enumerate(Alist):
   K=int(sum(c*inner(six.traced(H,A,k),six.traced(H,B,k)) for k,c in enumerate(coeff))[0])
   assert dot_int(Tlist[i],Tlist[j])==D*720*K
 return {'dimension':d,'exact_inner_products':len(Alist)**2,'trace_zero':True}


def direct_frame_entries(S,results,N=7,d=18):
 H=S+5*np.eye(N,dtype=np.int64);tr2=F(N)+F(N*(N-1),25);q0=(d-1)*tr2-N*N
 Q=int(25*q0)*H+10*N*(H@H)-d*(H@H@H)
 for result in results:
  m,aid=result['key'];nfeat=m+(1<<(m-1));total=np.zeros((nfeat,nfeat),dtype=np.int64);count=0
  for anchor in permutations(range(N),m):
   signs=S[anchor[0]].copy();signs[anchor[0]]=1; switched=S*signs[:,None]*signs[None,:]
   if encode(switched[np.ix_(anchor,anchor)])!=aid:continue
   C=np.zeros((N,nfeat),dtype=np.int64)
   for j,point in enumerate(anchor):C[point,j]=(N-m)*signs[point]
   for point in range(N):
    if point in anchor:continue
    typ=sum(int(switched[anchor[j],point]<0)<<(j-1) for j in range(1,m));C[point,m+typ]=signs[point]
   total+=C.T@Q@C;count+=1
  denominator=125*(N-m)**2*prod(range(N-m+1,N+1))
  assert [[F(int(z),denominator) for z in row] for row in total]==[list(map(F,row)) for row in result['matrix']]
 return True

def main():
 start=time.monotonic();V=np.zeros((3,4),dtype=np.int64);V[:,0]=1
 for i in range(3):V[i,i+1]=2
 S=np.ones((3,3),dtype=np.int64)-np.eye(3,dtype=np.int64);mc=[mixed_control(V,S,4)];sc=[sym6_control(V,S,4)]
 # Integer realization with a negative triangle: one coordinate per edge,
 # plus three private coordinates per vertex, giving norm 5 and inner +/-1.
 V=np.zeros((3,12),dtype=np.int64);S[1,2]=S[2,1]=-1
 for c,(i,j) in enumerate(combinations(range(3),2)):V[i,c]=1;V[j,c]=S[i,j]
 for i in range(3):V[i,3+3*i:6+3*i]=1
 assert np.array_equal(V@V.T,S+5*np.eye(3,dtype=np.int64));mc.append(mixed_control(V,S,12))
 cs={m:classes(m) for m in range(1,8)};actual=[]
 for mask in (0,1):
  S=matrix(7,mask);assert psd_ldl([[F(int(S[i,j]),5)+int(i==j) for j in range(7)] for i in range(7)])[0]
  vals={}
  for m,c in cs.items():
   counts=[0]*len(c['reps'])
   for sub in combinations(range(7),m):counts[int(c['ids'][encode(S[np.ix_(sub,sub)])])]+=1
   vals[m]=[F(n*(1<<len(edges(m))),comb(7,m)*size) for n,size in zip(counts,c['sizes'])]
  T=sum(int(S[i,j]*S[j,k]*S[k,i]==1) for i,j,k in combinations(range(7),3))
  js={'N':7,'dimension':18,'triangle_count':T,'relative_densities':{m:list(map(str,v)) for m,v in vals.items()}}
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/'actual.json';p.write_text(json.dumps(js));m=mix.exact_check(p);s=six.exact_check(p);f=frame.exact_check(p)
  x=[v for n in range(1,8) for v in vals[n]];eq=tri.equations(T,7)
  assert all(sum(c*v for c,v in zip(r,x))==0 for r in eq)
  assert m['passes'] and s['passes'] and f['passes']
  assert direct_frame_entries(S,f['blocks'])
  actual.append({'mask':mask,'N':7,'dimension':18,'triangle_count':T,'mixed4_psd':m['passes'],'sym6_psd':s['passes'],'frame_psd':[z['passes'] for z in f['blocks']],'fixed_triangle_localizing':True,'direct_frame_entries_match':True})
 bound=[t for t in range(32510) if (1377*(12*t-218573)-17*5971)**2<=4484**2*19057]
 assert bound==list(range(18184,18259))
 out={'passed':True,'mixed_tensor_controls':mc,'sixth_tensor_controls':sc,'actual_configurations':actual,'sharp_triangle_range':{'min':bound[0],'max':bound[-1],'count':len(bound)},'seconds':time.monotonic()-start}
 (HERE/'new-controls.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2));return out
if __name__=='__main__':main()
