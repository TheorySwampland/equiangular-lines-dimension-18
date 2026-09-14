"""Inherited exact logarithm and the 16/11 auxiliary proof; extracted from the prior resultant-lift artifact. No floating certificate."""
from fractions import Fraction as F

def log_bounds(x:F,terms:int=100):
    """Rigorous rational enclosure of log(x), by the atanh series."""
    x=F(x)
    if x<=0:raise ValueError('log argument must be positive')
    z=(x-1)/(x+1);z2=z*z;s=F(0);v=z
    for j in range(terms):s+=2*v/(2*j+1);v*=z2
    tail=2*abs(v)/((2*terms+1)*(1-z2))
    return s-tail,s+tail


def auxiliary_certificate():
    """f(y)=y-(2/3)log y-log|y-1|>16/11 on y>0,y!=1."""
    # Critical equation: 3y^2-8y+2=0, one simple root in each box.
    boxes=[(F(2792407,10**7),F(2792408,10**7)),
           (F(23874258,10**7),F(23874259,10**7))]
    out=[]
    for a,b in boxes:
        h=lambda t:3*t*t-8*t+2
        assert h(a)*h(b)<0
        logy=log_bounds(b)[1]
        log1=log_bounds(max(abs(a-1),abs(b-1)))[1]
        lower=a-F(2,3)*logy-log1
        assert lower>F(16,11)
        out.append({'interval':[str(a),str(b)],'lower_bound':str(lower),
                    'margin':str(lower-F(16,11))})
    return out


