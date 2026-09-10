"""Offline exact replay. It does not run a numerical optimizer or an MILP."""
from pathlib import Path
import hashlib,json,sys,time
import numpy,scipy,sympy
from condition_exact import check
from integer_arithmetic_audit import audit as integer_audit
from verify_new_controls import main as controls
from mixed_tensor4 import exact_check as mixed_check
from triangle_localizing import check as localization_check
HERE=Path(__file__).resolve().parent

def main():
 started=time.monotonic();old=HERE.parent/'route-reset-2026-09-10'
 audit=json.loads((old/'publication_audit.json').read_text())
 for item in audit['files']:
  assert hashlib.sha256((old/item['path']).read_bytes()).hexdigest()==item['sha256'],item['path']
 current=check(HERE/'final-witness.json');assert current['total_psd_blocks']==139
 prior_mixed=mixed_check(HERE/'witness-T18214.json');assert not prior_mixed['passes']
 prior_localization=localization_check(HERE/'mixed-witness-T18214.json');assert not prior_localization['passed']
 result={'verified':True,'integer_arithmetic':integer_audit(),'base_commit':'75bac2af05c3e632632ab0245ffd1b0fa8c5d2e6','baseline_hashes_checked':8,'final_witness':current,'strict_strengthening_examples':{'fourth_mixed_tensor_rejects_earlier_fixed_T_witness':prior_mixed['detail'],'triangle_localization_rejects_intermediate_witness':prior_localization},'independent_controls':controls(),'environment':{'python':sys.version.split()[0],'numpy':numpy.__version__,'scipy':scipy.__version__,'sympy':sympy.__version__},'seconds':time.monotonic()-started}
 (HERE/'verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));return result
if __name__=='__main__':main()
