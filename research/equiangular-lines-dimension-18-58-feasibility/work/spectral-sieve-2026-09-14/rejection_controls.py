"""Adversarial input controls for the finite verification interface."""
from pathlib import Path
from copy import deepcopy
import gzip,json
import numpy as np
from audit_sieve import check_certificate,catalog_map
from audit_unit_terminal import key

def run(catalog,evidence):
    records=json.loads((Path(evidence)/'profile-certificates.json').read_text())
    source=next(r for r in records if r['excluded'] and any(b['row_type_exclusions'] for b in r['branches']))
    names=[]
    def must_reject(name,fn):
        try:fn()
        except (AssertionError,ValueError):names.append(name);return
        raise AssertionError('Damaged input accepted: '+name)
    r=deepcopy(source);r['excluded']=False
    must_reject('false_feasible_flag',lambda:check_certificate(r))
    r=deepcopy(source);r['bound_numerator_over_82']+=1
    must_reject('changed_energy_bound',lambda:check_certificate(r))
    r=deepcopy(source);r['branches']=r['branches'][:-1]
    must_reject('missing_prime_class',lambda:check_certificate(r))
    r=deepcopy(source);b=next(b for b in r['branches'] if b['row_type_exclusions']);b['row_type_exclusions'][0]['row_sum']+=1
    must_reject('changed_common_row_identity',lambda:check_certificate(r))
    p=json.loads(gzip.decompress(Path(catalog).read_bytes()))[0]
    must_reject('missing_catalog_profile',lambda:catalog_map(np.array([p],np.int64),[]))
    must_reject('invalid_signature_mask',lambda:key([0,2**18,1]))
    return {'rejected_corruptions':names,'count':len(names)}
