"""Run the complete-spectrum generator, projection sieve and exact terminal.
Supplying --catalog skips spectrum generation explicitly; it is not a second
proof of the input table's completeness. All subsequent arithmetic is replayed.
"""
from pathlib import Path
import argparse,gzip,hashlib,json,os,subprocess,sys,time
from projection_sieve import run as sieve,CATALOG_SHA
from unit_terminal import run as terminal
from audit_sieve import run as audit_sieve
from audit_unit_terminal import run as audit_terminal
from rejection_controls import run as rejection_tests
HERE=Path(__file__).resolve().parent

def run(out,catalog=None):
    if not __debug__:raise RuntimeError("Assertions must remain enabled")
    out=Path(out).resolve()
    if out.exists() and any(out.iterdir()):raise ValueError('Use a fresh output directory')
    out.mkdir(parents=True,exist_ok=True);start=time.monotonic()
    sources={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.glob('*.py')}
    if catalog is None:
        cover=HERE.parent/'exception-cover-2026-09-14'
        env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
        subprocess.run(['uv','run','--no-project','python',str(cover/'replay.py'),'--out',str(out/'spectrum')],check=True,cwd=cover,env=env)
        catalog=out/'spectrum/assembly/polynomials.json.gz';cover_record=json.loads((out/'spectrum/verification.json').read_text())
    else:catalog=Path(catalog).resolve();cover_record={'complete_generation_replayed':False,'input_mode':'supplied frozen catalog'}
    raw=gzip.decompress(catalog.read_bytes())
    if hashlib.sha256(raw).hexdigest()!=CATALOG_SHA:raise ValueError('Wrong basic catalog bytes')
    a=sieve(catalog,out/'sieve',32)
    terminal(out/'unit-terminal')
    b=audit_terminal(out/'unit-terminal/certificate.json',out/'unit-terminal/independent-audit.json')
    c=audit_sieve(catalog,out/'sieve',out/'audit')
    assert a['excluded']==247533 and a['remaining']==216672
    assert c['combined_rejected']==248615 and c['remaining']==215590
    corrupt=rejection_tests(catalog,out/'sieve')
    after={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.glob('*.py')}
    if after!=sources:raise ValueError('Mathematical source changed during replay')
    ans={'baseline':'67f3db08ceb0ba8b0ff4d672a8a8d25ec4c5234a','complete_spectrum':cover_record,'projection_sieve':a,'unit_terminal_independent':b,'sieve_independent':c,'source_sha256':sources,'rejection_controls':corrupt,'general_58_problem_decided':False,'seconds':time.monotonic()-start}
    (out/'verification.json').write_text(json.dumps(ans,indent=2)+'\n');print('JOINT REPLAY PASS',c['remaining'],ans['seconds'],flush=True);return ans
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--catalog',type=Path);a=p.parse_args();run(a.out,a.catalog)
