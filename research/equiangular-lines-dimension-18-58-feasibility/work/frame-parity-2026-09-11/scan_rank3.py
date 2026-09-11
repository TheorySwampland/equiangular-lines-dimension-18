"""Bounded applicability scan on a supplied, separately verified integer stage.

No additional parent exclusion is inferred from this scan. The default proof
replay does not need this external input. Only the standard library is used.
"""
from pathlib import Path
from fractions import Fraction as F
from math import prod,gcd
import argparse,json,hashlib


def evaluate(coefficients,t):
    value=0
    for a in coefficients:value=value*t+a
    return value


def run(stage_dir: Path):
    source=stage_dir/'input/integer_strong.json'; branchfile=stage_dir/'integer-branches.json'
    if not source.is_file() or not branchfile.is_file():
        raise FileNotFoundError('Supply the restored integer-structure-2026-09-11 directory')
    rows=json.loads(source.read_text())['rows'];branches=json.loads(branchfile.read_text())['rows']
    assert len(rows)==len(branches)==28
    result=[];matches=[]
    for row, br in zip(rows,branches):
        assert row['id']==br['id']
        eigen=[-5]+[2*j+3 for j,m in enumerate(row['multiplicities']) if m]
        mul=[40]+[m for m in row['multiplicities'] if m]
        assert sum(mul)==58 and sum(e*m for e,m in zip(eigen,mul))==0
        if len(eigen)!=5:continue
        for lam,multiplicity in zip(eigen,mul):
            if multiplicity!=3:continue
            numerator=abs(prod(lam-other for other in eigen if other!=lam))
            assert numerator%8==0
            scale=numerator//8;t=(lam-11)//2;roots=[(e-11)//2 for e in eigen]
            denominator=2*prod(t-u for u in roots if u!=t)
            rec={'id':row['id'],'spectrum':list(zip(eigen,mul)),'lambda':lam,'scale':scale,'branches':[]}
            for branch in br['branches']:
                if branch['status']!='integer_feasible':continue
                norms={F(scale*evaluate(row['types'][i],t),denominator) for i in branch['allowed']}
                assert all(v.denominator==1 and v>=0 for v in norms)
                rec['branches'].append({'branch':branch['branch'],'distinct_diagonal_values':list(map(str,sorted(norms)))})
                if 1 in norms and norms<={0,1,4,5} and scale%12==0 and gcd(scale,1045)==1:
                    matches.append(row['id'])
            result.append(rec)
    assert len(result)==6 and matches==[20]
    return {'scope':'All six five-distinct-root integer parents with a rank-three eigenspace; diagonal/scalar applicability only, not a realizability or exclusion test',
            'input_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
            'branches_sha256':hashlib.sha256(branchfile.read_bytes()).hexdigest(),
            'rows':result,'direct_norm_and_scalar_match_ids':matches,
            'new_parent_exclusions_from_scan_alone':0,
            'warning':'Even a matching norm set still requires a forced unit, half-D integrality, zero sum of D, and odd C+D'}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--stage-dir',type=Path,required=True)
    ap.add_argument('--output',type=Path,default=Path(__file__).with_name('rank3-transfer-scan.json'))
    args=ap.parse_args();result=run(args.stage_dir)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False,indent=2))
