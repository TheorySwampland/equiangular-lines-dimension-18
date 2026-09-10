"""Exact necessary B-placement filter from the Kron diagonal inequality."""
from pathlib import Path
from itertools import combinations,accumulate
from fractions import Fraction as F
import json
from probe_boundary import canon
P=Path(__file__).resolve().parent

def run():
 rows=[]
 for k in (1,3,5,7,9,11):
  for parts in ((14,),(10,4),(8,6),(6,4,4)):
   ends=[0]+list(accumulate(parts));old=set();new=set()
   for B in combinations(range(14),15-k):
    if any(sum(l<=i<r for i in B)%2 for l,r in zip(ends,ends[1:])):continue
    key=canon(B,parts);old.add(key);okay=True
    for l,r in zip(ends,ends[1:]):
     b=[i-l for i in B if l<=i<r];n=r-l
     if not b:continue
     gaps=[(b[(i+1)%len(b)]-b[i])%n for i in range(len(b))]
     if any(F(1,gaps[i-1])+F(1,gaps[i])<1 for i in range(len(gaps))):okay=False
    if okay:new.add(key)
   rows.append({'k':k,'parts':list(parts),'even_type_placement_orbits':len(old),'after_Kron_diagonal':len(new)})
 result={'rows':rows,'scope':'Exact necessary type-placement filter; not complete core geometries or whole k exclusions.'}
 (P/'placement-filter.json').write_text(json.dumps(result,indent=2)+'\n')
 return result
if __name__=='__main__':print(json.dumps(run(),indent=2))
