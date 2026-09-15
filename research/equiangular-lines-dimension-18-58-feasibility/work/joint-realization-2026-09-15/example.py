"""Self-contained parent-344286 proof; no numerical optimizer or saved deck.

Generate every deletion type, synthesize a rank-nine integral PSD Gram,
then check a short exact Bessel/count contradiction on all six types.
"""
from pathlib import Path
import json,time
import sympy as sp
from deletion import X,enumerate_deck
HERE=Path(__file__).resolve().parent

def run():
    st=time.monotonic();t=X
    P=sp.Poly(t**3*(t-1)**5*(t+1)**4*(t*t-2)**3,t)
    chi=P*sp.Poly(t+8,t)**40
    rec=enumerate_deck(chi,early_mod4=True,budget=100000,seconds=30)
    if not rec['complete'] or rec['pending']:raise ValueError('Unfinished example deck')
    expected=[[2,5,-5,-13,3,8],[2,5,-5,-9,3,0],[2,5,-5,-9,3,4],[2,5,-5,-8,0,0],[2,5,-5,-8,4,0],[2,5,-5,-5,3,0]]
    if rec['deck']!=expected:raise ValueError('Complete deck does not equal the claimed six types')
    f=chi.sqf_part();B=sp.Poly(5-8*t*t+3*t**4,t);p=sp.Poly(t+8,t)*B
    diagonals=[int((p*sp.Poly.from_list(h,t)).rem(f).nth(f.degree()-1)) for h in rec['deck']]
    if diagonals!=[21,1,13,2,2,5]:raise ValueError('Wrong mixed-Gram diagonal')
    # On T's eigenvalues 0, +1, -1, +sqrt(2), -sqrt(2), B has values 5,0,0,1,1.
    if B.eval(0)!=5 or B.eval(1)!=0 or B.eval(-1)!=0 or B.rem(sp.Poly(t*t-2,t))!=sp.Poly(1,t):raise ValueError('Wrong PSD spectral support')
    trace_B2=3*25+6;trace_FB=3*80+3*(16+2*sp.sqrt(2))+3*(16-2*sp.sqrt(2))
    bound=int(24*82*trace_B2+trace_FB**2)
    if (trace_B2,trace_FB,bound)!=(81,336,272304):raise ValueError('Wrong Bessel normalization')
    n=sp.symbols('n0:6');M=sp.Matrix(rec['deck']).T;target=sp.Matrix(rec['target'])
    sol=list(sp.linsolve((M,target),n))[0]
    expected_counts=(n[4]/3+n[5]+sp.Rational(16,3),28-n[4],-2*n[4]/3-2*n[5]+sp.Rational(40,3),n[4]/3+sp.Rational(34,3),n[4],n[5])
    if sol!=expected_counts:raise ValueError('Wrong full count parametrization')
    gap=sp.expand(bound-82*sum(v*z*z for v,z in zip(sol,diagonals)))
    if sp.expand(gap+sp.Rational(8,3)*(1189*n[4]+3936*n[5]+41755))!=0:raise ValueError('Wrong strict contradiction')
    # Independent finite positive-cone separator, including the Bessel slack column.
    y=[88232,11808,5494,-65436,19]
    columns=[[1,*h[3:],82*z*z] for h,z in zip(rec['deck'],diagonals)];rhs=[58,*rec['target'][3:],bound]
    dots=[sum(a*b for a,b in zip(y,col)) for col in columns];target_dot=sum(a*b for a,b in zip(y,rhs))
    if min(dots)<0 or y[-1]<0 or target_dot>=0:raise ValueError('Invalid integer separator')
    old=[12,8,0,18,20,0]
    if M*sp.Matrix(old)!=target:raise ValueError('Integer-count positive control is not valid')
    result={'proved':True,'basic_id':344286,'basic_coefficients':list(map(int,P.all_coeffs())),'complete_deletion_nodes':rec['nodes'],'complete_deletion_types':len(rec['deck']),'deck':rec['deck'],'target':rec['target'],'physical_B_coefficients':list(map(int,B.all_coeffs())),'integral_Gram_polynomial_R_equals_2pX':list(map(int,p.all_coeffs())),'integral_Gram_rank':9,'diagonals':diagonals,'trace_B_squared':trace_B2,'trace_FB':int(trace_FB),'scaled_Bessel_bound':bound,'count_parametrization':[str(v) for v in sol],'negative_gap':str(gap),'separator':y,'column_dots':dots,'target_dot':target_dot,'ordinary_integer_count_witness':old,'scope':'One complete hypothetical 58-line parent spectrum. No actual 58-line construction.','seconds':time.monotonic()-st}
    (HERE/'example-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(result,flush=True)
    return result
if __name__=='__main__':run()
