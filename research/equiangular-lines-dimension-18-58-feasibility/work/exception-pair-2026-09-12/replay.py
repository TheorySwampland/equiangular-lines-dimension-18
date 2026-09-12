"""Rebuild the exact certificate, optionally with an independent audit."""
from pathlib import Path
import argparse, hashlib, json, platform, time
import verify
HERE=Path(__file__).resolve().parent

def run(with_audit=False, export=False):
    start=time.monotonic()
    out={'verified_finite_checks': True, 'finite': verify.run(),
         'status_58':'active', 'status_59_optimization':'pending',
         'general_58_decided':False}
    if with_audit:
        import audit
        out['independent_audit']=audit.run()
    else:
        out['independent_audit']={'executed_this_run':False}
    if export:
        _, raw=verify.read_certificate()
        (HERE/'certificate.json').write_bytes(raw)
    out['source_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(HERE.iterdir()) if p.suffix=='.py' or p.name in ('proof.md','certificate.json.zlib.b64')}
    out['python']=platform.python_version();out['seconds']=time.monotonic()-start
    (HERE/'verification-summary.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    return out

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--audit', action='store_true')
    parser.add_argument('--export-certificate', action='store_true')
    args=parser.parse_args()
    print(json.dumps(run(args.audit,args.export_certificate),ensure_ascii=False,indent=2))
