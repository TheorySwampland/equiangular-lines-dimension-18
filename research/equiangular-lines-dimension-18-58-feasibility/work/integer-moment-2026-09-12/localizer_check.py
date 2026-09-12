"""Exact zero-residual exclusion and localized count inequalities."""
from fractions import Fraction as F
from pathlib import Path
import json
from exact_model import geometry,domain,load_probabilities,extend,signed_cores,core_data


def zero_exclusion():
    B,types,V,A,U,maps=geometry();raw,allowed=domain();raw=set(raw)
    zero=[i for i,u in enumerate(U) if not u];records=[]
    H=[{j for j,(T,s) in enumerate(types) if k in T and s[k]==-1} for k in range(4)]
    for i in zero:
        possible={j for j in range(104) if any((min(i,j),max(i,j),s) in raw for s in (-1,1))}
        missing=[k for k in range(4) if i not in H[k] and not(possible&H[k])]
        assert missing
        k=missing[0];C=tuple([a for a in range(5) if a!=k]+[k+5]);sign=tuple([1]*4+[-1])
        assert all(sign[a]*sign[b]*B[C[a]][C[b]]==-1 for a in range(5) for b in range(a))
        assert sum(core_data(B,C,sign)[1].values())==1
        assert abs(sum(sign[a]*V[i][C[a]] for a in range(5)))!=3
        assert all(abs(sum(sign[a]*V[j][C[a]] for a in range(5)))!=3 for j in possible)
        records.append({'zero_type':i,'signature':[list(x) for x in types[i]],'compatible_types':sorted(possible),'improving_swap':k,'resulting_exception_count':1})
    assert len(zero)==24
    return {'zero_types_excluded':len(zero),'remaining_types':104-len(zero),'scope':'Minimum four-exception single-pillar shape only; not exclusion of arbitrary nine-point anchors.','records':records}


def check(p,q):
    B,types,V,A,U,maps=geometry();slacks=[];kinds={}
    def at(i,j):return sum(q.get((min(i,j),max(i,j),s),F(0)) for s in (-1,1))
    def add(kind,x):
        assert x>=0,(kind,x);slacks.append(x);kinds[kind]=kinds.get(kind,0)+1
    for k in range(4):
        H={a for a,(T,s) in enumerate(types) if k in T and s[k]==-1}
        for j in range(104):
            nh=48*sum(at(j,a) for a in H)+int(j in H)*p[j]
            add('nonnegative_count_times_H_lower',nh-3*p[j])
            add('nonnegative_count_times_H_upper',4*p[j]-nh)
        for k2 in range(5):
            if k2==k:continue
            cell={a for a in H if k2 in types[a][0]}
            for j in range(104):
                add('cell_upper_localized',(1-int(j in cell))*p[j]-48*sum(at(j,a) for a in cell))
    for i in range(104):
        g=F(A[i][i],5);cap=min(49,int(4/(g-1))) if g>1 else 49
        for j in range(104):add('type_capacity_localized',(cap-int(i==j))*p[j]-48*at(i,j))
    assert all(not p[i] for i,u in enumerate(U) if not u)
    return {'localized_inequalities':len(slacks),'by_kind':kinds,'minimum_slack':str(min(slacks)),'all_zero_residual_probabilities_zero':True}

if __name__=='__main__':
    h=Path(__file__).parent;p,q=load_probabilities(json.load(open(h/'witness.json')))
    r={'verified':True,'zero_exclusion':zero_exclusion(),'localizers':check(p,q)}
    (h/'localizer-verification.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='zero_exclusion'},indent=2))
