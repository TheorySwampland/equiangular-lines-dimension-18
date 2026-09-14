"""Reject incomplete, duplicated, or mismatched task records; audit all slices.
These checks supplement, and never replace, the complete from-root replay.
"""
from pathlib import Path
import json,time,argparse
from replay import validate_results
from assemble import digest_rows


def run(directory,out):
    start=time.monotonic();directory=Path(directory);plan=json.loads((directory/'plan.json').read_text());keys=list(map(tuple,plan['keys']));jobs=plan['jobs'];results=json.loads((directory/'job-results.json').read_text());rows=validate_results(keys,jobs,results);tests=[]
    def reject(label,r,kk=keys):
        try:validate_results(kk,jobs,r)
        except (ValueError,AssertionError):tests.append(label);return
        raise AssertionError('Accepted damaged state: '+label)
    reject('missing task',results[:-1]);reject('duplicate task',[results[0]]+results[1:-1]+[results[0]])
    for field,val in [('domain',[0,123,456]),('complete',False),('open',[[1]]),('raw_open',[[1]])]:
        bad=list(results);bad[0]=dict(bad[0]);bad[0][field]=val;reject('damaged '+field,bad)
    i=next(i for i,r in enumerate(results) if r['polynomials']);bad=list(results);bad[i]=dict(bad[i]);bad[i]['polynomials']=list(bad[i]['polynomials'])+[bad[i]['polynomials'][0]];reject('duplicate polynomial',bad)
    reject('missing expected header',results,keys+[(99,0,0)])
    slices=0
    for r in results:
        job=jobs[r['job']]
        for p in r['polynomials']:
            if job['prefixes'] is None:continue
            v=[a*(-1)**i for i,a in enumerate(p)] if job['reflection'] else p
            assert any(p[:len(pre)]==pre or v[:len(pre)]==pre for pre in job['prefixes']);slices+=1
    # The generation is complete without the expected hashes; the latter reject
    # a wrong catalog at the acceptance boundary and do not direct the search.
    cert=json.loads((Path(__file__).parent/'certificate.json').read_text())
    expected=cert['residuals'];actual=[{'domain':r['domain'],'count':len(r['polynomials']),'sha256':digest_rows(r['polynomials'])} for r in rows]
    assert actual==expected
    bad=[dict(x) for x in expected];bad[-1]['sha256']='0'*64;assert actual!=bad;tests.append('wrong residual catalog hash')
    result={'task_count':len(results),'rejected_mutations':tests,'slice_membership_checks':slices,'seconds':time.monotonic()-start};Path(out).mkdir(parents=True,exist_ok=True);(Path(out)/'verification.json').write_text(json.dumps(result,indent=2)+'\n');print('ACCEPTANCE PASS',result,flush=True);return result

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('directory',type=Path);a.add_argument('out',type=Path);x=a.parse_args();run(x.directory,x.out)
