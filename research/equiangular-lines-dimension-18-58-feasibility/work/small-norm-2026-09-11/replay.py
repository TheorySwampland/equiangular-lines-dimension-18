"""Exact current-stage replay; no solver, network, floating root or log.

The old high-factor library and its complete coverage theorem are inherited
with explicit hashes. The low-factor library is independently rebuilt here.
General proofs are in proof.md; this program is not a formal proof assistant.
"""
from pathlib import Path
import sys,json,hashlib,time,argparse
from collections import Counter
HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/'high-factor-frontier-2026-09-11'
sys.path.insert(0,str(PRIOR))
import frontier
from verify import run as arithmetic_check
from controls import run as controls_check
from norm2_control import run as norm2_check
from low_frontier import run as low_check

def unit_excludes(m,c):return m>=1 and abs(c)==1 and (m,c)!=(2,-1)
def norm3_excludes(m,c):return m%2==1 and abs(c)==3 and m!=1

def high_check():
 library=json.loads((PRIOR/'small-factor-library.json').read_text())
 old=frontier.compose(library)
 assert frontier.independently_compose(library)==frontier.polys_from_records(old,library)
 frozen=json.loads((PRIOR/'frontier.json').read_text())
 assert old['records']==frozen['records']
 records=[];groups={}
 for row in old['records']:
  a,b,i,j,m,u,v,g,c,flag=row
  new=bool(flag) or unit_excludes(m,c) or norm3_excludes(m,c)
  reason='inherited' if flag else 'new_unit' if unit_excludes(m,c) else 'new_odd_norm3' if norm3_excludes(m,c) else 'unresolved'
  groups.setdefault(f'{a}+{b}',Counter())[reason]+=1
  records.append(row+[reason])
 summary={k:{'basic_count':sum(v.values()),'inherited_excluded':v['inherited'],
              'new_unit_excluded':v['new_unit'],'new_norm3_excluded':v['new_odd_norm3'],
              'not_excluded_by_combined_rules':v['unresolved']} for k,v in groups.items()}
 assert summary=={'5+5':{'basic_count':323,'inherited_excluded':264,'new_unit_excluded':0,'new_norm3_excluded':2,'not_excluded_by_combined_rules':57},
                 '5+6':{'basic_count':46,'inherited_excluded':42,'new_unit_excluded':0,'new_norm3_excluded':1,'not_excluded_by_combined_rules':3}}
 result={'verified':True,'scope':'Complete two-high-factor basic layer; the three extra exclusions are norm-three odd-multiplicity families',
  'schema':old['schema']+['current_reason'],'summary':summary,'records':records,
  'inherited_files_sha256':{s:hashlib.sha256((PRIOR/s).read_bytes()).hexdigest() for s in ['small-factor-library.json','frontier.py','verify_unit.py']}}
 (HERE/'high-frontier-update.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
 return {k:v for k,v in result.items() if k not in ['records','schema']}

def main(with_derivative=False):
 if not __debug__:raise RuntimeError("Do not use Python -O: exact checks require assertions")
 start=time.monotonic();ar=arithmetic_check();co=controls_check();n2=norm2_check();low=low_check();hi=high_check()
 prime_cases=co['prime_rank'].pop('cases')
 co['prime_rank']['case_sha256']=hashlib.sha256(json.dumps(prime_cases,separators=(',',':')).encode()).hexdigest()
 derivative=None
 if with_derivative:
  from generate_low import run
  derivative=run()
 (HERE/'norm2-submodel.json').write_text(json.dumps(n2,indent=2)+'\n')
 n2_summary={k:v for k,v in n2.items() if k not in ['ambient_coordinates_times2','three_matchings']}
 status={'basic_domain':{'degree':18,'monic_integer':True,'all_roots_real':True,'trace':1,'square_trace':21},
  'scope':'Complete structural cover inherited from the global degree>4 bound. Numbers below are polynomial subdomains, not realizable Seidel matrices.',
  'layers':[{'label':'all_factors_degree_at_most_four','complete_basic_count':44475,'new_unit_rule_excluded':9965,
             'odd_norm3_rule_excluded':2687,'not_excluded_by_these_two_rules':31823,
             'other_prior_filters_not_merged':True,'state':'complete basic count restored; not fully excluded or realized'},
            *[{'label':'single_high_factor','degree':d,'state':'unresolved; current theorems apply under cofactor hypotheses','complete_count':None} for d in range(5,11)],
            {'label':'single_high_factor','degree':11,'form':'t^7 R','trace_R':1,'square_trace_R':21,'abs_constant_options':[2],
             'abs_R1_times_Rminus1':[1,3,4,5],'complete_count':None,'state':'norm-three boundary completely excluded; norm-two boundary unresolved'},
            *[{'label':'two_high_factors','degrees':list(map(int,k.split('+'))),**v,'state':'complete basic layer; remaining candidates unresolved'} for k,v in hi['summary'].items()]],
   'task_status':{'58':'active: general existence','59_optimization':'pending','integer_ten_cleanup':'not default mainline'},
   'no_complete_58_construction_or_nonexistence':True}
 (HERE/'frontier-status.json').write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n')
 result={'verified':True,'baseline_commit':'d148a4e2d1e252a437555285bccd9ec12c9b1368',
  'scope':'Two universal necessary cofactor theorems, updated global layers, and an unresolved norm-two projection submodel; not general 58 nonexistence',
  'arithmetic':ar,'independent_controls':co,'norm2_submodel':n2_summary,'low_degree_layer':low,'two_high_layer':hi,
  'optional_derivative_audit':derivative,'python':sys.version.split()[0],'seconds':time.monotonic()-start}
 source_names=['arithmetic.py','verify.py','controls.py','norm2_control.py','low_exact.py','low_frontier.py','generate_low.py','replay.py']
 result['source_sha256']={s:hashlib.sha256((HERE/s).read_bytes()).hexdigest() for s in source_names}
 (HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({k:v for k,v in result.items() if k not in ['arithmetic','low_degree_layer','source_sha256','optional_derivative_audit']},ensure_ascii=False,indent=2))
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--with-derivative-audit',action='store_true');a=p.parse_args();main(a.with_derivative_audit)
