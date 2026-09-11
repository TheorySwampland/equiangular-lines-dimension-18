"""Complete composition of the (5,5) and (5,6) basic-moment layers.

The only input is the complete small irreducible-factor library. No previous
Seidel candidate list, deletion table, or integer-spectrum exclusions is read.
"""
from collections import Counter
from itertools import product, combinations_with_replacement
from pathlib import Path
import json
from verify_unit import excludes, excludes_simple_odd
HERE=Path(__file__).resolve().parent


def multiply(p,q):
    out=[0]*(len(p)+len(q)-1)
    for i,a in enumerate(p):
        for j,b in enumerate(q):out[i+j]+=a*b
    return out


def trace_square(p):
    return -p[1], p[1]**2-2*p[2]


def evaluate(p,a):
    out=0
    for x in p:out=out*a+x
    return out


def remove(p,a):
    m=0;p=list(p)
    while len(p)>1 and evaluate(p,a)==0:
        q=[p[0]]
        for c in p[1:-1]:q.append(c+a*q[-1])
        assert p[-1]+a*q[-1]==0
        p=q;m+=1
    return m,evaluate(p,a)


def low_complements(degree,trace,budget):
    """Budget<=3 is analytically exhaustive: 0,+/-1 or one golden quadratic."""
    assert 0<=budget<=3
    for ones in range(budget+1):
        negative=budget-ones
        if ones-negative==trace and ones+negative<=degree:
            yield degree-budget,ones,negative,0
    if budget==3 and trace in (-1,1) and degree>=2:
        yield degree-2,0,0,trace


def compose(library):
    factors={int(k):[list(p) for p in v] for k,v in library.items()}
    records=[];seen=set();summary={}
    for a,b in ((5,5),(5,6)):
        totals=Counter();mnorm=Counter()
        indices=(combinations_with_replacement(range(len(factors[5])),2)
                 if a==b else product(range(len(factors[a])),range(len(factors[b]))))
        for i,j in indices:
            left,right=factors[a][i],factors[b][j]
            tr1,q1=trace_square(left);tr2,q2=trace_square(right)
            budget=21-q1-q2
            if not 0<=budget<=3:continue
            for zero,ones,negative,golden in low_complements(18-a-b,1-tr1-tr2,budget):
                p=multiply(left,right)
                for _ in range(ones):p=multiply(p,[1,-1])
                for _ in range(negative):p=multiply(p,[1,1])
                if golden:p=multiply(p,[1,-golden,-1])
                constant=p[-1];p += [0]*zero
                assert len(p)==19 and p[:3]==[1,-1,-10] and remove(p,0)==(zero,constant)
                assert tuple(p) not in seen
                seen.add(tuple(p));flag=0
                if excludes(zero,constant):flag=1
                else:
                    for root in (-3,-1,1,3):
                        m,c=remove(p,root)
                        if excludes_simple_odd(root,m,c):flag=2;break
                # Constant and status are stored for audit, never trusted on replay.
                records.append([a,b,i,j,zero,ones,negative,golden,constant,flag])
                totals['basic']+=1;totals['unit_at_zero' if flag==1 else 'unit_at_simple_odd' if flag==2 else 'remaining']+=1
                mnorm[zero,constant]+=1
        summary[f'{a}+{b}']={'counts':dict(totals),'multiplicity_constant_histogram':[[m,c,n] for (m,c),n in sorted(mnorm.items())]}
    result={'schema':['left_degree','right_degree','left_library_index','right_library_index','zero_mult','root_plus_one_mult','root_minus_one_mult','golden_trace','nonzero_cofactor_constant','exclusion_code'],
            'exclusion_code':{'0':'not excluded by the two theorems of this stage','1':'unit cofactor at normalized eigenvalue zero','2':'unit cofactor at a simple odd integer normalized eigenvalue'},
            'scope':'Entire basic-moment layer with two irreducible factors of degree >4, counting multiplicities; necessary domain, not line systems',
            'summary':summary,'records':sorted(records)}
    assert summary['5+5']['counts']=={'basic':323,'unit_at_zero':256,'remaining':59,'unit_at_simple_odd':8}
    assert summary['5+6']['counts']=={'basic':46,'unit_at_zero':42,'remaining':4}
    return result


def independently_compose(library):
    """Different loop order: enumerate the tiny complementary polynomials first."""
    ans={}
    for degrees in ((5,5),(5,6)):
        a,b=degrees;out=set()
        complements=[]
        for m in range(19-a-b):
            for u in range(4):
                for v in range(4):
                    for g in (0,-1,1):
                        if m+u+v+2*bool(g)!=18-a-b or u+v+3*bool(g)>3:continue
                        p=[1]
                        for _ in range(u):p=multiply(p,[1,-1])
                        for _ in range(v):p=multiply(p,[1,1])
                        if g:p=multiply(p,[1,-g,-1])
                        p += [0]*m
                        complements.append((p,u-v+g,u+v+3*bool(g)))
        for low,tr,q in complements:
            for p in library[str(a)]:
                for r in library[str(b)]:
                    t1,s1=trace_square(p);t2,s2=trace_square(r)
                    if t1+t2+tr==1 and s1+s2+q==21:
                        out.add(tuple(multiply(multiply(p,r),low)))
        ans[f'{a}+{b}']=out
    return ans


def polys_from_records(data,library):
    ans={'5+5':set(),'5+6':set()}
    for a,b,i,j,m,u,v,g,c,flag in data['records']:
        p=multiply(library[str(a)][i],library[str(b)][j])
        for _ in range(u):p=multiply(p,[1,-1])
        for _ in range(v):p=multiply(p,[1,1])
        if g:p=multiply(p,[1,-g,-1])
        assert p[-1]==c;p += [0]*m
        ans[f'{a}+{b}'].add(tuple(p))
    return ans

if __name__=='__main__':
    lib=json.loads((HERE/'small-factor-library.json').read_text());result=compose(lib)
    assert independently_compose(lib)==polys_from_records(result,lib)
    (HERE/'frontier.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
    print(json.dumps(result['summary'],indent=2))
