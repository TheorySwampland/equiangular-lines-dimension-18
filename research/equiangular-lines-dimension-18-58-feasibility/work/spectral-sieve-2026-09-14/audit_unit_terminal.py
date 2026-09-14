"""Independent cycle-coordinate audit. No core inverse or square-difference
predicate is imported. Balanced cyclic differences give all rational projections.
Every certificate graph entry is checked with unbounded integer dot products.
"""
from pathlib import Path
from itertools import combinations,product
from math import lcm,isqrt
from collections import Counter,deque
import hashlib,json,time,sys
HERE=Path(__file__).resolve().parent

def sf(n):
    p=2;s=1
    while p*p<=n:
        e=0
        while n%p==0:n//=p;e+=1
        if e%2:s*=p
        p+=1
    return s*n

def key(v):
    a,h,e=map(int,v)
    if a not in (0,1,2) or not 0<=h<2**18 or e not in (-1,1):raise ValueError('Invalid vertex encoding')
    return a,tuple(1-2*((h>>i)&1) for i in range(18)),e

def build(parts):
    L=lcm(*parts);D=2*L*L;components=[]
    for n in parts:
        rows=[]
        for neg in combinations(range(n),n//2):
            h=[-1 if i in neg else 1 for i in range(n)];u=[0]
            for b in h[:-1]:u.append(u[-1]-b)
            assert u[-1]-h[-1]==0
            w=[L*x-(L//n)*sum(u) for x in u]
            assert sum(w)==0 and all(w[i]-w[(i+1)%n]==L*h[i] for i in range(n))
            rows.append((h,w))
        components.append(rows)
    out={};raw=0;codim=len(parts)-3
    for tup in product(*components):
        raw+=1;h=tuple(v for r,w in tup for v in r);w=tuple(v for r,z in tup for v in z);norm=sum(x*x for x in w)
        for axis,g in ((1,4),(2,4),(0,5)):
            if axis==0 and h[0]<0:continue
            delta=g*D-norm
            if delta<0 or (codim==0 and delta):continue
            for e in ((1,) if delta==0 else (1,-1)):
                v=(axis,h,e)
                assert v not in out;out[v]=(w,delta)
    return out,D,raw

def numer(v,u,data,D):
    w,d=data[v];z,e=data[u];prod=d*e;r=isqrt(prod)
    if r*r!=prod:return None
    return sum(x*y for x,y in zip(w,z))+v[2]*u[2]*r+D*int(v[0]==u[0] and v[0]!=0)

def perms():
    out=[]
    for start,n in ((0,4),(4,4),(8,4),(12,6)):
        for orient in (1,-1):
            a=list(range(18))
            for i in range(n):a[start+i]=start+((i+1)%n if orient==1 else (-i)%n)
            out.append(a)
    for a,b in ((0,4),(4,8)):
        p=list(range(18))
        for i in range(4):p[a+i]=b+i;p[b+i]=a+i
        out.append(p)
    return out

def orbit(v,universe):
    todo=[v];seen={v}
    while todo:
        a,h,e=todo.pop();children=[(a,h,-e)]
        for p in perms():
            hh=tuple(h[i] for i in p);sg=hh[0];hh=tuple(sg*x for x in hh)
            children.append((a,hh,sg*e))
        for w in children:
            if w not in universe:raise ValueError('Coordinate symmetry leaves candidate set')
            if w not in seen:seen.add(w);todo.append(w)
    return seen

def color_check(vertices,colors,data,D):
    if len(vertices)!=len(colors) or len(set(vertices))!=len(vertices):raise ValueError('Invalid vertex list')
    if any(not isinstance(c,int) or c<0 for c in colors):raise ValueError('Invalid color')
    edges=0;tests=0
    for i,v in enumerate(vertices):
        assert numer(v,v,data,D)==5*D
        for j in range(i):
            tests+=1;z=numer(v,vertices[j],data,D)
            if z is not None and abs(z)==D:
                edges+=1
                if colors[i]==colors[j]:raise ValueError('Monochromatic actual pair')
    return edges,tests

def run(certificate,out):
    start=time.monotonic();cert=json.loads(Path(certificate).read_text());assert cert['vertex_encoding']=='axis,18-bit-negative-sign-mask,residual-sign';assert cert['scope']=={'normalized_eigenvalue':1,'multiplicity':3,'cofactor_value':1,'N':58,'rank':18}
    expected={(4,4,10),(4,6,8),(6,6,6),(4,4,4,6)}
    assert {tuple(r['cycles']) for r in cert['partitions']}==expected and len(cert['partitions'])==4
    pair_tests=0;rows=[];orbits=0;orbit_positions=0;negative_test=False
    for row in cert['partitions']:
        part=tuple(row['cycles']);data,D,raw=build(part);counts=Counter(v[0] for v in data)
        assert len(data)==row['positions'] and dict(counts)=={int(k):v for k,v in row['type_counts'].items() if v}
        if len(part)==3:
            assert counts[1]==counts[2]==0
            rows.append({'partition':list(part),'balanced_signature_product':raw,'positions':len(data)});continue
        assert all(d>0 for w,d in data.values())
        classes={}
        for v,(w,d) in data.items():
            a,b=divmod(d*row['D'],D);assert b==0
            classes[v]=sf(a)
        assert set(classes.values())=={b['class'] for b in row['branches']}
        for br in row['branches']:
            c=br['class'];universe={v for v in data if classes[v]==c};cc=Counter(v[0] for v in universe)
            assert len(universe)==br['positions'] and dict(cc)=={int(k):v for k,v in br['type_counts'].items()}
            if br['closed_by']=='type_quota':assert cc[0]<4 or cc[1]<18 or cc[2]<18
            elif br['closed_by']=='unit_type_coloring':
                vertices=list(map(key,br['vertices']));assert set(vertices)=={v for v in universe if v[0]==1}
                e,t=color_check(vertices,br['colors'],data,D);pair_tests+=t;assert max(br['colors'],default=-1)+1<18
            elif br['closed_by']=='all_zero_anchor_orbits':
                covered=set();zeros={v for v in universe if v[0]==0}
                for anchor in br['anchors']:
                    a=key(anchor['anchor']);assert a in zeros
                    orb=orbit(a,zeros);assert not covered&orb and len(orb)==anchor['orbit_size'];covered|=orb;orbits+=1;orbit_positions+=len(orb)
                    vertices=list(map(key,anchor['vertices']))
                    neigh={v for v in universe if v!=a and (z:=numer(a,v,data,D)) is not None and abs(z)==D}
                    assert set(vertices)==neigh
                    e,t=color_check(vertices,anchor['colors'],data,D);pair_tests+=t
                    assert e==anchor['edges'] and max(anchor['colors'],default=-1)+1<39
                    if not negative_test and e:
                        try:color_check(vertices,[0]*len(vertices),data,D)
                        except ValueError:negative_test=True
                        else:raise AssertionError('Damaged coloring accepted')
                assert covered==zeros
            else:raise ValueError('Unknown closure reason')
        rows.append({'partition':list(part),'balanced_signature_product':raw,'positions':len(data),'square_classes':len(row['branches'])})
    assert negative_test
    ans={'independent_coordinates':True,'inverse_matrix_used':False,'whole_graph_entry_pairs':pair_tests,'zero_anchor_orbits':orbits,'zero_positions_covered':orbit_positions,'partitions':rows,'damaged_coloring_rejected':True,'seconds':time.monotonic()-start}
    Path(out).write_text(json.dumps(ans,indent=2)+'\n');print('INDEPENDENT UNIT PASS',ans,flush=True);return ans
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser();a.add_argument('certificate',type=Path);a.add_argument('out',type=Path);v=a.parse_args();run(v.certificate,v.out)
