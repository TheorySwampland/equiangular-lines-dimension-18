"""Joint Bessel constraints for the same physical frame, in a rational basis.

A_j=T**j, T=(F-16I)/2 on the physical 18-space. Different polynomial
operators share one deletion-type count vector. No numerical PSD verdict is
accepted; cuts and final primal/dual certificates use rational arithmetic.
"""
from pathlib import Path
from fractions import Fraction as F
from math import gcd,lcm
from functools import reduce
import gzip,json,sys,time
import numpy as np
import sympy as sp
from scipy.optimize import linprog
HERE=Path(__file__).resolve().parent
from deletion import X


def moments(p,n):
    d=len(p)-1;s=[d]
    for k in range(1,n+1):
        v=-sum(p[j]*s[k-j] for j in range(1,min(k,d)+1) if j<k)
        if k<=d:v-=k*p[k]
        s.append(v)
    return s


def shift(v,f):
    # Descending coefficient vectors; f is monic and has length len(v)+1.
    top=v[0];a=v[1:]+[0]
    return [x-top*c for x,c in zip(a,f[1:])]


def data(rec):
    P=sp.Poly.from_list(rec['basic'],X);fp=sp.Poly(X+8,X)*P.sqf_part()
    f=list(map(int,fp.all_coeffs()));e=len(f)-1
    # A_1 is redundant: 8 A_0 + A_1=F/2 is exactly in span(v_i v_i^T).
    degrees=[0]+list(range(2,e-1));moms=moments(rec['basic'],2*(e-2)+1)
    Q=[[moms[i+j] for j in degrees] for i in degrees]
    t=[2*(moms[i+1]+8*moms[i]) for i in degrees]
    C=[[1968*Q[i][j]+t[i]*t[j] for j in range(len(t))] for i in range(len(t))]
    G=[]
    for h in rec['deck']:
        v=[a+8*b for a,b in zip(shift(h,f),h)];gs=[]
        for j in range(e-1):
            gs.append(v[0]);v=shift(v,f)
        if gs[0]!=5 or (len(gs)>1 and gs[1]!=1):raise ValueError('Wrong physical diagonal normalization')
        G.append([gs[j] for j in degrees])
    if rec['N']!=58:raise ValueError('This run is for 58 lines only')
    return {'degrees':degrees,'Q':Q,'t':t,'C':C,'G':G,'f':f}


def gram(d,ss,cert):
    K=[[F(v) for v in row] for row in d['C']]
    for pos,weight in zip(cert['support'],cert['weights']):
        g=d['G'][ss[pos]];w=F(weight)
        for i in range(len(K)):
            for j in range(len(K)):K[i][j]-=82*w*g[i]*g[j]
    return K


def negative_direction(M):
    """Exact congruence elimination; returns None iff M is PSD."""
    n=len(M);A=[[F(x) for x in r] for r in M];V=[[F(i==j) for i in range(n)] for j in range(n)]
    while A:
        bad=next((i for i in range(len(A)) if A[i][i]<0),None)
        if bad is not None:return primitive(V[bad])
        piv=next((i for i in range(len(A)) if A[i][i]>0),None)
        if piv is None:
            pair=next(((i,j) for i in range(len(A)) for j in range(i) if A[i][j]),None)
            if pair is None:return None
            i,j=pair;sg=1 if A[i][j]>0 else -1
            return primitive([a-sg*b for a,b in zip(V[i],V[j])])
        a=A[piv][piv];inds=[i for i in range(len(A)) if i!=piv]
        VV=[[x-A[i][piv]/a*y for x,y in zip(V[i],V[piv])] for i in inds]
        A=[[A[i][j]-A[i][piv]*A[piv][j]/a for j in inds] for i in inds];V=VV
    return None


