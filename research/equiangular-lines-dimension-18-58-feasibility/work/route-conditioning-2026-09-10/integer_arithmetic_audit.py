"""Conservative integer bounds for the int64 kernel accumulators at d=18."""
from math import factorial
from mixed_tensor4 import projection

def audit():
 limit=2**63-1
 den,AI,CO,*_=projection(18)
 a=max(abs(int(v)) for v in AI.flat);c=max(abs(int(v)) for v in CO.flat)
 # At most six signed monomials; H entries at most 5; at most six labels.
 mixed_raw=den*6**2*5**4
 mixed_trace=6*6**2*(6**2*5**2*(6*a*30))*30
 mixed_scalar=6**2*150**2*c
 mixed=(mixed_raw+mixed_trace+mixed_scalar)*1024
 # Sixth tensors: 1,15,45,15 partial pairing patterns, with at most six terms.
 D=26*24*22
 sixth=(D*36*factorial(6)*5**6
        +2*24*22*(6*15*5)**2*factorial(4)*5**4
        +8*22*(6*45*25)**2*factorial(2)*5**2
        +48*(6*15*125)**2)*1024
 # Frame path kernel: <=16 inclusion-exclusion terms, <=7 endpoints,
 # powers up to three and <=32768 normalized masks. Fourth powers are
 # evaluated only as an unused last update, and are bounded separately.
 frame=16*7**2*(7*5)**3*32768
 last_power=(7*5)**4
 bounds={'mixed_fourth_histogram':mixed,'symmetric_sixth_histogram':sixth,'frame_histogram':frame,'unused_fourth_power':last_power}
 assert all(0<=v<limit for v in bounds.values())
 return {'verified':True,'scope':'d=18 kernels used in the frozen proof; control tensor dot products use additional dynamic bounds','signed_int64_limit':limit,'conservative_absolute_bounds':bounds}
if __name__=='__main__':print(audit())
