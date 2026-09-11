"""Replay the global coverage reduction and noninteger transfer benchmark."""
from pathlib import Path
import json,hashlib,sys,time
import verify_auxiliary,verify_noninteger,controls
HERE=Path(__file__).resolve().parent

def main():
 if not __debug__:raise RuntimeError('Run without -O: assertions form part of this checker.')
 st=time.monotonic();out={'verified':True,'baseline_commit':'05f4387b39a5ec54ef0a42986397a71719569d60','task_status':{'58':'active: global coverage and method transfer','59_optimization':'pending','integer_ten_cleanup':'paused as default mainline'},'auxiliary':verify_auxiliary.run(),'noninteger':verify_noninteger.run(),'controls':controls.run()}
 out.update({'seconds':time.monotonic()-st,'python':sys.version.split()[0],'source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(HERE.glob('*.py'))+[HERE/'auxiliary-certificate.json']},'scope':'A universal high-factor bound and one complete noninteger-parent exclusion; not general 58-line nonexistence. Prior integer exclusions are inherited separately.'})
 (HERE/'verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({k:v for k,v in out.items() if k not in ('auxiliary','noninteger','controls','source_sha256')},ensure_ascii=False,indent=2));print('irrational control matrices:',out['controls']['irrational_spectrum_matrices'])
 return out

if __name__=='__main__':main()
