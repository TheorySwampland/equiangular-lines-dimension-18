"""Replay the new certificate; optionally audit and recheck inherited stages."""
from pathlib import Path
import argparse
import hashlib
import json
import platform
import subprocess
import sys
import time
import verify

HERE=Path(__file__).resolve().parent


def run(with_audit=False,with_dependencies=False):
    start=time.monotonic()
    out={'verified_finite_checks':True,'finite':verify.run(),
         'general_58_decided':False,'status_58':'active','status_59_optimization':'pending'}
    if with_audit:
        import audit
        out['independent_audit']=audit.run()
    else:
        out['independent_audit']={'executed_this_run':False}
    if with_dependencies:
        out['inherited_replay']={}
        for name in ('five-clique-2026-09-12','pillar-coupling-2026-09-12'):
            script=HERE.parent/name/'replay.py'
            if not script.exists():
                raise FileNotFoundError('Missing explicitly requested dependency: '+str(script))
            cmd=[sys.executable,str(script)] + (['--audit'] if with_audit else [])
            raw=subprocess.run(cmd,cwd=script.parent,check=True,text=True,capture_output=True).stdout
            result=json.loads(raw)
            assert result.get('verified',result.get('verified_finite_checks',False))
            out['inherited_replay'][name]={'executed_this_run':True,'summary':result}
    else:
        out['inherited_replay']={'executed_this_run':False}
    out['source_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(HERE.iterdir()) if p.suffix=='.py' or p.name in ('proof.md','scalar-controls.json')}
    out['python']=platform.python_version();out['seconds']=time.monotonic()-start
    (HERE/'verification-summary.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,default=str)+'\n')
    return out


if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--audit',action='store_true');a.add_argument('--with-dependencies',action='store_true')
    args=a.parse_args()
    print(json.dumps(run(args.audit,args.with_dependencies),ensure_ascii=False,indent=2,default=str))
