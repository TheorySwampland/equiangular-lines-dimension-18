"""Optional independent certified derivative-tree audit of low_exact.library.
Requires NumPy and SymPy, unlike the default standard-library replay.
"""
from pathlib import Path
import sys,json,math,time,tempfile,contextlib,io
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'high-factor-frontier-2026-09-11'))
from enumerate_factor import enum
from low_exact import library

def run():
 start=time.monotonic();polys={(1,-r) for r in range(-4,5)};stats=[]
 with tempfile.TemporaryDirectory() as tmp:
  for d in (2,3,4):
   for q in range(1,22):
    for t in range(math.isqrt(d*q)+1):
     if t*t>=d*q or (t*t-q)%2:continue
     with contextlib.redirect_stdout(io.StringIO()):out=enum(d,t,q,Path(tmp)/'run.json')
     stats.append([d,t,q,sum(out['nodes']),out['irreducible_count']])
     for p in out['polynomials']:
      polys.add(tuple(p));polys.add(tuple(v*(-1)**i for i,v in enumerate(p)))
 exact,counts=library();assert sorted(polys,key=lambda p:(len(p),p))==list(map(tuple,exact))
 result={'verified':True,'meaning':'Two independent complete low-factor generation methods give the same library',
  'factor_count':len(exact),'factor_counts':counts['factor_counts'],'parameter_runs':stats,'seconds':time.monotonic()-start}
 (HERE/'derivative-audit.json').write_text(json.dumps(result,indent=2)+'\n')
 return result
if __name__=='__main__':print(json.dumps(run(),indent=2))
