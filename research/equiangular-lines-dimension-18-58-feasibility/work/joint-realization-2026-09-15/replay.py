"""Root-to-certificate replay of the fixed experiment. No inherited deck file.

The selected 240 parent coefficient vectors are the explicit input domain.
All deletion decks, norm supports, residue fields, cuts and certificates are
recomputed. OPEN statuses are retained. Historical full-spectrum generation
and the other geometric branches are NOT rerun by this command.
"""
from pathlib import Path
import os,sys,subprocess,json,time,hashlib
from collections import Counter
HERE=Path(__file__).resolve().parent

def run():
    st=time.monotonic();env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'}
    stages=[['build_source.py'],['local_screen.py','--out','run-linear'],['audit_linear.py'],['extension_screen.py'],['mixed_frame.py'],['audit_joint.py'],['replay_decks.py'],['controls.py'],['example.py']]
    for args in stages:
        print('STAGE',args[0],flush=True)
        subprocess.run([sys.executable,*args],cwd=HERE,env=env,check=True)
    read=lambda p:json.loads((HERE/p).read_text())
    l=read('run-linear/summary.json');e=read('run-extension/summary.json');m=read('run-mixed/summary.json');full=read('run-mixed/result.json')
    excluded=sorted(set(l['excluded_ids'])|set(e['excluded_ids'])|set(m['excluded_ids']))
    parents=read('input/parents.json');remaining=[r['id'] for r in parents if r['id'] not in set(excluded)]
    if set(l['excluded_ids'])&set(m['excluded_ids']):raise ValueError('Unexpected double count')
    ans={'baseline':'b6a6ac9876d9878b8aad7663f65010ca17e209c9','scope':'fixed 240 remaining parents from the earlier complete <=6 distinct eigenvalue pilot','selected':len(parents),'linear_residue':l['summary'],'linear_excluded_ids':l['excluded_ids'],'higher_residue':e,'mixed_operator':m,'combined_excluded_ids':excluded,'combined_excluded':len(excluded),'remaining_ids':remaining,'remaining':len(remaining),'previous_twelve_parent_probe_ids':[81,301,511],'net_beyond_previous_probe':len(set(excluded)-{81,301,511}),'remaining_parents_with_exact_PSD_relaxation_witness':sum(not r['parent_excluded'] and any(b['state']=='PSD_RELAXATION_WITNESS' for b in r['branches']) for r in full['records']),'fresh_source':read('run-source/summary.json'),'fresh_deck_recheck':{k:v for k,v in read('fresh-decks.json').items() if k!='records'},'joint_independent_audit':read('joint-audit.json'),'controls':read('controls.json'),'short_example':read('example-verification.json'),'all_58_resolved':False,'actual_58_Gram_found':False,'global_geometric_root_exclusions':0,'full_basic_catalog_regenerated':False,'historical_sieve_union_merged':False,'59_optimization':'pending','seconds':time.monotonic()-st,'source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(HERE.glob('*.py'))}}
    (HERE/'experiment-summary.json').write_text(json.dumps(ans,indent=2)+'\n')
    print('EXPERIMENT_RESULT',len(excluded),len(remaining),'seconds',ans['seconds'],flush=True)
    return ans
if __name__=='__main__':run()
