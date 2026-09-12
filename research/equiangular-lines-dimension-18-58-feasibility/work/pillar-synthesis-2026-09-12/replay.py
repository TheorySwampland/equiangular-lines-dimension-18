"""Default exact replay; --audit additionally runs two independent SymPy audits."""
from pathlib import Path
import argparse,hashlib,json,time,sys
import verify
import seven_check
HERE=Path(__file__).resolve().parent

def run(audit=False):
 start=time.monotonic()
 expected={
  '../five-clique-2026-09-12/model.py':'c8fa296f57493750ffcebb8871121b235c887a9b',
  '../route-review-2026-09-12/construction.py':'b36e6a7cf4a620e6afe0b4d9558d8facb506da59',
  '../route-review-2026-09-12/exact.py':'6c0bfd88aa517947972d5dec03f4c912be76cf91'}
 for name,sha in expected.items():
  raw=(HERE/name).read_bytes()
  assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==sha,(name,'changed frozen dependency')
 result={'verified':True,'mathematics':verify.run(),'finite_model':seven_check.run(),
         'inherited_source_blobs':expected,'independent_audit_executed':audit}
 if audit:
  sys.path.insert(0,str(HERE))
  import audit as audit_module
  import seven_audit
  result['independent_arithmetic']=audit_module.run()
  result['independent_seven_coefficients']=seven_audit.run()
 result['seconds']=time.monotonic()-start
 result['source_sha256']={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(HERE.glob('*.py'))}
 (HERE/'replay-summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 return result
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--audit',action='store_true');args=parser.parse_args()
 result=run(args.audit)
 print(json.dumps({'verified':result['verified'],'independent_audit_executed':args.audit,'seconds':result['seconds'],
    'scope':'New finite checks and defined seven-point witness; no general 58-line proof.'},indent=2))
