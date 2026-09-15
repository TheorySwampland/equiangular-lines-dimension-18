"""Actual frame tests, modular arithmetic cross-checks, and damaged certificates."""
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations
import sys,json,gzip,random,copy,time
import numpy as np
import sympy as sp
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'route-review-2026-09-12'))
import construction,completion,exact
import audit_joint as audit
import mixed_frame as mixed
from extension_screen import field_char


def actual(G,degrees=(0,2,3,4)):
    ok,r=exact.psd_rank(G)
    if not ok:raise ValueError('Not an actual real Gram')
    n=len(G);M=np.array(G,dtype=object);I=np.eye(n,dtype=object);Y=M-16*I;power=I.copy();s=[];gs=[];t=[];integer_grams=0
    for k in range(2*max(degrees)+1):
        s.append(F(sum(power[i,i] for i in range(n))-(n-r)*(-16)**k,2**k))
        if k in degrees:
            gp=M@power;g=[F(int(gp[i,i]),2**k) for i in range(n)];gs.append(g);t.append(sum(g))
        if k<2*max(degrees):power=Y@power
    K=[[24*(n+24)*s[j+k]+t[a]*t[b]-(n+24)*sum(gs[a][i]*gs[b][i] for i in range(n)) for b,k in enumerate(degrees)] for a,j in enumerate(degrees)]
    audit.need(audit.psd(K),'Actual frame rejected by joint Bessel')
    if n%2==0:
        # The polynomial chosen for the short example must be integral in every
        # even-order Seidel instance, though PSD only follows for its own spectrum.
        Y2=Y@Y;Y4=Y2@Y2;num=M@(80*I-32*Y2+3*Y4)
        audit.need(all(int(v)%16==0 for v in num.flat),'Even-order polynomial integrality failed')
        integer_grams=n*n
    return {'N':n,'rank':r,'joint_Bessel_dimension':len(degrees),'integer_polynomial_entries':integer_grams}


def run():
    st=time.monotonic();rng=random.Random(581509);checks=0;xs=sp.Symbol('x')
    for _ in range(300):
        p=rng.choice(audit.PRIMES);n=rng.randrange(1,5);m=rng.randrange(1,6)
        f=[1]+[rng.randrange(p) for _ in range(n)];g=[1]+[rng.randrange(p) for _ in range(m)]
        a=sp.Poly.from_list(f,xs);b=sp.Poly.from_list(g,xs)
        z=int((-1)**(n*m)*sp.resultant(b,a)) if n<m else int(sp.resultant(a,b))
        audit.need(audit.resultant_mod(f,g,p)==z%p,'Incorrect modular resultant');checks+=1
    fields=0
    for p in [3,5,7]:
        for a in range(p):
            for b in range(p):
                g=[1,a,b]
                if not sp.Poly.from_list(g,xs,modulus=p).is_irreducible:continue
                for c in range(p):
                    for d in range(p):
                        h=[c,d];z=audit.character(audit.resultant_mod(g,h,p),p)
                        audit.need(z==field_char(h,list(reversed(g)),p),'Field square mismatch');fields+=1
    # Rank-one local characters may vanish; zeros must be retained in both branches.
    need=audit.need;need([tuple(i for i,c in enumerate([1,0,-1]) if c in (0,s)) for s in (-1,1)]==[(1,2),(0,1)],'zero wildcard failed')
    mats=[]
    for n in [4,6,8]:
        count=0
        while count<8:
            G=[[5 if i==j else 0 for j in range(n)] for i in range(n)]
            for i in range(n):
                for j in range(i):G[i][j]=G[j][i]=rng.choice([-1,1])
            if exact.psd_rank(G)[0]:mats.append(actual(G));count+=1
    _,G=construction.build()
    for n in [24,50,54,57]:mats.append(actual([row[:n] for row in G[:n]]))
    B=exact.submatrix(G,construction.BASIS);V,C,D,adj=completion.sphere(B);lookup={tuple(v):i for i,v in enumerate(V)};ids={}
    for j in range(57):
        if j not in construction.BASIS:
            v=[G[i][j] for i in construction.BASIS];ids[j]=lookup[tuple(v[0]*x for x in v)]
    mask=(1<<len(V))-1
    for j in construction.EXTRA_CORE:mask&=adj[ids[j]]
    allowed=[i for i in range(len(V)) if mask>>i&1];A,order=completion.reorder(adj,allowed)
    seed=[order.index(i) for j,i in ids.items() if j not in construction.EXTRA_CORE];best,nodes=completion.maximum_clique(A,seed)
    need(len(best)==33,'Known actual maximum changed')
    source={r['id']:r for r in json.loads(gzip.decompress((HERE/'run-source/records.json.gz').read_bytes()))}
    data=json.loads((HERE/'run-mixed/result.json').read_text());row=next(r for r in data['records'] if r['id']==344286);rec=source[344286];degrees,C,Gs=audit.physical_data(rec);br=row['branches'][0];cs=row['cut_vectors'][:br['cuts_used']]
    audit.check_mixed_branch(rec,br,cs,C,Gs)
    damages=[]
    b=copy.deepcopy(br);b['certificate']['vector']=[0]*len(b['certificate']['vector']);damages.append(('zero dual',b,cs))
    b=copy.deepcopy(br);b['certificate']['vector']=[-x for x in b['certificate']['vector']];damages.append(('negated dual',b,cs))
    b=copy.deepcopy(br);b['certificate']['vector'][-1]=-1;damages.append(('negative inequality weight',b,cs))
    b=copy.deepcopy(br);b['certificate']['vector'].pop();damages.append(('truncated dual',b,cs))
    b=copy.deepcopy(br);b['indices'].append(b['indices'][0]);damages.append(('duplicate type',b,cs))
    badcs=copy.deepcopy(cs);badcs[0]=badcs[0][:-1];damages.append(('wrong operator dimension',br,badcs))
    badcs=[[0]*len(v) for v in cs];damages.append(('zeroed operators',br,badcs))
    false=copy.deepcopy(br);false['state']='PSD_RELAXATION_WITNESS';false['certificate']={'status':'RATIONAL_CONFIGURATION','support':[0,1,3,4],'weights':['12','8','18','20']};damages.append(('false PSD count witness',false,[]))
    rejected=[]
    for label,b,v in damages:
        try:audit.check_mixed_branch(rec,b,v,C,Gs)
        except (ValueError,IndexError):rejected.append(label)
        else:raise ValueError('Damaged certificate accepted: '+label)
    result={'passed':True,'modular_resultant_tests':checks,'quadratic_field_element_tests':fields,'actual_frame_tests':mats,'known24_graph':{'vertices':len(A),'maximum_extension':len(best),'nodes':nodes},'damaged_certificate_rejections':rejected,'seconds':time.monotonic()-st}
    (HERE/'controls.json').write_text(json.dumps(result,indent=2)+'\n');print(result,flush=True)
if __name__=='__main__':run()
