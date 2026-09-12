"""Exact products of all listed pointwise count bounds, not just squares."""
from fractions import Fraction as F
from pathlib import Path
import json
from exact_model import geometry,load_probabilities

def forms():
    _,types,_,A,U,_=geometry();forms=[]
    def add(c,v,name):forms.append((c,v,name))
    for i,u in enumerate(U):
        if not u:continue
        g=F(A[i][i],5);cap=min(49,int(4/(g-1))) if g>1 else 49
        add(0,{i:1},('nonnegative',i));add(cap,{i:-1},('capacity',i))
    for k in range(4):
        H={i:1 for i,(T,s) in enumerate(types) if k in T and s[k]==-1}
        add(-3,H,('H_lower',k));add(4,{i:-1 for i in H},('H_upper',k))
        for j in range(5):
            if j!=k:add(1,{i:-1 for i in H if j in types[i][0]},('cell',k,j))
    return forms

def check(p,q):
    mu=[49*a for a in p]
    def second(i,j):return int(i==j)*mu[i]+2352*sum(q.get((min(i,j),max(i,j),s),F(0)) for s in (-1,1))
    forms0=forms();means=[F(c)+sum(a*mu[i] for i,a in v.items()) for c,v,name in forms0]
    assert min(means)>=0
    positive=[];zero=0;identities=0;tests=0
    for r,(c,v,name) in enumerate(forms0):
        for s in range(r+1):
            d,w,name2=forms0[s]
            value=c*d+c*sum(a*mu[j] for j,a in w.items())+d*sum(a*mu[i] for i,a in v.items())+sum(a*b*second(i,j) for i,a in v.items() for j,b in w.items())
            assert value>=0,(name,name2,value);tests+=1
            if value:positive.append(value)
            else:zero+=1
            if name[0]==name2[0]=='cell' and name[1]==name2[1] and name[2]!=name2[2]:
                assert value==0;identities+=1
    assert len(forms0)==184 and tests==17020 and identities==24
    return {'forms':len(forms0),'products_checked':tests,'zero_products':zero,'minimum_positive_product':str(min(positive)),
            'deficit_exclusivity_identities':identities,'scope':'Pairwise products of type nonnegativity/capacity, H_i in [3,4], and 16 cell upper bounds. Not every valid inequality of the count polytope.'}
if __name__=='__main__':
    h=Path(__file__).parent;p,q=load_probabilities(json.load(open(h/'witness.json')));r=check(p,q);(h/'product-verification.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
