"""Regenerate the full nine-anchor proof before reading any reference digest."""
from pathlib import Path
import argparse,gzip,json,time,hashlib,sys
import kernel as g
import producer
import clique
import verify

HERE=Path(__file__).resolve().parent

def run(out, audit=True, seconds=900, geometry_limit=10000):
    out=Path(out)
    if out.exists() and any(out.iterdir()):raise ValueError('Use a new empty output directory')
    out.mkdir(parents=True,exist_ok=True);start=time.monotonic()
    K=g.root_gram(9);engine=producer.Engine(geometry_limit,50000,seconds)
    proof=engine.solve(K)
    bundle={'schema':'singleton-completion-v1','dimension':18,'target':58,'minimum_exceptions':4,'requires_minimum_211_exclusion':True,'root':K.tolist(),'proof':proof}
    clique.write_gzip(out/'certificate.json.gz',bundle)
    result={'closed':producer.closed(proof),'global_minimum_four_excluded':producer.closed(proof),'general_58_decided':False,'producer_stats':dict(engine.stats),'producer_seconds':time.monotonic()-start,'certificate_sha256':clique.digest(bundle)}
    (out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    if not result['closed']:raise RuntimeError('OPEN result retained; no exclusion certified')
    if audit:result['independent_audit']=verify.run(out/'certificate.json.gz',out/'audit.json')
    # The saved reference is used only after all calculations and verifications.
    reference=json.loads((HERE/'evidence/reference.json').read_text())
    if clique.digest(bundle)!=reference['certificate_sha256']:raise ValueError('Rebuilt proof differs; inspect before publication')
    result['source_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(HERE.glob('*.py'))}
    result['seconds']=time.monotonic()-start;result['python']=sys.version
    (out/'summary.json').write_text(json.dumps(result,indent=2)+'\n');print('REPLAY PASS',json.dumps(result),flush=True);return result

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--without-audit',action='store_true');ap.add_argument('--seconds',type=float,default=900);a=ap.parse_args()
    run(a.out,not a.without_audit,a.seconds)
