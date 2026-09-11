"""Self-contained exact audit of the complete ID20 parent-spectrum exclusion."""
from pathlib import Path
import hashlib,json,sys,time
from verify_foundation import run as foundation
from verify_frame_parity import run as parity
P=Path(__file__).resolve().parent


def run():
    if not __debug__:raise RuntimeError('Do not disable assertions')
    start=time.monotonic();a=foundation();b=parity()
    assert a['verified'] and b['verified']
    assert a['U_scale']==b['frame_scalar']==72 and a['U_rank']==3
    assert a['C_plus_D']==43 and a['C_plus_D']%2==1
    out={'verified':True,'base_commit':'f4a495c0590db436a030cb9417c9881ec4e6e8d0',
         'task_status':{'58':'active','59_optimization':'pending'},
         'new_whole_parent_exclusion':{'legacy_id':20,'spectrum':a['parent_spectrum'],
                                      'all_k_from_1_through_15_covered':True,
                                      'all_core_topologies_covered_without_enumeration':True},
         'proof_dependency':'proof.md; complete arithmetic checked here, not a proof-assistant certification',
         'prior_24_integer_parent_count':'Inherited from separately replayed earlier stage; not a count of general spectra',
         'updated_integer_parent_count':23,'general_58_existence':'unresolved',
         'foundation':a,'frame_parity':b,
         'not_used':['previous axis theorem','cycle label enumeration','full 28-parent input in this replay',
                     '59 nonexistence proof','floating-point solver'],
         'source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(P.glob('*.py'))},
         'python':sys.version.split()[0],'elapsed_seconds':time.monotonic()-start}
    (P/'verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(out,ensure_ascii=False,indent=2));return out

if __name__=='__main__':run()
