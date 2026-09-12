"""Exact arithmetic for a joint pillar-capacity theorem and two obstructions.

The geometric argument is in proof.md. Finite count vectors are necessary
count data, not Seidel matrices. No optimizer or parent-spectrum list is used.
"""
from fractions import Fraction as F
from itertools import combinations,product
from collections import Counter
from pathlib import Path
import hashlib,json,sys,time
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'five-clique-2026-09-12'))
from model import inverse,psd_rank
sys.path.insert(0,str(HERE.parent/'route-review-2026-09-12'))
from construction import build


def matmul(A,B):
 return [[sum(x*y for x,y in zip(a,b)) for b in zip(*B)] for a in A]

def moment(n):return sum(F(x,27-x) for x in n)

def partitions(total,length,lower=0,upper=19,budget=364):
 if length==0:
  if total==0:yield ()
  return
 if length==1:
  if lower<=total<=upper and total*total<=budget:yield (total,)
  return
 for a in range(lower,min(upper,total//length)+1):
  r=total-a
  if r>upper*(length-1):continue
  q,s=divmod(r,length-1)
  if a*a+(length-1-s)*q*q+s*(q+1)**2>budget:continue
  for tail in partitions(r,length-1,a,upper,budget-a*a):yield (a,)+tail

def count_domain():
 before=list(partitions(52,10));passed=[n for n in before if moment(n)<=F(13,5)]
 assert len(before)==4357 and len(passed)==2530
 assert max(map(lambda n:sum(x*x for x in n),passed))==360
 border=[n for n in passed if sum(x*x for x in n)==360]
 assert border==[(0,1,1,7,7,7,7,7,7,8)]
 final=[n for n in passed if sum(x*x for x in n)<360]
 assert len(final)==2529 and max(sum(x*x for x in n) for n in final)==358
 return {'before':before,'passed':passed,'final':final,'border':border}

def joint_inverse_controls():
 tests=[]
 for ns in [(1,),(2,3),(5,)*10,(0,1,1,7,7,7,7,7,7,8),(3,3,3,3,3,3,7,9,9,9)]:
  ns=tuple(x for x in ns if x);L=len(ns)
  B=[[F(24,ns[i]) if i==j else F(8,9) for j in range(L)] for i in range(L)]
  assert psd_rank(B)==(True,L)
  actual=16*sum(sum(row) for row in inverse(B));A=moment(ns)
  assert actual==18*A/(1+A)
  tests.append({'counts':ns,'rank_lower_bound':str(actual)})
 return tests

def thresholds():
 out=[]
 for n in range(48,54):
  L=next(k for k in range(1,11) if F(n,k)<27 and F(n)/(27-F(n,k))<=F(13,5))
  M=max(k for k in range(1,20) if F(k,27-k)+F(n-k)/(27-F(n-k,9))<=F(13,5))
  out.append([n,L,M])
 assert out==[[48,6,14],[49,7,14],[50,7,13],[51,7,13],[52,8,12],[53,9,11]]
 return out

def no_360():
 signs=[[1 if i in (0,)+J else -1 for i in range(6)] for J in combinations(range(1,6),2)]
 total=[[sum(s[i]*s[j] for s in signs)%3 for j in range(6)] for i in range(6)]
 assert total==[[1]*6 for _ in range(6)]
 # Exact rank mod 3 of every seven chosen types is five (hence any >=8).
 def rank3(A):
  A=[[x%3 for x in row] for row in A];r=0
  for j in range(6):
   k=next((k for k in range(r,len(A)) if A[k][j]),None)
   if k is None:continue
   A[r],A[k]=A[k],A[r];a=pow(A[r][j],-1,3);A[r]=[a*x%3 for x in A[r]]
   for k in range(len(A)):
    if k!=r:
     a=A[k][j];A[k]=[(x-a*y)%3 for x,y in zip(A[k],A[r])]
   r+=1
  return r
 ranks=[rank3([signs[i] for i in I]) for I in combinations(range(10),7)]
 assert min(ranks)==max(ranks)==5
 checked=0
 for a in range(10):
  for b in range(10):
   if a==b:continue
   W=[[(1-signs[a][i]*signs[a][j]+signs[b][i]*signs[b][j])%3 for j in range(6)] for i in range(6)]
   assert all(row!=[1]*6 for row in W)
   assert all(W[i][i]==1 and sum(W[i])%3==0 for i in range(6))
   checked+=1
 assert checked==90
 # For S=360: c=4k/9, k<=4 and k==S-1 mod3, hence k=2.
 possible=[k for k in range(5) if (k-359)%3==0];assert possible==[2]
 assert 6*F(4,3)>6*F(8,9)
 return {'seven_type_ranks_checked':len(ranks),'residue_assignments_checked':checked,'coupling_norm_squared':'8/9','sum_w_norm_squared':'16/3','six_nonzero_w_lower_bound':'8'}

def nine_point_unit():
 S=[[0 if i==j else -1 for j in range(5)] for i in range(5)]
 for k in (0,0,1,1):
  u=[-1 if i==k else 1 for i in range(5)]+[1]*(len(S)-5)
  for row,a in zip(S,u):row.append(a)
  S.append(u+[0])
 G=[[S[i][j]+5*int(i==j) for j in range(9)] for i in range(9)]
 z=[2,2,3,3,3,-1,-1,-1,-1]
 assert psd_rank(G)==(True,8)
 pair=[sum(a*b for a,b in zip(row,z)) for row in G]
 assert sum(a*b for a,b in zip(pair,z))==1 and sum(z)%2==1
 assert pair==[-1,-1,1,1,1,1,1,1,1]
 # None of the 36 seven-subsets has a unit vector with all coefficients +/-1.
 for I in combinations(range(9),7):
  for tail in product((-1,1),repeat=6):
   v=(1,)+tail
   assert sum(v[a]*G[i][j]*v[b] for a,i in enumerate(I) for b,j in enumerate(I))!=1
 return {'seven_subset_signed_checks':2304,'gram':G,'integer_unit_coefficients':z,'rank':8,'squared_norm':1,'contains_forbidden_singleton_count_pattern':[2,2,0,0,0],'dimension18_global_extension_upper_bound':25,'upper_bound_source':'Odd-unit lemma, reproved in proof.md'}

def find_five(S,limit=6):
 out=[];N=len(S)
 for a in range(N):
  vs=list(range(a+1,N));adj={i:{j for j in vs if j!=i and S[i][j]*S[a][i]*S[a][j]==-1} for i in vs}
  def go(chosen,cands):
   if len(chosen)==4:
    out.append((a,)+tuple(chosen));return
   for k,i in enumerate(cands):
    if len(out)>=limit:return
    go(chosen+[i],[j for j in cands[k+1:] if j in adj[i]])
  go([],vs)
  if len(out)>=limit:break
 return out

def seed_controls():
 W,G=build();S=[[G[i][j]-5*int(i==j) for j in range(57)] for i in range(57)]
 controls=[];pairs=0
 for C in find_five(S):
  ori=[1]+[-S[C[0]][i] for i in C[1:]];data=[];counts=Counter()
  for i in range(57):
   if i in C:continue
   s=[S[i][j]*a for j,a in zip(C,ori)];sgn=1 if sum(s)>0 else -1;s=[sgn*x for x in s]
   if s.count(-1)!=2:continue
   key=tuple(k for k,x in enumerate(s) if x==-1);counts[key]+=1;data.append((i,sgn,s,key))
  for ii,(i,a,s,key) in enumerate(data):
   for jj,(j,b,t,key2) in enumerate(data):
    p=F(sum(x*y for x,y in zip(s,t))+sum(s)*sum(t),6)
    actual=(a*b*G[i][j])**2-p*p
    expected=F(24) if i==j else F(0) if key==key2 else F(8,9)
    assert actual==expected;pairs+=1
  ns=tuple(counts.get(J,0) for J in combinations(range(5),2));A=moment(ns)
  assert A<=F(13,5)
  controls.append({'core_indices':C,'main_counts':ns,'main_points':sum(ns),'joint_capacity':str(A)})
 assert len(controls)==6
 return {'known_57_seed':True,'fixed_negative_five_cores':controls,'operator_gram_entries_checked':pairs,'not_a_new_58_construction':True}

def completion_controls():
 B=[[6*int(i==j)-1 for j in range(5)] for i in range(5)]
 assert sum(map(sum,B))==5 and [sum(row) for row in B]==[1]*5
 signatures=[]
 for tail in product((-1,1),repeat=4):
  v=(1,)+tail;v=tuple(a if sum(v)>0 else -a for a in v)
  signatures.append([v.count(-1),sum(v)])
 assert Counter(map(tuple,signatures))==Counter({(0,5):1,(1,3):5,(2,1):10})
 W,G=build();S=[[G[i][j]-5*int(i==j) for j in range(57)] for i in range(57)]
 out=[]
 for C in find_five(S):
  ori=[1]+[-S[C[0]][i] for i in C[1:]]
  z=[sum(a*W[i][j] for a,i in zip(ori,C)) for j in range(len(W[0]))]
  assert sum(x*x for x in z)==90
  bad=[];same=[]
  for i in range(57):
   ip=F(sum(x*y for x,y in zip(z,W[i])),18)
   if abs(ip)==3:bad.append(i)
   elif abs(ip)==5:same.append(i)
   else:assert abs(ip)==1
  if not same:
   V=[v for i,v in enumerate(W) if i not in bad]+[z]
   G1=[[F(sum(x*y for x,y in zip(a,b)),18) for b in V] for a in V]
   assert all(G1[i][i]==5 and all(abs(G1[i][j])==1 for j in range(i)) for i in range(len(V)))
   assert psd_rank(G1)[0] and psd_rank(G1)[1]<=18
   for a,i in zip(ori,C):assert sum(x*y for x,y in zip(z,W[i]))*a==18
  else:
   assert len(same)==1 and not bad
  out.append({'core_indices':C,'singleton_exceptions':len(bad),'completion_already_present':bool(same),
              'resulting_actual_line_count':57 if same else 58-len(bad)})
 return {'all_16_signature_patterns_checked':True,'seed_replacement_controls':out,
         'use_of_59_nonexistence':'Only the e=0 corollary; the completion formula and all other new results do not use it.',
         'old_59_proof_replayed_this_round':False}

def run():
 t0=time.monotonic();D=count_domain();inv=joint_inverse_controls();tab=thresholds();zero=no_360();unit=nine_point_unit();seed=seed_controls();completion=completion_controls()
 raw=json.dumps(D['final'],separators=(',',':')).encode()
 result={'verified':True,'scope':'Uniform main-pillar capacity and base-six count restrictions; not a complete five/six-base exclusion or a 58-line construction',
  'baseline_commit':'136029d7fe9267b94fb499342ec8224deb6b2ba3','joint_capacity_bound':'sum n/(27-n) <= 13/5',
  'main_total_occupied_min_size_max':tab,'base_six':{'sum':52,'raw_quadratic_bound':364,'unordered_vectors_under_old_bound':len(D['before']),'after_joint_capacity':len(D['passed']),'after_ternary_360_obstruction':len(D['final']),'sum_of_squares_upper_bound':358,'largest_pillar_upper_bound':12,'nonempty_pillars_lower_bound':8,'counts_hash':hashlib.sha256(raw).hexdigest(),'count_vectors_are_not_configurations':True},
  'sixth_line_completion':completion,'inverse_controls':inv,'ternary_border_check':zero,'nine_point_obstruction':unit,'actual_configuration_controls':seed,
  'general_58_decided':False,'new_complete_parent_spectra_excluded':0,'status_58':'active','status_59_optimization':'pending','seconds':time.monotonic()-t0}
 (HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 (HERE/'base-six-counts.json').write_text(json.dumps({'scope':'Unordered necessary pillar count vectors; labels/cross-pairs not solved','vectors':D['final']},indent=2)+'\n')
 return result
if __name__=='__main__':print(json.dumps(run(),ensure_ascii=False,indent=2))
