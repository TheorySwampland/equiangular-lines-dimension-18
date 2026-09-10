"""Independent exact verification of the ID20 k=13,15 cycle exclusions.

No optimizer, previous spectrum list, or floating eigenvalue test is used.
The multinomial enumerator differs from the exploratory C++ depth-first search.
All quadratic forms and every PSD/rank test use integers or rationals.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product, permutations
from math import comb, factorial, lcm
from pathlib import Path
import hashlib, json, time
import numpy as np
import sympy as sp
P=Path(__file__).resolve().parent

def psd_rank(M):
    A=[[F(v) for v in row] for row in M.tolist()];rank=0
    for k in range(len(A)):
        q=A[k][k]
        if q<0:return False,None
        if q==0:
            if any(A[k][j] for j in range(k+1,len(A))):return False,None
            continue
        rank+=1
        for i in range(k+1,len(A)):
            for j in range(i,len(A)):
                A[i][j]=A[j][i]=A[i][j]-A[k][i]*A[k][j]/q
    return True,rank

@lru_cache(None)
def cycle_gram(n):
    A=sp.zeros(n)
    for i in range(n):A[i,(i+1)%n]=A[(i+1)%n,i]=1
    R=4*sp.eye(n)-2*A
    C=(R+sp.ones(n)/n).inv()-sp.ones(n)/n
    assert R*C==sp.eye(n)-sp.ones(n)/n and C*sp.ones(n,1)==sp.zeros(n,1)
    return R,C

@lru_cache(None)
def balanced_words(n):
    """Every word in +/-{1,2,3} of length n and vector sum zero, exactly once."""
    assert n%2==0
    out=[];word=[0]*n;symbols=(-1,1,-2,2,-3,3)
    def rec(i,counts):
        if i==n:out.append(tuple(word));return
        for j in range(6):
            if counts[j]:
                counts[j]-=1;word[i]=symbols[j];rec(i+1,counts);counts[j]+=1
    expected=0
    for p in range(n//2+1):
        for q in range(n//2-p+1):
            r=n//2-p-q;counts=[p,p,q,q,r,r]
            expected+=factorial(n)//(factorial(p)**2*factorial(q)**2*factorial(r)**2)
            rec(0,counts)
    assert len(out)==expected
    result=np.array(out,dtype=np.int8)
    return result

def vectors(labels):
    labels=np.asarray(labels)
    return np.eye(3,dtype=np.int64)[np.abs(labels)-1]*np.sign(labels)[...,None]

def psd3_batch(B):
    a,x,y,c,z,d=B.T
    det=a*c*d+2*x*y*z-a*z*z-c*y*y-d*x*x
    return (a>=0)&(c>=0)&(d>=0)&(a*c>=x*x)&(a*d>=y*y)&(c*d>=z*z)&(det>=0)

def psd3(b):
    a,x,y,c,z,d=b
    return min(a,c,d)>=0 and a*c>=x*x and a*d>=y*y and c*d>=z*z and a*c*d+2*x*y*z-a*z*z-c*y*y-d*x*x>=0

@lru_cache(None)
def component(n,dist=None):
    R,C=cycle_gram(n)
    ids=list(range(n)) if dist is None else [i for i in range(n) if i not in (0,dist)]
    H=C if dist is None else R.extract(ids,ids).inv()
    den=lcm(*(int(v.q) for v in H));Q=np.array(H*den,dtype=np.int64)
    labels=balanced_words(len(ids));energy_counts=Counter();passing=0
    mx=len(ids)**2*max(abs(int(v)) for v in Q.flat)
    # Bound all determinants of 3*den I-2E by six products of this size.
    bound=3*den+2*mx
    assert 6*bound**3<2**63
    for lo in range(0,len(labels),32768):
        V=vectors(labels[lo:lo+32768]);E=np.matmul(np.matmul(V.transpose(0,2,1),Q),V)
        k=E[:,(0,0,0,1,1,2),(0,1,2,1,2,2)]
        B=-2*k.copy();B[:,(0,3,5)]+=3*den
        good=psd3_batch(B);passing+=int(good.sum())
        u,c=np.unique(k[good],axis=0,return_counts=True)
        energy_counts.update({tuple(map(int,x)):int(v) for x,v in zip(u,c)})
    result={'cycle':n,'B_distance':dist,'D_vertices':ids,'denominator':den,'counts':energy_counts,'balanced':len(labels),'passing':passing,'bound':6*bound**3}
    # Independent cross-check with the complete exploratory C++ run, when supplied.
    path=P/(f'C{n}-full.json' if dist is None else f'C{n}-B0B{dist}.json')
    if path.exists():
        z=json.loads(path.read_text());assert z['balanced']==len(labels) and z['passed']==passing
        assert energy_counts==Counter({tuple(r['key']):r['multiplicity'] for r in z['rows']})
    return result

def scaled_keys(data,den):return {tuple(v*(den//data['denominator']) for v in k):c for k,c in data['counts'].items()}

def energy_combinations(parts,n,dist):
    rest=list(parts);rest.remove(n);ds=[component(n,dist)]+[component(k) for k in rest]
    den=lcm(2,*(z['denominator'] for z in ds));sets=[scaled_keys(z,den) for z in ds]
    target=(3*den//2,0,0,3*den//2,0,3*den//2);hits=[]
    if len(parts)==2:
        for a in sets[0]:
            b=tuple(t-x for t,x in zip(target,a))
            if b in sets[1]:hits.append((a,b))
        tested=len(sets[0])
    else:
        tested=0
        for keys in product(*sets):
            tested+=1;b=tuple(t-sum(k[j] for k in keys) for j,t in enumerate(target))
            if not psd3(b):continue
            if b[0]*b[3]!=b[1]**2 or b[0]*b[5]!=b[2]**2 or b[3]*b[5]!=b[4]**2:continue
            hits.append(keys)
    labeled=sum(np.prod([sets[j][k] for j,k in enumerate(row)],dtype=object) for row in hits)
    return ds,den,hits,{'parts':list(parts),'B_cycle':n,'B_distance':dist,'tested_energy_combinations':tested,'energy_solutions':len(hits),'balanced_label_solutions':int(labeled)}

def words_for_keys(data,den,wanted):
    n=data['cycle'];dist=data['B_distance'];ids=data['D_vertices'];R,C=cycle_gram(n)
    H=C if dist is None else R.extract(ids,ids).inv();Q=np.array(H*den,dtype=np.int64)
    labs=balanced_words(len(ids));V=vectors(labs);E=np.matmul(np.matmul(V.transpose(0,2,1),Q),V)
    keys=E[:,(0,0,0,1,1,2),(0,1,2,1,2,2)]
    out=defaultdict(list)
    for lab,key in zip(labs,keys):
        k=tuple(map(int,key))
        if k in wanted:
            full=np.zeros(n,dtype=np.int8);full[ids]=lab;out[k].append(full)
    return out

def automorphisms(parts,dist):
    groups=[];offset=0
    for j,n in enumerate(parts):
        pp=[]
        for sg in (-1,1):
            for t in range(n):
                p=tuple((sg*i+t)%n for i in range(n))
                if j==0 and {p[0],p[dist]}!={0,dist}:continue
                pp.append(tuple(v+offset for v in p))
        groups.append(pp);offset+=n
    out=[tuple(sum((list(v) for v in row),[])) for row in product(*groups)]
    if parts[1]==parts[2]:
        n0,n1,_=parts;swap=list(range(14));swap[n0:n0+n1]=range(n0+n1,14);swap[n0+n1:]=range(n0,n0+n1)
        out+= [tuple(swap[i] for i in p) for p in out[:]]
    A=np.array(sp.diag(*[cycle_gram(n)[0] for n in parts]),dtype=np.int64)
    for p in out:assert np.array_equal(A,A[np.ix_(p,p)]) and {p[0],p[dist]}=={0,dist}
    return out

def core_geometries(ds,den,hits):
    parts=[d['cycle'] for d in ds];dist=ds[0]['B_distance'];wanted=[{row[j] for row in hits} for j in range(3)]
    words=[words_for_keys(d,den,w) for d,w in zip(ds,wanted)];grams={};labeled=0
    for ks in hits:
        for chunks in product(*[words[j][k] for j,k in enumerate(ks)]):
            lab=np.concatenate(chunks);W=np.zeros((14,3),dtype=np.int64)
            idx=np.flatnonzero(lab);W[idx]=vectors(lab[idx]);key=tuple(map(int,(W@W.T).ravel()))
            grams.setdefault(key,lab.tolist());labeled+=1
    perms=automorphisms(parts,dist);orbits={}
    for key,lab in grams.items():
        G=np.array(key,dtype=np.int64).reshape(14,14)
        canonical=min(tuple(map(int,G[np.ix_(p,p)].ravel())) for p in perms)
        orbits.setdefault(canonical,lab)
    R=sp.diag(*[cycle_gram(n)[0] for n in parts]);b=sp.zeros(14,1);b[0]=1;b[dist]=-1
    results=[]
    for key,lab in orbits.items():
        # Verify the chosen representative itself, not the canonical relabeling.
        W=sp.zeros(14,3)
        for i,a in enumerate(lab):
            if a:W[i,abs(a)-1]=1 if a>0 else -1
        Z=R-sp.Rational(2,3)*W*W.T-2*b*b.T;positive,rank=psd_rank(Z)
        results.append({'labels':lab,'PSD':positive,'rank':rank,'allowed':positive and rank<=8})
    return {'parts':parts,'B_distance':dist,'labeled_solutions':labeled,'different_root_Grams':len(grams),'automorphisms':len(perms),'orbits':results}

def external_check():
    parts=(4,6,4);labs=[0,-3,0,3,-1,2,-3,1,-2,3,-1,-2,1,2]
    R=sp.diag(*[cycle_gram(n)[0] for n in parts]);W=sp.zeros(14,3)
    for i,a in enumerate(labs):
        if a:W[i,abs(a)-1]=1 if a>0 else -1
    b=sp.zeros(14,1);b[0]=1;b[2]=-1
    Z=R-sp.Rational(2,3)*W*W.T-2*b*b.T;assert psd_rank(Z)==(True,8)
    # An independently specified principal basis and exact inverse.
    inds=[0,1,4,5,6,7,8,10];A=Z.extract(inds,inds);AI=A.inv();C=Z[:,inds]*AI
    assert C*A*C.T==Z
    sigmas=[]
    for n in parts:
        ss=[]
        for neg in combinations(range(n),n//2):
            v=[1]*n
            for i in neg:v[i]=-1
            ss.append(v)
        sigmas.append(ss)
    table=[];tested=0;inside_total=0
    for axis in range(3):
        for sign in (-1,1):
            u=sp.zeros(3,1);u[axis]=sign
            for q in range(-2,3):
                energies=[]
                for chunks in product(*sigmas):
                    sv=sum(chunks,[])
                    if sv[0]!=1:continue
                    tested+=1;t=sp.Matrix(sv)-W*u/3-b*q;v=t.extract(inds,[0])
                    if C*v!=t:continue
                    energy=(v.T*AI*v)[0];energies.append(energy)
                if energies:
                    inside_total+=len(energies);assert min(energies)>sp.Rational(4,3)
                    table.append({'axis':axis+1,'sign':sign,'q':q,'range_compatible':len(energies),'norm_min':str(min(energies)),'norm_max':str(max(energies))})
    assert tested==10800 and inside_total==32
    return {'representative_labels':labs,'basis':inds,'Z_scaled_3':list(map(list,(3*Z).tolist())),'tested_A_labels':tested,'range_compatible':inside_total,'minimum_required_13_norm':'11/6','actual_A_13_norm':'4/3','table':table,'A_extension_exists':False}

def run():
    start=time.monotonic();s15=[component(6),component(4)]
    maxima=[max(F(k[0]+k[3]+k[5],d['denominator']) for k in d['counts']) for d in s15]
    assert maxima==[F(9,4),F(1)] and maxima[0]+2*maxima[1]<F(9,2)
    rows=[];cores=[]
    for parts in [(10,4),(8,6),(6,4,4)]:
        for n in sorted(set(parts)):
            for dist in range(1,n//2+1):
                ds,den,hits,row=energy_combinations(parts,n,dist);rows.append(row)
                if hits:cores.append(core_geometries(ds,den,hits))
    assert len(rows)==19 and len(cores)==2
    assert sorted((c['parts'][0],c['B_distance'],len(c['orbits'])) for c in cores)==[(4,2,1),(6,1,1)]
    assert sum(r['allowed'] for c in cores for r in c['orbits'])==1
    ext=external_check()
    components=[]
    for (n,dist) in [(4,None),(6,None),(8,None),(10,None)]+[(n,j) for n in (4,6,8,10) for j in range(1,n//2+1)]:
        d=component(n,dist);components.append({'cycle':n,'B_distance':dist,'balanced_words':d['balanced'],'passing_words':d['passing'],'distinct_energy_matrices':len(d['counts']),'maximum_trace':str(max(F(k[0]+k[3]+k[5],d['denominator']) for k in d['counts'])),'int64_bound':d['bound']})
    result={'verified':True,'scope':'ID20 parameters k=13 and k=15, conditional on the proved axis lemma; no complete parent exclusion',
        'k15_trace_upper':'17/4','k15_trace_required':'9/2','k13_core_count_cases':rows,'core_geometry_orbits':cores,
        'external_test':ext,'component_recounts':components,'seconds':time.monotonic()-start}
    (P/'cycle-verification.json').write_text(json.dumps(result,indent=2,default=int)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('external_test','component_recounts')},indent=2));return result
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Do not disable assertions')
    run()
