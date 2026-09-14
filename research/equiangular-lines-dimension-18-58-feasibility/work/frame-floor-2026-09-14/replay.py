"""Recompute a complete endpoint subdomain and the new exact matrix controls."""
import argparse,json,hashlib,sys,time
from pathlib import Path
import spectrum,geometry,audit
HERE=Path(__file__).resolve().parent

def run(out,table=None):
    out=Path(out)
    if out.exists() and any(out.iterdir()):raise ValueError('Use an empty output directory')
    out.mkdir(parents=True,exist_ok=True);st=time.monotonic()
    endpoints=spectrum.run(out/'endpoints.json')
    result={'baseline':'99b473c1166e21dc3f2292099b4fc9b4735377bb','endpoint':endpoints,'rank_terminal':geometry.rank_terminal(),'normal_quota':geometry.root_normal_control(),'audit':audit.run(endpoints,table),'general_58_decided':False,'minimum_three_roots_closed':False,'source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(HERE.glob('*.py'))},'seconds':time.monotonic()-st,'python':sys.version}
    (out/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print('PASS',json.dumps({'seconds':result['seconds'],'endpoint_nodes':endpoints['stats']['nodes'],'endpoint_leaves':sum(len(r['polynomials']) for r in endpoints['prefixes']),'rank_terminal_pairs':result['rank_terminal']['unique_independent_pair_tests'],'three_exception_roots':'OPEN'}),flush=True)
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--table',type=Path);a=p.parse_args();run(a.out,a.table)
