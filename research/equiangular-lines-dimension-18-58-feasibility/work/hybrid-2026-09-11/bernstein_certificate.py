"""Rational-only short-prefix obstruction: no root isolation is required.

Bernstein coefficients bound U strictly between 15 and 16 on [2/7,1/3].
Derivative signs at 2/7,3/10,1/3 force a minimum and a maximum there.
A real-rooted completion would require an integer strictly between -16,-15.
"""
from fractions import Fraction as F
from math import comb, factorial
import json

U=[24752,-30576,-5460,15652,-5772,708,0]
PREFIX=[2,-7,-4,43,-74,59]

def evaluate(coefficients,x):
    out=F(0)
    for c in coefficients:out=out*x+c
    return out

def run():
    assert U==[PREFIX[j]*comb(17-j,6-j) for j in range(6)]+[0]
    # Independently substitute t=2/7+s/21 in the power basis.
    ascending=list(reversed(U));a=F(2,7);step=F(1,21)
    power=[sum(F(ascending[j])*comb(j,k)*a**(j-k)*step**k for j in range(k,7)) for k in range(7)]
    bernstein=[sum(power[j]*F(comb(k,j),comb(6,j)) for j in range(k+1)) for k in range(7)]
    expected=list(map(F,['252568/16807','108098/7203','25784/1715','11089/735','60080/3969','25772/1701','11000/729']))
    assert bernstein==expected
    assert all(15<b<16 for b in bernstein)
    assert min(bernstein)==15+F(53,7203) and max(bernstein)==15+F(257,1701)
    # Expand the Bernstein form back to power coefficients.
    recovered=[sum(bernstein[j]*comb(6,j)*comb(6-j,k-j)*(-1)**(k-j) for j in range(k+1)) for k in range(7)]
    assert recovered==power
    derivative=[(6-j)*c for j,c in enumerate(U[:-1])]
    values=[evaluate(derivative,x) for x in (F(2,7),F(3,10),F(1,3))]
    assert values==[F(-6108,2401),F(11613,3125),F(-632,81)]
    assert values[0]<0<values[1] and values[2]<0
    return {'verified':True,'prefix':PREFIX,'U_coefficients':U,'substitution':'t=2/7+s/21, 0<=s<=1',
      'bernstein_coefficients':list(map(str,bernstein)),
      'U_lower':str(min(bernstein)),'U_upper':str(max(bernstein)),
      'derivative_points':['2/7','3/10','1/3'],'derivative_values':list(map(str,values)),
      'next_coefficient_must_be_integer_in_open_interval':[-16,-15],
      'root_isolation_used':False,'scope':'Excludes every real-rooted integer completion of the stated prefix, not all T=18214 candidates.'}

if __name__=='__main__':print(json.dumps(run(),indent=2))
