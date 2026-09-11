"""Exact replay of small-prime cofactor obstructions and global coverage.

Default: Python standard library only; no optimizer, floating root or network.
--with-prior regenerates the preceding factor library using its two independent
implementations (requires the prior dependencies and a C++ compiler).
--audit invokes the independent SymPy finite-arithmetic audit afterwards.
"""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time
import root_height,verify_prime,controls,frontier_update

HERE=Path(__file__).resolve().parent


def main(with_prior=False,audit=False):
    if not __debug__:raise RuntimeError('Assertions are required; do not use -O')
    begin=time.monotonic();prior=None
    if with_prior:
        start=time.monotonic()
        cp=subprocess.run([sys.executable,'replay.py','--with-cpp'],cwd=frontier_update.PRIOR,
                          capture_output=True,text=True,check=True)
        (HERE/'prior-replay.log').write_text(cp.stdout+cp.stderr)
        js=json.loads((frontier_update.PRIOR/'verification.json').read_text())
        assert js['verified']
        prior={'verified':True,'seconds':time.monotonic()-start,'scope':'Complete preceding factor enumeration, auxiliary certificate and unit-cofactor finite checks rerun'}
    table=root_height.height_table();ambient=root_height.ambient_E7_control()
    prime=verify_prime.run();control=controls.run();frontier=frontier_update.run()
    # Freeze numerical root tables separately from the short report.
    (HERE/'root-table.json').write_text(json.dumps({'table':table,'ambient_control':ambient},ensure_ascii=False,indent=2)+'\n')
    sources=[p.name for p in HERE.glob('*.py')]+['proof.md']
    out={'verified':True,'baseline_commit':frontier_update.BASELINE,
         'task_status':{'58':'active: global realization coverage','59_optimization':'pending'},
         'new_family_exclusions':prime['proved_pairs'],
         'global_theorem':{'high_factor_threshold_exclusive':4,'total_degree_counting_multiplicity_at_most':10,
            'whole_layers_excluded':['one irreducible degree-11 factor','degree-5 and degree-6 factors together'],
            'applies_to':'Seidel-realizable 58-line spectra, not the entire basic moment domain'},
         'root_data':{'diagrams':len(table['irreducible_diagrams']),
                      'roots_generated_across_diagrams':sum(a['root_count'] for a in table['irreducible_diagrams']),
                      'allowed_fundamental_weights':len(table['weights']),
                      'effective_active_component_multisets':len(table['active_component_multisets']),
                      'maximum_height_one_count_outside_E7':table['non_E7_maximum'],
                      'ambient_E7_control':ambient},
         'prime_arithmetic':prime,'actual_matrix_controls':control,
         'frontier':{k:v for k,v in frontier.items() if k!='records'},
         'prior_full_replay':prior,
         'source_sha256':{s:hashlib.sha256((HERE/s).read_bytes()).hexdigest() for s in sorted(sources)},
         'python':sys.version.split()[0],'seconds':time.monotonic()-begin,
         'scope':'Uniform small-cofactor obstructions and complete high-degree-11 realization exclusion; not a complete 58 nonexistence proof'}
    (HERE/'verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    if audit:subprocess.run([sys.executable,'independent_audit.py'],cwd=HERE,check=True)
    print(json.dumps({k:v for k,v in out.items() if k not in ('prime_arithmetic','actual_matrix_controls','source_sha256')},ensure_ascii=False,indent=2))
    return out

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--with-prior',action='store_true');parser.add_argument('--audit',action='store_true');a=parser.parse_args();main(a.with_prior,a.audit)
