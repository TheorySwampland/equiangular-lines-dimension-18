"""Combined replay of the seven integer-parent exclusions and compact ledger.

SymPy is needed only by the restored ID27 finite geometry checks. The two new
parent proofs and the restored ID20 proof themselves use standard-library
verifiers. See the written proof files for all general mathematical arguments.
"""
from pathlib import Path
import sys, json, contextlib, io, time
import verify
import baseline
import verify_prior_geometry
HERE=Path(__file__).resolve().parent

def run():
    if not __debug__:raise RuntimeError('Do not use Python -O')
    started=time.monotonic()
    with contextlib.redirect_stdout(io.StringIO()):
        a=verify.run();b=baseline.run();c=verify_prior_geometry.run()
        sys.path.insert(0,str(HERE.parent/'frame-parity-2026-09-11'))
        import replay as old_frame
        d=old_frame.run()
    assert a['verified'] and b['verified'] and c['verified'] and d['verified']
    result={'verified':True,'read_baseline':'bd928f02e4e8047989b14af21ecffdd07e532119',
      'integer_parent_count':28,'new_excluded_ids':[4,18],
      'restored_not_new_excluded_ids':[5,6,12,20,27],
      'all_excluded_ids':b['cumulative_excluded_ids'],'remaining_ids':b['remaining_ids'],
      'remaining_integer_parent_count':21,'new_deletion_boxes':sum(x['box_points'] for x in a['foundations']),
      'odd_Gram_triples':a['dyadic_lattice_lemma']['odd_triples_after_discriminant_filter'],
      'tetrahedron_cross_blocks':90,'old_ID20_all_parameters_covered':True,
      'old_ID27_Gram_boxes':c['case_two_basis_classification']['checked_coefficient_boxes'],
      'source_scope':'Compact exact replay of necessary inputs and finite proof tables. General written lattice/rank arguments remain essential; not a formal proof assistant certificate.',
      'general_58_existence':'unresolved','59_optimization':'pending','seconds':time.monotonic()-started}
    (HERE/'combined-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False,indent=2));return result

if __name__=='__main__':run()
