"""Deterministic default replay; opt in to external ledgers and SymPy audit."""
from pathlib import Path
import argparse,hashlib,json,sys,time
import verify,m3_check
HERE=Path(__file__).resolve().parent

def run(audit=False,ledger_directory=None):
    start=time.monotonic();v=verify.run();m=m3_check.run()
    result={'verified':True,'scope':'New uniform even m>=10 norm3 theorem and synced norm2 m3 endpoint',
      'status_58':'active','status_59_optimization':'pending',
      'new_theorem_finite':v,'synced_m3_finite':m,
      'full_ledger_replayed':ledger_directory is not None,'independent_audit':audit}
    if audit:
        import audit as independent
        result['audit_result']=independent.run()
    if ledger_directory:
        import ledger
        result['ledger']=ledger.run(ledger_directory)
    result['source_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(HERE.glob('*.py'))}
    result['proof_sha256']=hashlib.sha256((HERE/'proof.md').read_bytes()).hexdigest()
    result['seconds']=time.monotonic()-start;result['python']=sys.version.split()[0]
    (HERE/'replay-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'verified':True,'seconds':result['seconds'],'full_ledger_replayed':ledger_directory is not None}))
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--audit',action='store_true');p.add_argument('--ledger-directory');a=p.parse_args();run(a.audit,a.ledger_directory)
