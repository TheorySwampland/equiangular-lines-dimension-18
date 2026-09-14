"""Independent Fraction/Gray/direct-Gram verification of the singleton cover.

All sign columns and all signed common completions are rebuilt. The checker
uses the separately established minimum-(2,1,1) theorem only to rule out two
exceptions in one cell. It does not call producer projection, block, or DFS code.
"""
from pathlib import Path
import sys,itertools,json,gzip,time,hashlib
from collections import Counter
from math import comb
import numpy as np
import audit_kernel as ar


def labels_and_counts(K,H):
    cs,base,E,good=ar.counts(K,H);labs=np.full((len(H),len(cs)),-1,np.int64)
    for a,(I,s) in enumerate(cs):
        fixed=[]
        for j in range(len(K)):
            col=[s[k]*int(K[I[k],j]) for k in range(5)]
            z=sum(col)
            if abs(z)==3:fixed.append(next(k for k,x in enumerate(col) if x*z<0))
        for j in range(len(H)):
            col=[s[k]*int(H[j,I[k]]) for k in range(5)];z=sum(col)
            if abs(z)==3:
                lab=next(k for k,x in enumerate(col) if x*z<0);labs[j,a]=lab
                if lab in fixed:good[j]=False
    return cs,base,E,good,labs


def no_repeat(K):
    for I,s in ar.cores(K):
        seen=set()
        for j in range(len(K)):
            col=[s[k]*int(K[I[k],j]) for k in range(5)];z=sum(col)
            if abs(z)==3:
                k=next(k for k,x in enumerate(col) if x*z<0)
                if k in seen:return False
                seen.add(k)
    return True


def isometries(K):
    """Independent bucket-product enumeration of checked anchor symmetries."""
    n=len(K);out=[]
    for p4 in itertools.permutations(range(4)):
        a=list(p4)+[4]+[5+i for i in p4];sg=[1]+[int(K[a[0],j]) for j in a[1:]]
        target={};source={}
        for j in range(9,n):
            target.setdefault(tuple(map(int,K[:9,j])),[]).append(j)
            col=tuple(sg[i]*int(K[a[i],j])*int(K[a[0],j]) for i in range(9))
            source.setdefault(col,[]).append(j)
        if set(source)!=set(target) or any(len(source[k])!=len(target[k]) for k in target):continue
        keys=sorted(target)
        for perms in itertools.product(*(itertools.permutations(source[k]) for k in keys)):
            p=a+[0]*(n-9)
            for key,vv in zip(keys,perms):
                for j,v in zip(target[key],vv):p[j]=int(v)
            t=np.array(sg+[int(K[a[0],p[j]]) for j in range(9,n)],np.int64)
            if np.array_equal(t[:,None]*K[np.ix_(p,p)]*t[None,:],K):out.append((p,t))
    ar.require(out,'no identity isometry found');return out


def equivalent(A,B,autos,n):
    l=len(A)-n
    for p,t in autos:
        for q in itertools.permutations(range(l)):
            pp=p+[n+j for j in q];ss=np.r_[t,[int(A[p[0],n+j]) for j in q]]
            if np.array_equal(ss[:,None]*A[np.ix_(pp,pp)]*ss[None,:],B):return True
    return False


