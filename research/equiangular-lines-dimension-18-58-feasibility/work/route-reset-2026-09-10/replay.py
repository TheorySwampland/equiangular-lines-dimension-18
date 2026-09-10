"""Replay saved exact pseudo-moment certificates without optimization or network."""
import json, tempfile, time, sys, hashlib
from pathlib import Path
from fractions import Fraction as F
import numpy, scipy, sympy
from local_moment_probe import classes
from verify_local_moment_witness import verify
from global_triangle_probe import check as triangle_check
from global_tensor_probe import exact_check as tensor2_check
from global_harmonic4_probe import exact_check as tensor4_check
from independent_control import run as controls

HERE=Path(__file__).resolve().parent

def main():
    started=time.monotonic();raw=(HERE/'witnesses.json').read_bytes();data=json.loads(raw)
    cs={m:classes(m) for m in range(1,8)};results={}
    for label,js in data.items():
        assert js['class_representatives']=={str(m):c['reps'] for m,c in cs.items()}
        vals={int(m):list(map(F,v)) for m,v in js['relative_densities'].items()}
        local=verify(cs,vals,js['N'],js['dimension'],js['harmonic_degree'])
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/'witness.json';p.write_text(json.dumps(js))
            t=triangle_check(p);h2=tensor2_check(p);h4=tensor4_check(p)
        assert local['verified']
        if label=='local':assert not t['passes_global_triangle_variance'] and not h2['passes']
        if label=='joint2':assert t['passes_global_triangle_variance'] and h2['passes'] and not h4['passes']
        if label=='joint4':assert t['passes_global_triangle_variance'] and h2['passes'] and h4['passes']
        results[label]={'local_verified':local['verified'],'local_psd_blocks':local['psd_blocks'],
          'population_groups':local['population_groups'],'integer_inequalities_checked':local['integer_inequalities_checked'],
          'triangle_mean':t['mean_fraction_positive_triangles'],'triangle_variance':t['variance'],
          'triangle_covariance_psd':t['passes_global_triangle_variance'],
          'global_harmonic2_psd':h2['passes'],'global_harmonic2_ldl':h2['detail'],
          'global_harmonic4_psd':h4['passes'],'global_harmonic4_ldl':h4['detail']}
    bound=[T for T in range(32510) if (12*T-218573)**2<=65**3]
    assert bound==list(range(18171,18259))
    result={'verified':True,'scope':'Specified finite relaxations only, not actual line configurations or a 59-line nonexistence proof',
      'input_sha256':hashlib.sha256(raw).hexdigest(),'class_counts':{m:len(c['reps']) for m,c in cs.items()},
      'witnesses':results,'triangle_count_outer_range':{'min':bound[0],'max':bound[-1],'count':len(bound),'all_tested':False},
      'independent_controls':controls(),'environment':{'python':sys.version.split()[0],'numpy':numpy.__version__,'scipy':scipy.__version__,'sympy':sympy.__version__},'seconds':time.monotonic()-started}
    (HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__': main()
