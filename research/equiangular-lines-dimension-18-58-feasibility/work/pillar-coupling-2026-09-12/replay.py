"""Exact replay; optional audit uses independent arithmetic and a real seed."""
from pathlib import Path
import argparse
import hashlib
import json
import platform
import time
import verify

HERE=Path(__file__).resolve().parent

def run(with_audit=False):
    start=time.monotonic()
    result={'verified_finite_checks':True,'finite':verify.run(),
            'general_58_decided':False,'status_58':'active','status_59_optimization':'pending'}
    if with_audit:
        import audit
        result['independent_audit']=audit.run()
    else:
        result['independent_audit']={'executed_this_run':False}
    result['source_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                            for p in sorted(HERE.glob('*.py'))}
    result['python']=platform.python_version();result['seconds']=time.monotonic()-start
    (HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--audit',action='store_true');a=p.parse_args()
    print(json.dumps(run(a.audit),ensure_ascii=False,indent=2))
