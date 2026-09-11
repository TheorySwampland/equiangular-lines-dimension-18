"""Exact replay of the even-two theorem's finite inputs and frontier effect.

Does not call an optimizer. Standard-library by default. General proof and
classical ADE / angle-1/3 upper bound remain explicit written dependencies.
"""
from pathlib import Path
import sys,json,time,hashlib,argparse,subprocess
import verify,controls,low_domain,frontier
HERE=Path(__file__).resolve().parent
BASE='d9e497125b36fc63f6afece56cd1c661a39aa601'

def save(name,data):
    (HERE/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

def main(audit=False,with_prior=False):
    started=time.monotonic();v=verify.run();c=controls.run();low=low_domain.run();front=frontier.run()
    assert low['cofactor_constant_counts']=={-2:1062,2:912}
    assert front['new_exclusions']==32 and front['remaining_count']==2
    save('pair-table.json',v['pair_tables']);save('frontier-update.json',front)
    low_small={k:w for k,w in low.items() if k!='factor_library'};save('low-domain-summary.json',low_small)
    summary={k:w for k,w in v.items() if k not in ('pair_tables','positive_axis_cases')}
    summary['positive_axis_cases_checked']=len(v['positive_axis_cases'])
    out={'verified':True,'baseline_commit':BASE,'task_status':{'58':'active: general realization','59_optimization':'pending'},
         'scope':'Uniform m=8, abs R(0)=2 exclusion; not general 58-line nonexistence',
         'finite_verification':summary,'controls':c,'low_degree_subdomain':low_small,
         'two_high_frontier':{k:w for k,w in front.items() if k!='records'},
         'external_theorem_dependencies':['finite simply-laced root-system ADE classification','N_(1/3)(10)=28 (Lemmens-Seidel)'],
         'not_formalized_in_Lean':True,'python':sys.version.split()[0],
         'source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(HERE.iterdir()) if p.suffix in ('.py','.md')},
         'seconds':time.monotonic()-started}
    save('verification.json',out)
    if audit:subprocess.run([sys.executable,str(HERE/'audit.py')],check=True)
    if with_prior:
        for part in ('high-factor-frontier-2026-09-11','prime-cofactor-2026-09-11','even-three-2026-09-11'):
            path=HERE.parent/part
            subprocess.run([sys.executable,str(path/'replay.py')],cwd=path,check=True)
    print(json.dumps(out,ensure_ascii=False,indent=2));return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--audit',action='store_true');p.add_argument('--with-prior',action='store_true');a=p.parse_args();main(a.audit,a.with_prior)
