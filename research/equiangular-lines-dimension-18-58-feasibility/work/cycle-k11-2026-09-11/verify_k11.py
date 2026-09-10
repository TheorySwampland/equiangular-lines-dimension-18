"""Independent exact k=11 replay. No optimizer or float exclusion.

Roots: all 5^6 off-diagonal boxes. Axes: balanced multinomial words,
not the discovery's ternary partitions. External signs: all 2^13 masks,
with reverse-order rational principal inverses and full norm histograms.
"""
from pathlib import Path
import sys,itertools,json,math,time,hashlib,os
from collections import Counter
from fractions import Fraction as F
import numpy as np
import sympy as s
P=Path(__file__).resolve().parent
OLD=P.parent/'cycle-extension-2026-09-11';sys.path.insert(0,str(OLD))
from verify_cycle_extension import cycle_gram,psd_rank,balanced_words,vectors
from probe_boundary import canon
from probe_geometry import permutations as graph_group

def psd3(E):
 a,b,c,d,f,g=E.T
 minors=np.array([a*d-b*b,a*g-c*c,d*g-f*f]).T
 det=a*d*g+2*b*c*f-a*f*f-d*c*c-g*b*b
 ok=(np.min(E[:,[0,3,5]],axis=1)>=0)&np.all(minors>=0,axis=1)&(det>=0)
 rank=np.where(det!=0,3,np.where(np.any(minors!=0,axis=1),2,np.where(np.any(E[:,[0,3,5]]!=0,axis=1),1,0)))
 return ok,rank

def canonical_word(word):
 names={};out=[]
 for v in word:
  if abs(v) not in names:names[abs(v)]=(len(names)+1)*(1 if v>0 else -1)
  out.append(names[abs(v)]*(1 if v>0 else -1))
 return tuple(out)

def roots():
 pairs=list(itertools.combinations(range(4),2));out=[]
 for tail in itertools.product(range(-2,3),repeat=6):
  A=np.eye(4,dtype=np.int64)*2
  for (i,j),v in zip(pairs,tail):A[i,j]=A[j,i]=v
  if A.sum(axis=1).any():continue
  Y=s.Matrix(A)
  if psd_rank(Y)[0]:out.append(Y)
 assert len(out)==15
 return out

def placements(parts):
 offsets=[0]+list(itertools.accumulate(parts));remaining=set()
 for B in itertools.combinations(range(14),4):
  if all(sum(l<=v<r for v in B)%2==0 for l,r in zip(offsets,offsets[1:])):remaining.add(B)
 full=set(remaining);gens=[]
 for j,n in enumerate(parts):
  o=offsets[j]
  for kind in ('rotate','reflect'):
   g=list(range(14))
   for i in range(n):g[o+i]=o+((i+1)%n if kind=='rotate' else (-i)%n)
   gens.append(g)
 for i,j in itertools.combinations(range(len(parts)),2):
  if parts[i]==parts[j]:
   g=list(range(14));o,p=offsets[i],offsets[j]
   for t in range(parts[i]):g[o+t]=p+t;g[p+t]=o+t
   gens.append(g)
 reps=[];sizes=[]
 while remaining:
  seed=min(remaining);orbit={seed};todo=[seed]
  while todo:
   v=todo.pop()
   for p in gens:
    w=tuple(sorted(p[i] for i in v))
    if w not in orbit:orbit.add(w);todo.append(w)
  assert orbit<=remaining
  remaining-=orbit;rep=canon(seed,parts);assert rep in orbit
  assert {canon(v,parts) for v in orbit}=={rep}
  reps.append(rep);sizes.append(len(orbit))
 assert sum(sizes)==len(full)
 return sorted(reps),len(full)

def null_rows(K,D,parts):
 rows=[]
 for v in K.nullspace():
  den=math.lcm(*(int(x.q) for x in v));rows.append([int(x*den) for x in v])
 start=0
 for n in parts:
  rows.append([int(start<=i<start+n) for i in D]);start+=n
 return np.array(rows,dtype=np.int64)