def primitive(v):
    D=lcm(*(F(x).denominator for x in v));a=[int(x*D) for x in v]
    g=reduce(gcd,(abs(x) for x in a));return [x//g for x in a]


def quadratic(v,A):return sum(v[i]*v[j]*A[i][j] for i in range(len(v)) for j in range(len(v)))


def small_direction(K,C,exact):
    # Only proposal: every accepted rounded direction is rechecked exactly.
    scale=np.sqrt(np.maximum(1.,np.diag(np.asarray(C,dtype=float))))
    A=np.asarray(K,dtype=float)/scale[:,None]/scale[None,:]
    vals,vecs=np.linalg.eigh(A);v=vecs[:,0]/scale;v/=max(abs(v))
    for D in (8,32,128,512,2048,8192,32768):
        z=[int(round(x*D)) for x in v]
        if any(z) and quadratic(z,K)<0:return primitive(z)
    if quadratic(exact,K)>=0:raise ValueError('Incorrect exact negative witness')
    return exact


def cut(d,v):
    vals=[82*sum(x*y for x,y in zip(v,g))**2 for g in d['G']]
    rhs=quadratic(v,d['C']);return vals,rhs


def exact_check(rec,ss,cert,cuts,d):
    base=[[1,*rec['deck'][i][3:]] for i in ss];b=[58,*rec['target'][3:]]
    cv=[cut(d,v) for v in cuts];q=len(b)
    if cert['status']=='EXCLUDED_FARKAS':
        y=cert['vector']
        if len(y)!=q+len(cuts) or any(not isinstance(x,int) for x in y) or any(x<0 for x in y[q:]):raise ValueError('Invalid mixed separator')
        target=b+[c[1] for c in cv]
        if sum(a*z for a,z in zip(y,target))>=0:raise ValueError('Nonnegative mixed target')
        for j,i in enumerate(ss):
            col=base[j]+[c[0][i] for c in cv]
            if sum(a*z for a,z in zip(y,col))<0:raise ValueError('Negative mixed column')
    elif cert['status']=='RATIONAL_CONFIGURATION':
        ii=cert['support'];ww=list(map(F,cert['weights']))
        if len(ii)!=len(ww) or len(ii)!=len(set(ii)) or any(not 0<=i<len(ss) for i in ii) or any(w<0 for w in ww):raise ValueError('Invalid rational counts')
        if any(sum(w*base[i][j] for i,w in zip(ii,ww))!=b[j] for j in range(q)):raise ValueError('Invalid count equations')
        if any(sum(w*c[0][ss[i]] for i,w in zip(ii,ww))>c[1] for c in cv):raise ValueError('Violated mixed cut')
    else:raise ValueError('Unknown certificate')


def solve(rec,ss,cuts,d):
    base=[[1,*rec['deck'][i][3:]] for i in ss];b=[58,*rec['target'][3:]];q=len(b)
    cv=[cut(d,v) for v in cuts];target=b+[c[1] for c in cv]
    cols=[col+[c[0][i] for c in cv] for col,i in zip(base,ss)]
    if not cols:return {'status':'EXCLUDED_FARKAS','vector':[-1]+[0]*(len(target)-1)}
    scales=[max(1,abs(v),max(abs(c[i]) for c in cols)) for i,v in enumerate(target)]
    A=np.array(cols,dtype=float).T/np.array(scales)[:,None];bb=np.array(target,dtype=float)/scales
    primal=linprog(np.zeros(len(ss)),A_eq=A[:q],b_eq=bb[:q],A_ub=A[q:] if cuts else None,b_ub=bb[q:] if cuts else None,bounds=(0,None),method='highs')
    if primal.success:
        active=[i for i,v in enumerate(primal.x) if v>1e-8]
        binding=[j for j in range(len(cuts)) if abs(float(primal.ineqlin.residual[j]))<1e-8]
        rows=list(range(q))+[q+j for j in binding]
        M=sp.Matrix([[cols[i][j] for i in active] for j in rows]);rhs=sp.Matrix([target[j] for j in rows])
        try:
            v,pars=M.gauss_jordan_solve(rhs)
            if pars.rows:v=v.subs({z:0 for z in pars})
            cert={'status':'RATIONAL_CONFIGURATION','support':active,'weights':[str(x) for x in v]}
            exact_check(rec,ss,cert,cuts,d);return cert
        except (ValueError,ZeroDivisionError):pass
    dual=linprog(bb,A_ub=-A.T,b_ub=np.zeros(len(ss)),bounds=[(-1,1)]*q+[(0,1)]*len(cuts),method='highs')
    if dual.success and dual.fun < -1e-9:
        y=[F(float(x)).limit_denominator(10**8)/s for x,s in zip(dual.x,scales)]
        for j in range(q,len(y)):y[j]=max(F(0),y[j])
        minimum=min(sum(a*c for a,c in zip(y,col)) for col in cols)
        if minimum<0:y[0]-=minimum
        if sum(a*c for a,c in zip(y,target))<0:
            cert={'status':'EXCLUDED_FARKAS','vector':primitive(y)};exact_check(rec,ss,cert,cuts,d);return cert
    return {'status':'OPEN_NUMERICAL_PROPOSAL','lp_status':int(primal.status)}


def run(max_iterations=24):
    st=time.monotonic();out=HERE/'run-mixed';out.mkdir(exist_ok=True)
    source=json.loads(gzip.decompress((HERE/'run-source/records.json.gz').read_bytes()))
    source={r['id']:r for r in source};prev=json.loads((HERE/'run-extension/result.json').read_text())
    result={'scope':'all E2 remaining supports; simultaneous physical polynomial-operator Bessel matrix','max_new_cuts_per_support':max_iterations,'records':[]}
    for old in prev['records']:
        if old['excluded']:continue
        r=source[old['id']];d=data(r);cuts=[];branches=[]
        for br in old['branches']:
            if br['certificate']['status'].startswith('EXCLUDED'):continue
            ss=br['indices'];c=br['certificate'];updates=0
            # Cuts found on sibling supports hold for every common count vector.
            if c['status']=='RATIONAL_CONFIGURATION':
                try:exact_check(r,ss,c,cuts,d)
                except ValueError:c=solve(r,ss,cuts,d)
            else:c=solve(r,ss,cuts,d)
            while c['status']=='RATIONAL_CONFIGURATION':
                K=gram(d,ss,c);v=negative_direction(K)
                if v is None:
                    state='PSD_RELAXATION_WITNESS';break
                if updates>=max_iterations:
                    state='OPEN_CUT_BUDGET';break
                v=small_direction(K,d['C'],v)
                if v in cuts or [-x for x in v] in cuts:raise ValueError('Previously enforced cut violated')
                cuts.append(v);updates+=1;c=solve(r,ss,cuts,d)
            else:state='EXCLUDED' if c['status'].startswith('EXCLUDED') else 'OPEN_PROPOSAL'
            branches.append({'indices':ss,'state':state,'cuts_used':len(cuts),'new_cuts':updates,'certificate':c})
        row={'id':r['id'],'degrees':d['degrees'],'cut_vectors':cuts,'branches':branches,'parent_excluded':bool(branches) and all(b['state']=='EXCLUDED' for b in branches)}
        result['records'].append(row)
        print(r['id'],'supports',len(branches),'cuts',len(cuts),'closed',sum(b['state']=='EXCLUDED' for b in branches),'states',[b['state'] for b in branches],flush=True)
        (out/'result.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
    from collections import Counter
    result['summary']={'parents':len(result['records']),'excluded_ids':[r['id'] for r in result['records'] if r['parent_excluded']],'support_states':dict(Counter(b['state'] for r in result['records'] for b in r['branches'])),'cuts':sum(len(r['cut_vectors']) for r in result['records']),'seconds':time.monotonic()-st}
    (out/'result.json').write_text(json.dumps(result,separators=(',',':'))+'\n');(out/'summary.json').write_text(json.dumps(result['summary'],indent=2)+'\n');print(result['summary'],flush=True)
    return result
if __name__=='__main__':run()
