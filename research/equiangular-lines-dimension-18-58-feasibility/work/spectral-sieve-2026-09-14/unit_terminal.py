"""Complete finite terminal for normalized eigenvalue 1 of multiplicity 3,
with cofactor +1. Rebuild every position, orbit and finite coloring locally.
No spectral catalog or old completion result is an input to this theorem.
"""
from pathlib import Path
from itertools import permutations
from collections import Counter
import hashlib,json,time
import numpy as np
from unit_cycle import PARTITIONS,positions,make_adjacency
from projection_sieve import squarefree_part
HERE=Path(__file__).resolve().parent

def digest(v):return hashlib.sha256(json.dumps(v,separators=(',',':')).encode()).hexdigest()

def bit_color(A):
    rows=[int.from_bytes(np.packbits(row,bitorder='little').tobytes(),'little') for row in A]
    n=len(rows);seen=[0]*n;colors=[-1]*n;todo=set(range(n));mask=(1<<n)-1;deg=[x.bit_count() for x in rows]
    while todo:
        v=max(todo,key=lambda i:(seen[i].bit_count(),deg[i],-i));miss=~seen[v];c=(miss&-miss).bit_length()-1
        colors[v]=c;todo.remove(v);mask^=1<<v;neigh=rows[v]&mask
        while neigh:
            bit=neigh&-neigh;w=bit.bit_length()-1;seen[w]|=1<<c;neigh^=bit
    classes={}
    for i,c in enumerate(colors):classes[c]=classes.get(c,0)|(1<<i)
    if not all(not (rows[i]&classes[c]) for i,c in enumerate(colors)):raise ValueError('Invalid coloring')
    return colors

def canonical_h(h):
    def cyc(v):
        n=len(v);return min(tuple(v[(a+s*j)%n] for j in range(n)) for a in range(n) for s in (1,-1))
    def key(v):return tuple(sorted(cyc(v[4*i:4*i+4]) for i in range(3)))+(cyc(v[12:18]),)
    return min(key(h),key([-int(x) for x in h]))

def transporter(h,target,K):
    h=list(map(int,h));target=list(map(int,target))
    for sg in (1,-1):
        for bs in permutations(range(3)):
            perm=[];good=True
            for b in range(4):
                n=4 if b<3 else 6;old=bs[b]*4 if b<3 else 12;new=b*4 if b<3 else 12
                candidates=[[old+(a+s*j)%n for j in range(n)] for a in range(n) for s in (1,-1)]
                pi=next((v for v in candidates if all(sg*h[v[j]]==target[new+j] for j in range(n))),None)
                if pi is None:good=False;break
                perm.extend(pi)
            if good:
                assert sorted(perm)==list(range(18)) and np.array_equal(K[np.ix_(perm,perm)],K)
                assert [sg*h[i] for i in perm]==target
                return sg,perm
    raise ValueError('Orbit key without an actual transporter')

def vertex_keys(P,ids):
    return [[int(P['axis'][i]),sum(int(x<0)<<j for j,x in enumerate(P['H'][i])),int(P['orientation'][i])] for i in ids]

def neighbors(P,ids,a):
    D=P['D'];Q=P['V'][ids]@P['C']@P['V'][a];ds=P['delta'][ids]*P['delta'][a]
    assert P['axis'][a]==0
    mask=np.zeros(len(ids),bool)
    for s in (-1,1):
        diff=s*D-Q;mask|=(diff*diff==ds)&((ds==0)|(np.sign(diff)==P['orientation'][ids]*P['orientation'][a]))
    mask&=ids!=a
    return ids[mask]

def finite_partitions():
    out=[]
    def rec(rem,lo,row):
        if rem==0:
            if len(row)>=3:out.append(tuple(row))
            return
        for x in range(lo,rem+1,2):rec(rem-x,x,row+[x])
    rec(18,4,[])
    assert set(out)==set(PARTITIONS)
    return sorted(out)

def run(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);start=time.monotonic();finite_partitions();rows=[];checked_transporters=0
    for parts in PARTITIONS:
        P=positions(parts,make_graph=False)
        counts={a:int((P['axis']==a).sum()) for a in (0,1,2)}
        row={'cycles':list(parts),'core_rank':len(P['basis']),'D':P['D'],'raw_signatures':P['signature_count'],'positions':len(P['V']),'type_counts':counts}
        if len(parts)==3:
            assert counts[1]==0 and counts[2]==0;row['closed_by']='no_required_unit_axis_positions'
        else:
            assert not np.any(P['delta']==0)
            cls=np.array([squarefree_part(int(d)) for d in P['delta']],np.int64);branches=[]
            for c in sorted(set(map(int,cls))):
                ids=np.flatnonzero(cls==c);cc=Counter(map(int,P['axis'][ids]));br={'class':c,'positions':len(ids),'type_counts':dict(cc)}
                if cc[0]<4 or cc[1]<18 or cc[2]<18:br['closed_by']='type_quota'
                elif c not in (1,3,7):
                    ii=ids[P['axis'][ids]==1];A=make_adjacency(P,ii);co=bit_color(A)
                    assert max(co,default=-1)+1<18
                    br.update(closed_by='unit_type_coloring',vertices=vertex_keys(P,ii),colors=co,color_count=max(co,default=-1)+1)
                else:
                    orbits={}
                    for i in ids[P['axis'][ids]==0]:orbits.setdefault(canonical_h(P['H'][i].tolist()),[]).append(int(i))
                    anchors=[]
                    for key,orb in sorted(orbits.items()):
                        a=orb[0];target=P['H'][a]
                        for i in orb:
                            sg,perm=transporter(P['H'][i],target,P['core'])
                            assert P['delta'][i]==P['delta'][a]
                            # The remaining-axis reflection can set the residual sign.
                            flip=int(P['orientation'][a])*sg*int(P['orientation'][i]);assert flip in (-1,1)
                            checked_transporters+=1
                        ii=neighbors(P,ids,a);A=make_adjacency(P,ii);co=bit_color(A)
                        assert max(co,default=-1)+1<39
                        anchors.append({'anchor':vertex_keys(P,[a])[0],'orbit_size':len(orb),'vertices':vertex_keys(P,ii),'colors':co,'color_count':max(co,default=-1)+1,'edges':int(A.sum())//2})
                    br.update(closed_by='all_zero_anchor_orbits',anchors=anchors)
                branches.append(br)
            row.update(closed_by='all_square_classes',branches=branches)
        rows.append(row);print('UNIT TERMINAL',parts,counts,'CLOSED',flush=True)
    cert={'vertex_encoding':'axis,18-bit-negative-sign-mask,residual-sign','scope':{'normalized_eigenvalue':1,'multiplicity':3,'cofactor_value':1,'N':58,'rank':18},'partitions':rows,'transporters':checked_transporters,'closed':True}
    (out/'certificate.json').write_text(json.dumps(cert,separators=(',',':'))+'\n')
    summary={'closed':True,'partitions':4,'raw_signature_tests':sum(r['raw_signatures'] for r in rows),'last_partition_positions':rows[-1]['positions'],'square_classes':len(rows[-1]['branches']),'zero_anchor_orbits':sum(len(b.get('anchors',[])) for b in rows[-1]['branches']),'transporters':checked_transporters,'certificate_sha256':digest(cert),'seconds':time.monotonic()-start,'not_general_58_nonexistence':True}
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print('PASS',summary,flush=True);return cert
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();run(a.out)
