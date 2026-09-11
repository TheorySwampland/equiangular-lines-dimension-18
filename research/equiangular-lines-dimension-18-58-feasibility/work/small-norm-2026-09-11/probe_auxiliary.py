"""Exploratory LP only: not a certificate."""
from pathlib import Path
import json, sys, time, argparse
import numpy as np
import sympy as sp
from scipy.optimize import linprog
HERE=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('--norm',type=int,choices=[2,3],default=3);ap.add_argument('--grid',type=int,default=12001);args=ap.parse_args()
x=sp.symbols('x'); polys=set()
lib=json.loads((HERE.parent/'high-factor-frontier-2026-09-11/small-factor-library.json').read_text())
for ls in lib.values():
 for p in ls:polys.add(tuple(p))
for a in range(-4,5):polys.add((1,-a))
for tr in range(-6,7):
 for norm in range(-10,11):
  if not 0<tr*tr-4*norm or tr*tr-2*norm>20:continue
  p=sp.Poly(x*x-tr*x+norm,x)
  if p.is_irreducible:polys.add(tuple(map(int,p.all_coeffs())))
aux=json.loads((HERE.parent/'global-transfer-2026-09-11/auxiliary-certificate.json').read_text())
for p in aux['polynomials']:
 pol=sp.Poly.from_list(p,x).as_expr().subs(x,x*x)
 for f,m in sp.factor_list(pol,x)[1]:polys.add(tuple(map(int,sp.Poly(f,x).all_coeffs())))
polys=sorted(polys,key=lambda p:(len(p),p))
zidx=polys.index((1,0))
xs=np.unique(np.r_[np.linspace(-6,6,args.grid),np.cos(np.arange(1,args.grid-1)*np.pi/(args.grid-1))*2.2])
logs=np.array([np.log(np.maximum(np.abs(np.polyval(p,xs)),1e-100)) for p in polys]).T
base=np.c_[np.ones(len(xs)),xs,logs]
for norm in (args.norm,):
 obj=np.r_[-11.,-1.,np.zeros(len(polys))];obj[2+zidx]=-np.log(norm)
 sol=linprog(obj,A_ub=base,b_ub=xs*xs,bounds=[(None,None),(None,None)]+[(0,None)]*len(polys),method='highs')
 print('NORM',norm,sol.success,-sol.fun if sol.success else sol.message,flush=True)
 if not sol.success:continue
 w=sol.x;sel=[(list(p),float(c)) for p,c in zip(polys,w[2:]) if c>1e-7]
 print('a,b',w[:2], 'terms',len(sel),sel,flush=True)
 result={'norm':norm,'status':'exploratory grid LP only','bound':-sol.fun,'constant':w[0],'linear_coefficient':w[1],'terms':sel,'polynomial_count':len(polys),'sample_count':len(xs)}
 (HERE/f'auxiliary-probe-norm{norm}.json').write_text(json.dumps(result,indent=2)+'\n')
