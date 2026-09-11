"""Exact grouped generating-function count and independently checked old list.
All zero roots fill the unused degree. No Seidel realizability is claimed.
"""
from pathlib import Path
from collections import Counter,defaultdict
from math import comb
import json,time,hashlib,argparse
HERE=Path(__file__).resolve().parent

def cat(c):return c if abs(c) in (1,3) else 0 # 0 labels other nonzero norms, never the zero polynomial factor.
def cmul(a,b):return cat(a*b) if a and b else 0

def count(library):
 groups=Counter((len(p)-1,-p[1],p[1]**2-2*(p[2] if len(p)>2 else 0),cat(p[-1])) for p in library if p!=[1,0])
 dp={(0,0,0,1):1};steps=[]
 for (d,t,q,c),multiplicity in sorted(groups.items(),key=lambda v:(v[0][2],v[0])):
  new=dict(dp)
  for (D,T,Q,C),n in dp.items():
   cc=C
   for k in range(1,min((18-D)//d,(21-Q)//q)+1):
    dd,tt,qq=D+k*d,T+k*t,Q+k*q;cc=cmul(cc,c)
    if (1-tt)**2>(18-dd)*(21-qq):continue
    key=(dd,tt,qq,cc)
    new[key]=new.get(key,0)+n*comb(multiplicity+k-1,k)
  dp=new
  steps.append(len(dp))
 hist=Counter({(18-D,c):n for (D,t,q,c),n in dp.items() if t==1 and q==21})
 return hist,{'factor_signature_groups':len(groups),'final_state_count':len(dp),'max_states':max(steps)}

def run(archive_path=None):
 from low_exact import library
 start=time.monotonic();lib,libstats=library();raw=json.dumps(lib,separators=(',',':')).encode();hist,stats=count(lib)
 result={'scope':'Complete basic degree<=4 factor layer; counts of necessary polynomial domain, not Seidel realizations','total':sum(hist.values()),'histogram':[{'zero_multiplicity':m,'cofactor_category':c if c else 'other_nonzero','count':v} for (m,c),v in sorted(hist.items())],**stats}
 unit=sum(v for (m,c),v in hist.items() if m>0 and abs(c)==1 and (m,c)!=(2,-1))
 norm3=sum(v for (m,c),v in hist.items() if m%2 and abs(c)==3 and m!=1)
 result.update(unit_rule_excluded=unit,odd_norm3_rule_excluded=norm3,not_excluded_by_these_rules=result['total']-unit-norm3)
 if archive_path:
  ar=Path(archive_path).read_bytes();data=json.loads(ar)['rows'];seen=set();hh=Counter();libraryset=set(map(tuple,lib))
  def mul(p,q):
   a=[0]*(len(p)+len(q)-1)
   for i,x in enumerate(p):
    for j,y in enumerate(q):a[i+j]+=x*y
   return a
  for r in data:
   p=[1]
   for f,k in r['factors']:
    assert tuple(f) in libraryset and isinstance(k,int) and k>0
    for _ in range(k):p=mul(p,f)
   assert p==r['polynomial'] and len(p)==19 and p[:3]==[1,-1,-10]
   assert tuple(p) not in seen;seen.add(tuple(p))
   m=0
   while p[-1]==0:m+=1;p.pop()
   assert m==r['zero_mult'];hh[m,cat(p[-1])]+=1
  assert hh==hist
  result['legacy_list_audit']={'verified':True,'every_factor_membership_and_product_checked':len(seen),'histogram_equal':True,'sha256':hashlib.sha256(ar).hexdigest()}
 assert result['total']==44475 and unit==9965 and norm3==2687
 result.update(verified=True,seconds=time.monotonic()-start,library_sha256=hashlib.sha256(raw).hexdigest(),library_reconstruction=libstats)
 (HERE/'low-frontier-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--archive');a=p.parse_args();run(a.archive)
