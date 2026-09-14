"""Independent small-domain, endpoint-table, and Gram-arithmetic controls.

The optional 464205-row table is a cross-check, NOT the default coverage input.
No high-order full-spectrum regeneration is asserted by this audit.
"""
from fractions import Fraction as F
from itertools import product
from math import comb,isqrt
from collections import Counter
from pathlib import Path
import json,gzip,hashlib,sys
import spectrum,geometry

HERE=Path(__file__).resolve().parent

def powers(p, upto):
    n=len(p)-1;s=[n]
    for k in range(1,upto+1):
        v=sum(p[j]*s[k-j] for j in range(1,min(k,n)+1) if j<k)
        if k<=n:v+=k*p[k]
        s.append(-v)
    return s

def hermite_real(p):
    n=len(p)-1;s=powers(p,2*n-2)
    try:geometry.rational_basis([[s[i+j] for j in range(n)] for i in range(n)])
    except ValueError:return False
    return True

def box(n,T,Q):
    # Cauchy + Maclaurin applied to the nonnegative squared roots.
    B=[isqrt(comb(n,k)**2*Q**k//n**k) for k in range(3,n+1)]
    out=[];tested=0
    for tail in product(*(range(-b,b+1) for b in B)):
        p=[1,-T,(T*T-Q)//2,*tail];tested+=1
        if hermite_real(p):out.append(p)
    return sorted(out),tested,B

def small_domains():
    out=[]
    for n,T,Q in [(3,0,0),(3,1,3),(4,2,4),(4,0,4),(5,1,7)]:
        a=Counter();b=Counter();pre=[1,-T,(T*T-Q)//2]
        yes=spectrum.enumerate_prefix(n,pre,a,True)
        no=spectrum.enumerate_prefix(n,pre,b,False)
        direct,tested,bounds=box(n,T,Q)
        geometry.require(yes==no==direct,'small-domain coverage mismatch')
        out.append({'degree':n,'trace':T,'square_trace':Q,'polynomials':len(yes),'forced_nodes':a['nodes'],'unforced_nodes':b['nodes'],'independent_box_tests':tested,'tail_bounds':bounds})
    return out

def endpoint_controls(record):
    p=[p for r in record['prefixes'] for p in r['polynomials']]
    geometry.require(all(hermite_real(x) and powers(x,2)==[18,1,21] for x in p),'endpoint arithmetic')
    geometry.require(125<144 and 21**3<97**2,'rational cubic bounds')
    # Only an explicit odd m=11 unit-cofactor consequence is used here.
    m=11;energy=F(24*m)+F((16*m)**2,82)
    geometry.require(4*(16*m)-energy==F(2552,41)>0,'unit-projector contradiction')
    # Frame eigenvalues at the remaining equality spectrum are 8,16,18.
    geometry.require(8+16*12+18*5==290 and 8**2+12*16**2+5*18**2==4756,'equality spectrum')
    geometry.require(8+18*4==80<82,'integer-normal equality contradiction')
    return {'independent_hermite_leaf_tests':len(p),'odd_unit_multiplicity':m,'projection_energy_upper':str(energy),'strict_gap':str(4*16*m-energy),'normal_equality_upper':80,'required_line_frame_energy':82}

def full_table(path,record):
    raw=gzip.decompress(Path(path).read_bytes());ps=json.loads(raw)
    geometry.require(hashlib.sha256(raw).hexdigest()=='d4d6ff3565f300616834bf1cb5ad5b61721d9309141e4abef80040923dda5fa7','unrecognized basic table')
    geometry.require(len(ps)==464205 and ps==sorted(ps) and len({tuple(p) for p in ps})==len(ps),'table size/order')
    tail=[p for p in ps if p[3]>=28]
    expected=sorted(p for r in record['prefixes'] for p in r['polynomials'])
    geometry.require(tail==expected,'full-table endpoint mismatch')
    def ev(p,x):
        v=0
        for a in p:v=v*x+a
        return v
    bad=[i for i,p in enumerate(ps) if ev(p,-4)<=0]
    geometry.require([ps[i] for i in bad]==sorted(record['endpoint_polynomials']),'table crossing mismatch')
    return {'rows':len(ps),'raw_sha256':hashlib.sha256(raw).hexdigest(),'endpoint_ids':bad,'generator_rerun':False,'scope':'optional cross-check only'}

def known_control():
    sys.path.insert(0,str(HERE.parent/'route-review-2026-09-12'))
    import construction,exact,completion
    W,G=construction.build();B=exact.submatrix(G,construction.BASIS);V,C,D,A=completion.sphere(B);lookup={tuple(v):i for i,v in enumerate(V)}
    ids={}
    for j in range(57):
        if j in construction.BASIS:continue
        h=[G[i][j] for i in construction.BASIS];h=[x*h[0] for x in h];ids[j]=lookup[tuple(h)]
    mask=(1<<len(V))-1
    for j in construction.EXTRA_CORE:mask &= A[ids[j]]
    allowed=[i for i in range(len(V)) if mask>>i&1];adj,order=completion.reorder(A,allowed)
    seed=[order.index(i) for j,i in ids.items() if j not in construction.EXTRA_CORE]
    best,nodes=completion.maximum_clique(adj,seed)
    geometry.require(len(best)==33 and len(adj)==99,'known fixed-core control')
    return {'actual_lines':57,'rank':18,'basis_positions':len(V),'fixed_core':24,'graph':99,'maximum_extension':33,'nodes':nodes,'frame_floor_or_minimum_exception_hypothesis_imposed':False}

def damage_controls():
    import tempfile,copy
    base=json.loads((HERE/'rank-example.json').read_text());tests=[]
    a=copy.deepcopy(base);a['scope']['target']=57;tests.append(('wrong_target_scope',a))
    a=copy.deepcopy(base);a['scope']['labels']=[0,1,2];tests.append(('wrong_labels',a))
    a=copy.deepcopy(base);a['gram'][0][0]=4;tests.append(('wrong_norm',a))
    a=copy.deepcopy(base);a['gram'][8][9]=0;tests.append(('wrong_pair_sign',a))
    a=copy.deepcopy(base);a['gram'][8][9]*=-1;tests.append(('asymmetric_gram',a))
    a=copy.deepcopy(base);a['gram']=[r[:-1] for r in a['gram'][:-1]];tests.append(('incomplete_core',a))
    rejected=[]
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/'bad.json'
        for name,x in tests:
            p.write_text(json.dumps(x))
            try:geometry.rank_terminal(True,p)
            except (ValueError,IndexError):rejected.append(name)
            else:raise ValueError('Corrupt terminal input accepted: '+name)
    # An independent three-vector Gram with strict pair minors need not be
    # singular: all eight sign choices test the exact missing determinant.
    determinants=[]
    for x,y,z in product((-4,4),repeat=3):
        det=8**3+2*x*y*z-8*(x*x+y*y+z*z)
        geometry.require(det==(0 if x*y*z<0 else 256),'three-residual determinant')
        determinants.append(det)
    return {'rejected':rejected,'strict_pair_triple_controls':len(determinants),'nonsingular_controls':sum(x>0 for x in determinants)}

def run(record,table=None):
    p=geometry.rank_terminal(False);a=geometry.rank_terminal(True)
    geometry.require(p==a,'independent residual-simplex mismatch')
    n=geometry.root_normal_control(False);na=geometry.root_normal_control(True)
    geometry.require(n==na,'independent normal alphabet mismatch')
    out={'small_domains':small_domains(),'endpoint_controls':endpoint_controls(record),'independent_terminal':a,'independent_normals':na,'known_control':known_control(),'damage_controls':damage_controls()}
    if table:out['full_table']=full_table(table,record)
    return out
