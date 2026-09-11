"""Rebuild the complete inherited two-high layer and apply the new uniform gate."""
from pathlib import Path
from collections import Counter
import sys,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'prime-cofactor-2026-09-11'))
import frontier_update as prime

def run():
    prior=prime.run(write=False);records=[];before=Counter();after=Counter()
    for r in prior['records']:
        m=r['zero_multiplicity'];c=r['nonzero_cofactor_constant']
        old=r['status']!='unresolved'
        old=old or (m>=1 and abs(c)==1 and (m,c)!=(2,-1))
        old=old or (m%2==1 and abs(c)==3 and m>1)
        old=old or (m==8 and abs(c)==3)
        if not old:before[m,c]+=1
        new=(not old and m==8 and abs(c)==2)
        label='inherited_exclusion' if old else 'new_even_two' if new else 'unresolved'
        rec={k:v for k,v in r.items() if k not in ('old_code','status')};rec['status']=label
        records.append(rec)
        if label=='unresolved':after[m,c]+=1
    assert before=={(8,-2):22,(8,2):10,(8,-4):1,(8,-5):1}
    assert after=={(8,-4):1,(8,-5):1}
    cnt=Counter(r['status'] for r in records)
    assert cnt=={'inherited_exclusion':335,'new_even_two':32,'unresolved':2}
    return {'verified':True,'scope':'Entire 369-item two-high-factor basic layer; NOT all 58-line candidates',
      'basic_count':369,'inherited_exclusions':335,'new_exclusions':32,'remaining_count':2,
      'remaining_records':[r for r in records if r['status']=='unresolved'],
      'records':records,'prior_input_hashes':prior['prior_inputs_sha256']}
if __name__=='__main__':print(json.dumps(run(),indent=2))
