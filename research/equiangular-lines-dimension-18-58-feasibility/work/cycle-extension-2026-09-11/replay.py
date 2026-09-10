"""Replay the complete fixed-spectrum cycle result, without an optimizer.

Does not read the prior stage archive or any full 59/58 spectrum enumeration.
The mathematical axis lemma is in proof-axis.md; all finite coverage used in
proof-large-k.md is independently regenerated here.
"""
from pathlib import Path
import hashlib,json,sys,time
import numpy as np,sympy as sp
from verify_foundation import run as foundation
from verify_cycle_extension import run as cycle
from verify_k11_C14 import run as k11
from verify_rank_gate import run as controls
P=Path(__file__).resolve().parent

def run():
    if not __debug__:raise RuntimeError('Verification requires assertions enabled')
    start=time.monotonic();f=foundation();c=cycle();e=k11();r=controls()
    assert all(x['verified'] for x in (f,c,e,r))
    surviving=[1,3,5,7,9,11]
    topologies=[[14],[10,4],[8,6],[6,4,4]]
    combinations=[{'k':k,'cycles':t} for k in surviving for t in topologies if not(k==11 and t==[14])]
    source={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(P.glob('*.py'))}
    out={'verified':True,'remote_read_baseline':'9dc912adff7c3a8fe365c295a93c00f40662a21a',
      'task_status':{'58':'active','59_optimization':'pending'},'parent_spectrum':{'-5':40,'7':3,'9':1,'11':6,'13':8},
      'scope':'Complete indicated parameter exclusions inside one integer parent; NOT full parent exclusion or general 58 nonexistence',
      'foundation_box_points':f['box_points'],'foundation_types':len(f['complete_deletion_types']),
      'analytic_axis_result':'All D directions are on mutually orthogonal axes; each core cycle has even B and D counts',
      'excluded_k':[2,4,6,8,10,12,13,14,15],'remaining_k':surviving,
      'additional_excluded_case':{'k':11,'core':[14]},'coarse_remaining_parameter_topology_pairs':combinations,
      'k13_energy_cases':len(c['k13_core_count_cases']),'k13_external_A_tests':c['external_test']['tested_A_labels'],
      'k13_required_norm_min':'11/6','k13_actual_norm':'4/3','k15_trace_upper':'17/4','k15_required_trace':'9/2',
      'k11_C14_placement_orbits':e['placement_orbits'],'k11_C14_balanced_labels':e['balanced_word_placement_pairs'],
      'k11_C14_rank_surviving_placements':e['rank_gate_surviving_placements'],'k11_C14_range_survivors':e['range_surviving_labels'],
      'rank_gate_controls':r,'new_whole_parent_exclusions':0,
      'prior_integer_parent_survivors_unchanged':24,'prior_count_scope':'24 comes from the separately replayed previous stage archive; this self-contained checker only recovers the fixed parent above',
      'source_sha256':source,'environment':{'python':sys.version.split()[0],'numpy':np.__version__,'sympy':sp.__version__},
      'elapsed_seconds':time.monotonic()-start}
    (P/'verification.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2));return out
if __name__=='__main__':run()