class Checker:
    def __init__(self):self.stats=Counter()
    def graph(self,K,Q,rec):
        cs,base,E,good,labs=labels_and_counts(K,Q['H']);adj=Q['adj'][:];n=len(adj)
        for i in range(n):
            for j in range(i):
                if adj[i]>>j&1 and any(labs[i,k]>=0 and labs[i,k]==labs[j,k] for k in range(len(cs))):
                    adj[i]&=~(1<<j);adj[j]&=~(1<<i)
                    self.stats['cell_edges_deleted']+=1
        ar.require(rec['vertices']==n and rec['adj_hash']==ar.digest([str(x) for x in adj]),'graph mismatch')
        marks={k:(sum(1<<int(i) for i in np.flatnonzero(E[:,k])),4-base[k]) for k in range(len(cs)) if base[k]<4}
        P=sum(1<<int(i) for i in np.flatnonzero(good));target=58-len(K)
        self.stats['cell_vertices_deleted']+=n-P.bit_count()
        def check(S,P,c):
            self.stats['clique_nodes']+=1;tag=c.get('kind')
            if tag=='color':
                nco=ar.verify_coloring(adj,P,c['classes']);ar.require(len(S)+nco<target,'bad total color bound');self.stats['color']+=1;return
            if tag in ('marked_color','force'):
                k=c['core'];ar.require(type(k)is int and k in marks,'unknown count constraint');M,need=marks[k];need-=sum(bool(M>>v&1) for v in S)
                ar.require(need>0,'count already fulfilled');R=P&M
                if tag=='marked_color':
                    nco=ar.verify_coloring(adj,R,c['classes']);ar.require(nco<need,'bad marked color bound');self.stats['marked_color']+=1;return
                ids=[i for i in range(n) if R>>i&1]
                expected=[T for T in itertools.combinations(ids,need) if all(adj[i]>>j&1 for i,j in itertools.combinations(T,2))]
                rows=c['children'];ar.require([tuple(row['vertices']) for row in rows]==expected,'missing forced clique')
                self.stats['force']+=1;self.stats['forced_children']+=len(rows)
                for T,row in zip(expected,rows):
                    R=P
                    for i in T:R&=adj[i]
                    check(S+T,R,row['proof'])
                return
            if tag=='branch':
                v=c['vertex'];ar.require(type(v)is int and P>>v&1,'bad binary pivot');self.stats['ordinary']+=1
                check(S+(v,),P&adj[v],c['include']);check(S,P&~(1<<v),c['exclude']);return
            raise ValueError('OPEN, witness, or unknown clique proof')
        check((),P,rec['proof'])
    def completions(self,K,P,ch):
        cs,base,E,good,labs=labels_and_counts(K,P['H']);k=ch['core'];l=ch['need']
        ar.require(type(k)is int and 0<=k<len(cs) and l==4-base[k] and l in (1,2,3),'incorrect required count')
        group=np.flatnonzero(good&E[:,k]).tolist();ar.require(group==ch['group'],'lost sign column')
        q=P['V'][group]@P['C']@P['V'][group].T;d=P['d'][group];pairs=list(itertools.combinations(range(l),2));raw=[];valid=[]
        for J in itertools.combinations_with_replacement(range(len(group)),l):
            for signs in itertools.product((-1,1),repeat=len(pairs)):
                R=[[int(d[J[i]]) if i==j else 0 for j in range(l)] for i in range(l)];T=np.eye(l,dtype=np.int64)*5
                for (i,j),s in zip(pairs,signs):R[i][j]=R[j][i]=s*P['D']-int(q[J[i],J[j]]);T[i,j]=T[j,i]=s
                self.stats['raw_signed_tests']+=1;r=ar.rank_psd(R)
                if r is None or r+P['rank']>18:continue
                I=[group[j] for j in J];H=P['H'][I];G=np.block([[K,H.T],[H,T]])
                b={'indices':I,'signs':list(signs),'gram':G};raw.append(b)
                if no_repeat(G):valid.append(b)
        return raw,valid
    def node(self,K,c):
        tag=c.get('kind');self.stats['geometry_nodes']+=1
        if tag=='double_exception':
            I=c['core'];s=c['signs'];v,w=c['vertices'];lab=c['label']
            ar.require(len(I)==5 and len(set(I))==5 and all(0<=i<len(K) for i in I),'invalid negative core')
            ar.require(all(s[i]*s[j]*K[I[i],I[j]]==-1 for i,j in itertools.combinations(range(5),2)),'not negative5')
            ar.require(v!=w and v not in I and w not in I and 0<=v<len(K) and 0<=w<len(K),'bad exception witnesses')
            for z in (v,w):
                col=[s[i]*int(K[I[i],z]) for i in range(5)];sm=sum(col)
                ar.require(abs(sm)==3 and col[lab]*sm<0,'not repeated exception cell')
            return
        if tag=='negative6':
            I=c['indices'];s=c['signs'];ar.require(len(I)==6 and len(set(I))==6 and all(0<=i<len(K) for i in I),'invalid six core')
            ar.require(all(s[i]*s[j]*K[I[i],I[j]]==-1 for i,j in itertools.combinations(range(6),2)),'not negative6');return
        P=ar.projections(K);self.stats['raw_signatures']+=P['raw'];self.stats['accepted_projections']+=len(P['V']);self.stats[f"rank_{P['rank']}"]+=1
        if tag=='graphs':
            ar.require(P['rank'] in (17,18),'graph used in higher residual dimension');gs=list(ar.graphs(P));rows=c['classes']
            ar.require([x['class'] for x in gs]==[x['class'] for x in rows],'missing square class')
            for Q,rec in zip(gs,rows):
                n=len(Q['adj']);self.stats['class_graphs']+=1;self.stats['class_vertices']+=n;self.stats['class_pairs']+=n*(n-1)//2
                self.graph(K,Q,rec)
            return
        ar.require(tag=='blocks','OPEN/witness/unknown geometric record');raw,valid=self.completions(K,P,c['choice'])
        ar.require(c['raw_count']==len(raw) and c['valid_count']==len(valid),'completion count mismatch')
        lookup={(tuple(x['indices']),tuple(x['signs'])):x for x in valid};reps=[]
        for ch in c['children']:
            key=tuple(ch['indices']),tuple(ch['signs']);ar.require(key in lookup,'not an actual completion');reps.append(lookup[key])
        ar.require(len({(tuple(x['indices']),tuple(x['signs'])) for x in reps})==len(reps),'duplicate representative')
        mapping=c['mapping'];ar.require(len(mapping)==len(valid),'missing completion mapping');autos=isometries(K)
        ar.require(len(autos)==c['auto_count'],'automorphism audit mismatch')
        for x,j in zip(valid,mapping):
            ar.require(type(j)is int and 0<=j<len(reps),'bad orbit pointer')
            ar.require(equivalent(x['gram'],reps[j]['gram'],autos,len(K)),'no actual signed Gram isometry')
        self.stats['raw_blocks']+=len(raw);self.stats['valid_blocks']+=len(valid);self.stats['representatives']+=len(reps)
        for x,ch in zip(reps,c['children']):self.node(x['gram'],ch['proof'])


def run(path,out=None):
    start=time.monotonic();b=json.loads(gzip.decompress(Path(path).read_bytes()))
    ar.require(b.get('schema')=='singleton-completion-v1' and b.get('minimum_exceptions')==4 and b.get('dimension')==18 and b.get('target')==58,'scope not certified')
    ar.require(b.get('requires_minimum_211_exclusion') is True,'missing theorem dependency')
    K=np.array(b['root'],np.int64);ar.require(np.array_equal(K,ar.independent_anchor(9)),'root is not the full nine-anchor domain')
    a=Checker();a.node(K,b['proof']);ans={'verified':True,'stats':dict(a.stats),'seconds':time.monotonic()-start,'certificate_sha256':ar.digest(b),'general_58_decided':False}
    if out:Path(out).write_text(json.dumps(ans,indent=2)+'\n')
    print('AUDIT',ans,flush=True);return ans

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('certificate');p.add_argument('--out');a=p.parse_args();run(a.certificate,a.out)
