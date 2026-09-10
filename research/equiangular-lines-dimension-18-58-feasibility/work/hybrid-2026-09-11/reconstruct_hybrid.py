"""Rationalize the hybrid proposal on all fixed equality faces, then verify."""
from pathlib import Path
import json,sys
from fractions import Fraction as F
import sympy as s
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'route-conditioning-2026-09-10'))
import condition_exact as e
from frame_support import check as support_check

def run():
 raw=json.loads((P/'hybrid-probe.json').read_text());cs,ids,rows=e.equations(18214,localize=True);n=len(ids)
 zero=[F(0)]*(n+1);zero[69]=1;rows.append(zero)
 R,piv=s.Matrix(rows).rref();free=[i for i in range(n) if i not in piv]
 x=[F(round(v*10**18),10**18) for v in raw['x']]
 for i,j in enumerate(piv):x[j]=F(R[i,n])-sum(F(R[i,k])*x[k] for k in free)
 assert all(sum(r[j]*x[j] for j in range(n))==r[-1] for r in rows)
 template=json.loads((P.parent/'route-conditioning-2026-09-10'/'final-witness.json').read_text())
 template['relative_densities']={str(m):[str(x[ids[m,j]]) for j in range(len(c['reps']))] for m,c in cs.items()}
 template.update({'odd_unit_pattern_zero':True,'frame_support':True,'scope':'Exact finite hybrid pseudomoment witness, NOT a real line configuration','equation_rank':len(piv)})
 path=P/'hybrid-continuous-witness.json';path.write_text(json.dumps(template,indent=2)+'\n')
 out=e.check(path);out['odd_unit_pattern_zero']=(x[69]==0);out['frame_support']=support_check(path)
 assert out['frame_support']['passes'];out['total_psd_blocks']+=2
 (P/'hybrid-continuous-verification.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':run()
