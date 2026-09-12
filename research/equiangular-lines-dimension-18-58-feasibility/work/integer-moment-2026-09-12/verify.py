"""Exact verifier: strengthened orbit-count cuts and all residual harmonics.

The finite-domain and harmonic implementation is frozen from the preceding
exchange-barrier stage (see provenance). No optimizer or floating point is
used in this verifier. Witness feasibility is NOT line-system existence.
"""
from pathlib import Path
from fractions import Fraction as F
import argparse,hashlib,json,time
import exact_model as E
import count_check as C
import localizer_check as L
import harmonic_check as HARM
import product_check as PROD
import mixture_check as MIX
H=Path(__file__).resolve().parent

def run():
 start=time.monotonic();witness_bytes=(H/'witness.json').read_bytes();w=json.loads(witness_bytes);p,q=E.load_probabilities(w)
 raw,allowed=E.domain();print('domain',len(raw),len(allowed),flush=True)
 structure=E.structural_check(p,q,allowed);assert structure['negative_triangle_bound_passed']
 localizers=L.check(p,q);zero=L.zero_exclusion();counts=C.run();print('all integral-weight cuts verified',counts['infinite']['up_to_sign'],flush=True)
 checks=HARM.all_finite(p,q,39);print('40 finite degrees verified in exact character blocks',flush=True)
 products=PROD.check(p,q);mixture=MIX.check(p,q,json.loads((H/'count-mixture.json').read_text()))
 tail=E.tail_check(p,q,40,F(1,100000));print('infinite harmonic tail verified',flush=True)
 res={'verified':True,'scope':'Exact feasible NECESSARY-data model; not 49 actual residual vectors or general 58 existence.',
      'point_types':len(p),'allowed_pair_events':len(allowed),'structural':structure,
      'zero_residual_exclusion':zero,'localized_count_checks':localizers,'integer_count_checks':counts,'finite_harmonics':checks,'count_products':products,'coarse_integer_count_mixture':mixture,'tail':tail,
      'witness_sha256':hashlib.sha256(witness_bytes).hexdigest(),
      'source_sha256':{f:hashlib.sha256((H/f).read_bytes()).hexdigest() for f in ['verify.py','count_check.py','exact_model.py','lattice-transform.json','localizer_check.py','product_check.py','mixture_check.py','harmonic_check.py','count-mixture.json']},
      'general_58_decided':False,'new_complete_spectra_excluded':0,'seconds':time.monotonic()-start}
 assert (H/'witness.json').read_bytes()==witness_bytes, 'Witness changed during verification'
 (H/'verification.json').write_text(json.dumps(res,indent=2)+'\n');return res
if __name__=='__main__':run()
