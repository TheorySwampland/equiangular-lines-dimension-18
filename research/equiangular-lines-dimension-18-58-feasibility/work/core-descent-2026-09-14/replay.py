"""Fresh theorem derivation and audit. Optional whole-table application uses
an explicit pinned upstream table; its generator is not silently marked rerun.
"""
from pathlib import Path
import argparse,json,time,hashlib
import descent,audit,controls,catalogue,frontier
HERE=Path(__file__).resolve().parent

def run(out,cover=None,transport=None,previous=None):
    if (transport is None)!=(previous is None) or (transport is not None and cover is None):raise ValueError('map audit requires cover, transport and previous together')
    out=Path(out)
    if out.exists() and any(out.iterdir()):raise ValueError('use an empty replay directory')
    out.mkdir(parents=True,exist_ok=True);t=time.monotonic()
    data=json.loads((HERE/'templates.json').read_text())
    if [r['id'] for r in data['templates']]!=list(range(6)):raise ValueError('missing or duplicated theorem template')
    p=descent.run(out/'derived.json');a=audit.run(out/'audit.json')
    for x,y in zip(p,a):
        for k in ['id','rank','size','compatible_external_signatures','fixed_exception_indices']:
            if x[k]!=y[k]:raise ValueError(('independent reconstruction mismatch',k))
    result={'verified':True,'baseline_commit':'fba4c6506167267350084fad41c43088161a2f0e','theorem':'Each listed marked template forces a negative five-core with exactly two exceptions in every real cosine-1/5 extension, with no dimension or size bound.','theorem_audit':a,'controls':controls.run(),'whole_cover_applied':cover is not None,'upstream_cover_generator_rerun':False}
    if cover is not None:result['application']=catalogue.run(cover,out/'application')
    if transport is not None:result['frontier']=frontier.run(cover,transport,previous,out/'application'/'excluded-ids.json.gz',out/'frontier.json')
    result['source_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(HERE.iterdir()) if p.suffix in ('.py','.cpp') or p.name=='templates.json'}
    result['seconds']=time.monotonic()-t;(out/'verification.json').write_text(json.dumps(result,indent=2)+'\n');print('PASS',result['whole_cover_applied'],result.get('application',{}).get('matched'),result['seconds'],flush=True)
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--cover',type=Path);p.add_argument('--transport',type=Path);p.add_argument('--previous',type=Path);a=p.parse_args();run(a.out,a.cover,a.transport,a.previous)
