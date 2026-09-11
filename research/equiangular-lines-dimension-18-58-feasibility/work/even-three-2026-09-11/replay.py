"""Replay finite even-three checks and reconcile the complete two-high frontier.

All numerical exploration is excluded. --audit adds an independent SymPy check.
"""
from pathlib import Path
import sys,json,hashlib,time,subprocess,argparse
from collections import Counter
import verify
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'prime-cofactor-2026-09-11'))
import frontier_update

def main(audit=False):
    start=time.monotonic();check=verify.run()
    prior=frontier_update.run(write=False)
    counts=Counter();remaining=[];codes=[];remote_remaining=0
    for rec in prior['records']:
        m=rec['zero_multiplicity'];c=rec['nonzero_cofactor_constant']
        old=rec['old_code']!=0
        remote=old or (abs(c)==1 and m>=1 and (m,c)!=(2,-1)) or (abs(c)==3 and m%2 and m>1)
        remote_remaining+=not remote
        prime=rec['status']!='unresolved'
        new=(m==8 and abs(c)==3)
        label='prior' if prime or remote else 'new_even_three' if new else 'unresolved'
        counts[label]+=1;codes.append(label)
        if label=='unresolved':remaining.append(rec)
    assert remote_remaining==60
    assert dict(counts)=={'prior':314,'new_even_three':21,'unresolved':34}
    assert all(r['degrees']==[5,5] for r in remaining)
    hist=Counter((r['zero_multiplicity'],r['nonzero_cofactor_constant']) for r in remaining)
    assert hist=={(8,-2):22,(8,2):10,(8,-4):1,(8,-5):1}
    front={'verified':True,'scope':'Complete inherited 369-polynomial two-high-factor basic layer; NOT general 58 candidates',
        'basic_count':369,'remote_small_norm_remaining_before_merge':60,
        'prior_prime_remaining':55,'new_uniform_exclusions':21,'remaining_count':34,
        'remaining_cofactor_histogram':[[m,c,n] for (m,c),n in sorted(hist.items())],
        'records_order':'lexicographic polynomial order of prime frontier_update.validate_records',
        'codes':codes,'remaining_records':remaining}
    (HERE/'frontier-update.json').write_text(json.dumps(front,ensure_ascii=False,separators=(',',':'))+'\n')
    check.update({'baseline_commit':'1c2068d25bf75acd78ea56a6a2c88f3abb1f6c81',
        'inherited_prime_replay_verified':prior['verified'],'frontier_summary':{k:v for k,v in front.items() if k not in ('codes','remaining_records')},
        'task_status':{'58':'active: global realization','59_optimization':'pending'},
        'python':sys.version.split()[0],'seconds':time.monotonic()-start,
        'source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.iterdir() if p.suffix in ('.py','.md')}})
    (HERE/'verification.json').write_text(json.dumps(check,ensure_ascii=False,separators=(',',':'))+'\n')
    if audit:subprocess.run([sys.executable,str(HERE/'audit.py')],check=True)
    print(json.dumps({k:v for k,v in check.items() if k not in ('pair_tables','source_sha256')},ensure_ascii=False,indent=2))
    return check
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--audit',action='store_true');a=p.parse_args();main(a.audit)
