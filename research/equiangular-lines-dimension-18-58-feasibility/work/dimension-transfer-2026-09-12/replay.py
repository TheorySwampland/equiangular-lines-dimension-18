"""Rebuild the finite checks. No network or optimizer is used."""
from pathlib import Path
import argparse,hashlib,json,platform,time
import transfer,capacity
HERE=Path(__file__).resolve().parent

def run(with_audit=False):
    started=time.monotonic()
    result={'verified':True,'baseline_commit':'7b4be1edbe6a419c2ff7d2edd27b8038144fb1f1',
            'scope':'Universal necessary bound and exact conditional completion; general 58 undecided',
            'status_58':'active','status_59_optimization':'pending',
            'transfer':transfer.run(),'capacity':capacity.run()}
    if with_audit:
        import audit
        result['independent_audit']=audit.run()
        assert result['independent_audit']['independently_parametrized_lifts']==72
    else:
        result['independent_audit_executed']=False
    result['seconds']=time.monotonic()-started
    result['python']=platform.python_version()
    result['source_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in sorted(HERE.glob('*.py'))}
    result['inherited_source_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in [transfer.PREVIOUS/'construction.py',transfer.PREVIOUS/'exact.py',transfer.PREVIOUS/'completion.py']}
    (HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    return result
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--audit',action='store_true');args=parser.parse_args()
    print(json.dumps(run(args.audit),ensure_ascii=False,indent=2))