def run():
 start=time.monotonic();ys=roots();boundary=json.load(open(P/'boundary-discovery.json'))
 axes=json.load(open(P/'axes-discovery.json'));result=[];allcanonical=[];maxbound=0;axis_pairs=0
 selected=os.environ.get('K11_GROUP')
 for gi,g in enumerate(boundary['rows']):
  if selected is not None and selected!=str(gi):continue
  parts=g['parts'];reps,raw_placements=placements(parts);assert len(reps)==g['placements']
  R=s.diag(*[cycle_gram(n)[0] for n in parts]);recovered=[];pairs=0
  for B in reps:
   groups=[];o=0
   for n in parts:groups.append([j for j,v in enumerate(B) if o<=v<o+n]);o+=n
   for Y in ys:
    if any(any(sum(Y[j,i] for i in grp) for j in range(4)) for grp in groups):continue
    pairs+=1;X=R.copy()
    for i,u in enumerate(B):
     for j,v in enumerate(B):X[u,v]-=Y[i,j]
    ok,rank=psd_rank(X)
    if ok and rank<=11:recovered.append((tuple(B),tuple(Y),rank))
  expect={(tuple(r['B']),tuple(s.Matrix(r['Y'])),r['rankX']) for r in g['survivors']}
  assert pairs==g['pairs'] and set(recovered)==expect
  label_total=0;canonical_total=0
  for rn,row in enumerate(g['survivors']):
   B=row['B'];D=row['D'];Y=s.Matrix(row['Y']);K=s.Matrix(row['K']);ZB=R.extract(B,B)-Y
   # Moore-Penrose elimination, independently of discovery's principal inverse.
   ZBP=ZB.pinv();C=R.extract(D,B);assert C*ZBP*ZB==C
   assert K==R.extract(D,D)-C*ZBP*C.T
   KP=K.pinv();assert K*KP*K==K and KP*K*KP==KP and K*KP==(K*KP).T
   den=math.lcm(*(int(x.q) for x in KP));Q=np.array(KP*den,dtype=np.int64)
   nr=null_rows(K,D,parts);words=balanced_words(10);expected=set()
   for hit in axes['rows'][gi]['rows'][rn]['hits']:
    W=np.array(hit['W'],dtype=np.int64)[D]
    lab=[(int(np.flatnonzero(v)[0])+1)*int(sum(v)) for v in W]
    expected.add(canonical_word(lab))
   got=set();labeled=0;entrybound=3*den+200*int(np.max(abs(Q)))
   bound=6*entrybound**3;maxbound=max(maxbound,bound);assert bound<2**63
   for low in range(0,len(words),32768):
    labs=words[low:low+32768];WW=vectors(labs)
    keep=np.all(np.matmul(nr,WW)==0,axis=(1,2));labs=labs[keep];WW=WW[keep]
    if not len(WW):continue
    E=np.matmul(np.matmul(WW.transpose(0,2,1),Q),WW)
    L=3*den*np.eye(3,dtype=np.int64)[None,:,:]-2*E
    flat=L[:,[0,0,0,1,1,2],[0,1,2,1,2,2]];ok,rank=psd3(flat)
    indices=np.flatnonzero(ok&(rank<=11-row['rankX']))
    for ix in indices:got.add(canonical_word(labs[ix]));labeled+=1
   axis_pairs+=len(words)
   assert got==expected,(parts,rn,len(got),len(expected))
   for hit in axes['rows'][gi]['rows'][rn]['hits']:
    W=s.Matrix(hit['W']);X=R-s.Rational(2,3)*W*W.T
    for i,u in enumerate(B):
     for j,v in enumerate(B):X[u,v]-=Y[i,j]
    assert psd_rank(X)==(True,8);allcanonical.append((parts,tuple(B),Y,W))
   label_total+=labeled;canonical_total+=len(got)
   print('seed',parts,rn,'labeled',labeled,'canonical',len(got),'seconds',time.monotonic()-start,flush=True)
  result.append({'parts':parts,'all_B_placements':raw_placements,'B_orbits':len(reps),'boundary_root_pairs':pairs,'boundary_survivors':len(expect),'labeled_axis_survivors':label_total,'axis_canonical_survivors':canonical_total})
  print('independent axes',result[-1],'seconds',time.monotonic()-start,flush=True)
 if selected is not None and selected!='final':
  (P/f'verification-group-{selected}.json').write_text(json.dumps({'verified':True,'rows':result,'axis_pairs':axis_pairs,'maxbound':maxbound,'axes_sha256':hashlib.sha256((P/'axes-discovery.json').read_bytes()).hexdigest(),'boundary_sha256':hashlib.sha256((P/'boundary-discovery.json').read_bytes()).hexdigest(),'seconds':time.monotonic()-start},indent=2))
  return
 if selected=='final':
  for gi,g in enumerate(boundary['rows']):
   ck=json.load(open(P/f'verification-group-{gi}.json'));assert ck['verified']
   assert ck['axes_sha256']==hashlib.sha256((P/'axes-discovery.json').read_bytes()).hexdigest()
   assert ck['boundary_sha256']==hashlib.sha256((P/'boundary-discovery.json').read_bytes()).hexdigest()
   result+=ck['rows'];axis_pairs+=ck['axis_pairs'];maxbound=max(maxbound,ck['maxbound'])
   for r in axes['rows'][gi]['rows']:
    for h in r['hits']:allcanonical.append((g['parts'],tuple(r['B']),s.Matrix(r['Y']),s.Matrix(h['W'])))
 # Full geometric orbit coverage, using all group images, not just a canonical hash.
 geometries=json.load(open(P/'geometries.json'));seen=set();orb=[]
 for r in geometries:
  B=r['B'];Y=np.zeros((14,14),dtype=np.int64);Y[np.ix_(B,B)]=np.array(r['Y'],dtype=np.int64)
  W=np.array(r['W'],dtype=np.int64);G=W@W.T;perms=graph_group(r['parts'],B)
  R=np.array(s.diag(*[cycle_gram(n)[0] for n in r['parts']]),dtype=np.int64);members=set()
  for p in perms:
   assert np.array_equal(R,R[np.ix_(p,p)]) and {p[i] for i in B}==set(B)
   members.add((tuple(Y[np.ix_(p,p)].ravel()),tuple(G[np.ix_(p,p)].ravel())))
  orb.append(members)
 for parts,B,Y,W in allcanonical:
  YY=np.zeros((14,14),dtype=np.int64);YY[np.ix_(B,B)]=np.array(Y,dtype=np.int64);GG=np.array(W*W.T,dtype=np.int64)
  key=(tuple(YY.ravel()),tuple(GG.ravel()))
  match=[i for i,r in enumerate(geometries) if r['parts']==parts and tuple(r['B'])==B and key in orb[i]]
  assert len(match)==1;seen.add(match[0])
 assert len(seen)==25 and len(allcanonical)==636
 # Direct external check using reversed principal basis and kernel equations.
 external=json.load(open(P/'external-discovery.json'));ext=[]
 for row in geometries:
  B=row['B'];W=s.Matrix(row['W']);Y=s.Matrix(row['Y']);Z=s.diag(*[cycle_gram(n)[0] for n in row['parts']])-s.Rational(2,3)*W*W.T
  for i,u in enumerate(B):
   for j,v in enumerate(B):Z[u,v]-=Y[i,j]
  assert psd_rank(Z)==(True,8)
  reverse=list(range(13,-1,-1));rr=Z.extract(reverse,reverse);ids=[reverse[i] for i in rr.rref()[1]]
  Zi=Z.extract(ids,ids).inv();restore=Z[:,ids]*Zi;assert restore*Z.extract(ids,ids)*restore.T==Z
  null=[]
  for v in Z.nullspace():
   d=math.lcm(*(int(x.q) for x in v));null.append([int(x*d) for x in v])
  null=np.array(null,dtype=np.int64)
  yids=list(Y.rref()[1]);Yi=Y.extract(yids,yids).inv();yr=Y[:,yids]*Yi;hs=[]
  for h in itertools.product(range(-2,3),repeat=4):
   hc=s.Matrix(h);ha=hc.extract(yids,[0])
   if yr*ha==hc and (ha.T*Yi*ha)[0]<=s.Rational(7,2):hs.append(h)
  signs=[];ends=[0]+list(itertools.accumulate(row['parts']))
  for bits in range(1<<13):
   sig=[1]+[1-2*((bits>>j)&1) for j in range(13)]
   if all(sum(sig[l:r])==0 for l,r in zip(ends,ends[1:])):signs.append(sig)
  signs=np.array(signs,dtype=np.int64);hist=Counter();tested=0
  Zif=[[F(v) for v in line] for line in Zi.tolist()];Wi=np.array(W,dtype=np.int64)
  for axis in range(3):
   for sg in(-1,1):
    pu=sg*Wi[:,axis]
    for h in hs:
     hh=np.zeros(14,dtype=np.int64);hh[B]=h;t3=3*signs-pu[None,:]-3*hh[None,:]
     good=np.all(t3@null.T==0,axis=1);tested+=len(t3)
     for v in t3[good]:
      v=list(map(int,v[ids]));energy=sum(F(v[i]*v[j])*Zif[i][j] for i in range(8) for j in range(8))/9
      assert energy!=F(4,3);hist[str(energy)]+=1
  expected=external[row['id']];assert tested==expected['A_tested'] and dict(hist)==expected['norm_histogram']
  ext.append({'id':row['id'],'parts':row['parts'],'Z_rank':8,'D_axis_rank':row['axis_rank'],'tested_A_labels':tested,'range_A_labels':sum(hist.values()),'actual_A_norm':'4/3','no_equal_norm':True,'minimum_norm':str(min(map(F,hist))),'norm_histogram':dict(hist)})
 print('external verified',sum(r['tested_A_labels'] for r in ext),'seconds',time.monotonic()-start,flush=True)
 res={'verified':True,'scope':'Whole k=11 of one fixed integer parent, NOT the whole parent or general 58 problem','base_commit':'f4a495c0590db436a030cb9417c9881ec4e6e8d0','root_Gram_box_checked':5**6,'root_Gram_count':15,'boundary_and_axis_rows':result,'axis_multiset_seed_checks':axis_pairs,'canonical_axes':636,'core_geometries':25,'external_labels':sum(r['tested_A_labels'] for r in ext),'range_labels':sum(r['range_A_labels'] for r in ext),'external_survivors':0,'largest_int64_determinant_bound':maxbound,'external_rows':ext,'seconds':time.monotonic()-start}
 (P/'verification.json').write_text(json.dumps(res,indent=2));return res
if __name__=='__main__':
 if not __debug__:raise RuntimeError('Assertions must remain enabled')
 run()
