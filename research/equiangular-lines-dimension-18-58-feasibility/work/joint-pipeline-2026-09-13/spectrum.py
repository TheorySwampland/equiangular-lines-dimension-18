"""Resumable COMPLETE-COVER derivative tree, including repeated roots.

This adapts the exact interval helpers of high-factor-frontier/enumerate_factor.py.
That file enumerates squarefree irreducible factors; its repeated-root rejection
must NOT be used for an entire characteristic polynomial. Open prefixes are data,
not an empty candidate set. A completed tree is not a matrix realizability proof.
"""
from __future__ import annotations
from pathlib import Path
import sys,json,time,hashlib
from math import comb
import sympy as sp
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'high-factor-frontier-2026-09-11'))
import enumerate_factor as legacy
X=sp.Symbol('x')

def digest(obj) -> str:
    return hashlib.sha256(json.dumps(obj,separators=(',',':'),sort_keys=True).encode()).hexdigest()

def init(n:int,T:int,Q:int) -> dict:
    if n<2 or Q<0 or (T*T-Q)%2:raise ValueError('Invalid integral first-coefficient domain')
    return {'schema':1,'degree':n,'trace':T,'square_trace':Q,
            'pending':[[1,-T,(T*T-Q)//2]],'leaves':[],
            'visited':0,'dead_prefixes':0,'repeated_derivative_nodes':0,
            'complete':False,'seconds':0.0,'forced_completions':0,'use_forced_completion':True,'scope':'all monic integer real-rooted polynomials; multiplicities allowed'}

def intervals(p):
    rr,_=legacy.bracket(p)
    if rr is not None:return rr,False
    # Independently handle the case the old factor generator correctly rejects
    # for its squarefree scope. For full spectra this case cannot be discarded.
    iv=sp.Poly.from_list(p,X).intervals(eps=sp.Rational(1,legacy.DEN))
    if sum(m for _,m in iv)!=len(p)-1:return None,False
    rr=[]
    for (a,b),m in iv:
        ab=(int(sp.floor(a*legacy.DEN)),int(sp.ceiling(b*legacy.DEN)))
        rr.extend([ab]*m)
    return rr,any(m>1 for _,m in iv)

def forced_completion(n:int,pre:list[int],cur:list[int]):
    """A repeated root of an intermediate derivative forces at most ONE full P.

    If the j-th normalized derivative has root multiplicity m>=2, successive
    Rolle interlacing forces multiplicity n-j+m in P. The forced factor has
    degree >=n-j+2; the remaining quotient is uniquely fixed by the prefix.
    """
    j=len(pre)-1;F=sp.Poly(1,X)
    for R,m in sp.Poly.from_list(cur,X).sqf_list()[1]:
        if m<2:continue
        R=R.monic()
        if any(a.q!=1 for a in R.all_coeffs()):return None
        F*=R**(n-j+m)
    if F.degree()>n:return None
    k=n-F.degree();assert k<=j-2
    fc=list(map(int,F.all_coeffs()));q=[1]
    for l in range(1,k+1):
        q.append(pre[l]-sum(fc[i]*q[l-i] for i in range(1,min(l,len(fc)-1)+1)))
    P=F*sp.Poly.from_list(q,X);ans=list(map(int,P.all_coeffs()))
    if ans[:len(pre)]!=pre:return None
    iv=P.intervals()
    return ans if sum(m for _,m in iv)==n else None

def children(n:int,pre:list[int],force:bool=True):
    j=len(pre)-1
    cur=[a*comb(n-i,j-i) for i,a in enumerate(pre)]
    rr,repeated=intervals(cur)
    if rr is None:return 'dead',[],repeated
    if j==n:return 'leaf',[pre],repeated
    if repeated and force:
        P=forced_completion(n,pre,cur)
        return ('forced',[P],repeated) if P is not None else ('dead',[],repeated)
    k=j+1;U=[a*comb(n-i,k-i) for i,a in enumerate(pre)]+[0]
    lows=[];ups=[]
    for i,ab in enumerate(rr,1):
        lo,hi,dp=legacy.integer_critical_bounds(U,ab)
        if (k-i)%2==0:lows.append(-(hi//dp))
        else:ups.append((-lo)//dp)
    assert lows and ups
    L=max(lows);R=min(ups)
    return 'branch',[pre+[a] for a in range(L,R+1)],repeated

def advance(state:dict,node_budget:int=1000,seconds:float=10.0) -> dict:
    if node_budget<0 or seconds<0:raise ValueError('Negative budget')
    st=time.monotonic();done=0
    while state['pending'] and done<node_budget and time.monotonic()-st<seconds:
        # Do not remove the current prefix until its processing succeeds.
        pre=state['pending'][-1]
        kind,ch,rep=children(state['degree'],pre,state.get('use_forced_completion',True))
        state['pending'].pop();state['visited']+=1;done+=1
        state['repeated_derivative_nodes']+=int(rep)
        if kind=='dead':state['dead_prefixes']+=1
        elif kind in ('leaf','forced'):
            state['leaves'].append(ch[0])
            if kind=='forced':state['forced_completions']=state.get('forced_completions',0)+1
        else:state['pending'].extend(reversed(ch))
    state['complete']=not state['pending'];state['seconds']+=time.monotonic()-st
    state['pending_sha256']=digest(state['pending']);state['leaves_sha256']=digest(state['leaves'])
    return state

def contains(pre:list[int],poly:list[int]) -> bool:return poly[:len(pre)]==pre

def locate(state:dict,poly:list[int]) -> str:
    if poly in state['leaves']:return 'emitted'
    if any(contains(p,poly) for p in state['pending']):return 'OPEN_PREFIX'
    return 'not_in_this_domain_or_rejected'

def matrix_polynomial(G,shift:int=8):
    """Exact nonzero eigenvalue polynomial of G/2 shifted by shift."""
    A=sp.Matrix(G);r=A.rank();t=sp.Symbol('t')
    f=sp.Poly(A.charpoly(t).as_expr(),t)
    q=sp.exquo(f,sp.Poly(t**(len(G)-r),t))
    P=sp.Poly(sp.expand(q.as_expr().subs(t,2*(X+shift))/2**r),X)
    return P

def interlacing_screen(G,polys:list[list[int]],pending:list[list[int]],shift:int=8):
    """Conservative exact principal-submatrix eigenvalue test.

    A polynomial is rejected only by DISJOINT rational isolating intervals.
    An unresolved prefix is always retained as a wildcard, never dropped just
    because the emitted finite list is empty. No claim of sufficient conditions.
    """
    A=sp.Matrix(G);cp=sp.Poly(A.charpoly(X).as_expr(),X)
    core=[]
    for (a,b),m in cp.intervals(eps=sp.Rational(1,10**8)):
        if a==b==0:continue
        core.extend([(a,b)]*m)
    core.reverse();kept=[];rejected=[]
    for p in polys:
        roots=[]
        for (a,b),m in sp.Poly.from_list(p,X).intervals(eps=sp.Rational(1,10**8)):
            roots.extend([(2*(a+shift),2*(b+shift))]*m)
        roots.reverse()
        if len(core)>len(roots) or any(a>d for (a,b),(c,d) in zip(core,roots)):
            rejected.append(p)
        else:kept.append(p)
    return {'emitted_kept':kept,'emitted_rejected':rejected,
            'unresolved_prefixes':pending,'has_unresolved_spectral_wildcard':bool(pending),
            'empty_certified':not kept and not pending}

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--state',type=Path,default=HERE/'spectrum-checkpoint.json');ap.add_argument('--nodes',type=int,default=1000);ap.add_argument('--seconds',type=float,default=10);a=ap.parse_args()
    s=json.loads(a.state.read_text()) if a.state.exists() else init(18,1,21)
    advance(s,a.nodes,a.seconds);a.state.write_text(json.dumps(s,indent=2)+'\n')
    print(json.dumps({k:v for k,v in s.items() if k not in ('pending','leaves')}|{'pending_count':len(s['pending']),'emitted_count':len(s['leaves'])}),flush=True)
