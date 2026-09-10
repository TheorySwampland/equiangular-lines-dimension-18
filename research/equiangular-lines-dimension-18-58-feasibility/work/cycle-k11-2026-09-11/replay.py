"""Rebuild discovery artifacts and independently verify all k=11 branches.

All computation is local. Intermediate JSON files are regenerated; they are
not required inputs from a previous session. Do not run concurrent writers.
"""
from pathlib import Path
import json,os,subprocess,sys,time,hashlib
P=Path(__file__).resolve().parent

def run(script,env=None,cwd=P):
 e=os.environ.copy();e['OPENBLAS_NUM_THREADS']='1';e['OMP_NUM_THREADS']='1'
 if env:e.update(env)
 subprocess.run([sys.executable,str(cwd/script)],cwd=cwd,env=e,check=True)

def main():
 if not __debug__:raise RuntimeError('Assertions must remain enabled')
 start=time.monotonic()
 # Keep the old research folder read-only: recover its foundation in this folder.
 import importlib.util
 old=P.parent/'cycle-extension-2026-09-11'/'verify_foundation.py'
 spec=importlib.util.spec_from_file_location('k11_fixed_parent_foundation',old);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);mod.P=P;mod.run()
 for name in ('probe_boundary.py','probe_axes.py','probe_geometry.py','probe_external.py','placement_filter.py'):
  run(name)
 for group in ('0','1','2','3','final'):run('verify_k11.py',{'K11_GROUP':group})
 from kron_short_certificate import run as short
 check=short();(P/'kron-verification.json').write_text(json.dumps(check,indent=2)+'\n')
 final=json.loads((P/'verification.json').read_text())
 assert final['verified'] and final['external_survivors']==0
 final['whole_k11_excluded']=True;final['remaining_k']=[1,3,5,7,9];final['whole_parent_excluded']=False
 final['kron_short']=check;final['task_status']={'58':'active','59_optimization':'pending'}
 final['source_sha256']={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in P.glob('*.py')}
 final['complete_replay_seconds']=time.monotonic()-start
 (P/'replay-result.json').write_text(json.dumps(final,indent=2)+'\n')
 print('Verified all k=11 core branches; the parent and general 58 problem remain unresolved.')
if __name__=='__main__':main()
