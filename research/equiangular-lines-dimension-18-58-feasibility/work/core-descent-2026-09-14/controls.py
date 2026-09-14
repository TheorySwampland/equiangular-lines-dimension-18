"""Positive small Gram controls and rejection tests. No minimum-three
hypothesis is imposed on a positive control that is only a small line system.
"""
from pathlib import Path
from itertools import product
from math import lcm
import copy,json,sys
import audit,descent,catalogue
HERE=Path(__file__).resolve().parent

def run():
    templates=json.loads((HERE/'templates.json').read_text())['templates'];extensions=0
    for rec in templates:
        M=audit.build(rec);N=len(M);I=audit.basis(M);B=[[M[i][j] for j in I] for i in I];R=audit.inv(B);D=lcm(*(a.denominator for row in R for a in row));C=[[int(x*D) for x in row] for row in R];valid=[]
        for h in audit.root_signatures():
            for t in product((-1,1),repeat=N-8):
                hh=(*h,*t);b=[hh[i] for i in I];y=[sum(b[j]*C[j][i] for j in range(len(I))) for i in range(len(I))]
                if any(sum(y[i]*M[I[i]][j] for i in range(len(I)))!=D*hh[j] for j in range(N)):continue
                if sum(x*z for x,z in zip(y,b))>5*D:continue
                valid.append(hh)
                if len(valid)==2:break
            if len(valid)==2:break
        if len(valid)!=2:raise ValueError('missing positive extensions')
        for h in valid:
            K=[r+[h[i]] for i,r in enumerate(M)]+[list(h)+[5]];audit.basis(K)
            J=rec['core'];s=[1]+[-K[J[0]][i] for i in J[1:]]
            if sum(abs(sum(K[i][j]*t for j,t in zip(J,s)))==3 for i in range(len(K)))!=2:raise ValueError('false descent on a true small configuration')
            extensions+=1
    damage=0
    for change in range(5):
        rec=copy.deepcopy(templates[0])
        if change==0:rec['labels'][0]=0
        elif change==1:rec['edges']=[[0,0]]
        elif change==2:rec['core']=[0,1,2,3,4]
        elif change==3:rec['core']=[0,0,1,2,3]
        else:rec['edges']=[]
        try:descent.derive(rec)
        except (ValueError,IndexError,ZeroDivisionError):damage+=1
        else:raise ValueError('invalid template/core accepted')
    acts=catalogue.actions()
    # No valid type or actual physical action may be silently discarded.
    if len(acts)!=48 or len(audit.root_signatures())!=22:raise ValueError('action or alphabet coverage')
    sys.path.insert(0,str(HERE.parent/'route-review-2026-09-12'))
    import construction,completion,exact
    _,G=construction.build();B=exact.submatrix(G,construction.BASIS);V,C,D,A=completion.sphere(B);lookup={tuple(v):i for i,v in enumerate(V)};old={}
    for j in range(57):
        if j in construction.BASIS:continue
        h=[G[i][j] for i in construction.BASIS];h=[x*h[0] for x in h];old[j]=lookup[tuple(h)]
    extra=[old[j] for j in construction.EXTRA_CORE];P=(1<<len(V))-1
    for j in extra:P&=A[j]
    selected=[j for j in range(len(V)) if P>>j&1];adj,order=completion.reorder(A,selected);seed=[order.index(v) for j,v in old.items() if j not in construction.EXTRA_CORE];best,nodes=completion.maximum_clique(adj,seed)
    if len(best)!=33:raise ValueError('known 57-line control failed')
    return {'positive_one_point_extensions':extensions,'bad_template_rejections':damage,'physical_root_actions':len(acts),'root_types':22,'known_configuration':{'lines':57,'rank':18,'fixed_core':24,'position_graph':len(order),'maximum_extension':len(best),'nodes':nodes},'scope_warning':'positive controls are not assumed to have global minimum three'}
