"""Bounded exact common-Gram search in the global minimum-four branch.

The additional exclusion of repeated exception cells is conditional on the
published (2,1,1) minimum-core theorem and the elementary exception shape bound.
No time or node limit is an exclusion. Every omitted subtree is explicitly OPEN.
"""
from pathlib import Path
import sys,time,json,gzip
from collections import Counter
from math import comb
import numpy as np
import kernel as g
from symmetry import double_exception,signed_autos,canon_block
import clique as old


def cells(K,H):
    cs,Z,base,E,good=g.marks(K,H)
    labels=[]
    for k,(I,s) in enumerate(cs):
        fixed=K[list(I),:]*np.array(s)[:,None];tot=fixed.sum(axis=0)
        fixed_labels={int(np.flatnonzero(fixed[:,j]*tot[j]<0)[0]) for j in np.flatnonzero(abs(tot)==3)}
        vals=H[:,I]*np.array(s)[None,:];sums=vals.sum(axis=1)
        labs=np.full(len(H),-1,np.int64)
        ix=np.flatnonzero(abs(sums)==3)
        if len(ix):labs[ix]=np.argmax(vals[ix]*sums[ix,None]<0,axis=1)
        good &= ~np.isin(labs,list(fixed_labels))
        labels.append(labs)
    return cs,base,E,good,np.array(labels).T


def choose(K,P):
    cs,base,E,good,lab=cells(K,P['H']); choices=[]
    for k,c in enumerate(base):
        need=4-int(c)
        if need not in (1,2,3):continue
        group=np.flatnonzero(E[:,k]&good).tolist()
        choices.append((comb(len(group)+need-1,need)*2**(need*(need-1)//2),k,need,group))
    if not choices:return None
    _,k,l,group=min(choices)
    return {'core':k,'need':l,'group':group}


def blocks(K,P,ch):
    allb=g.block_list(K,P,ch);valid=[];reject=[]
    for b in allb:
        d=double_exception(b['gram'])
        if d:reject.append(d)
        else:valid.append(b)
    a=signed_autos(K);reps=[];keys={};mapping=[]
    for b in valid:
        key,_=canon_block(K,b['gram'],a)
        if key not in keys:keys[key]=len(reps);reps.append(b)
        mapping.append(keys[key])
    return reps,{'raw_count':len(allb),'valid_count':len(valid),'mapping':mapping,'auto_count':len(a)}


def refine(K,Q):
    cs,base,E,good,labs=cells(K,Q['H']);A=Q['A'].copy()
    # Vertex deletion uses the fixed occupied cells; edge deletion uses mutual
    # occupation of the same exceptional cell of the same negative-five core.
    for k in range(labs.shape[1]):
        for c in range(5):
            ix=np.flatnonzero(labs[:,k]==c)
            A[np.ix_(ix,ix)]=False
    adj=[sum(1<<int(j) for j in np.flatnonzero(r)) for r in A]
    marks=[]
    for k,c in enumerate(base):
        if c<4:marks.append((sum(1<<int(j) for j in np.flatnonzero(E[:,k])),4-int(c),k))
    allowed=sum(1<<int(j) for j in np.flatnonzero(good))
    return adj,allowed,marks

class Engine:
    def __init__(self,limit=2000,graphlimit=20000,seconds=240):
        self.limit=limit;self.graphlimit=graphlimit;self.seconds=seconds
        self.stats=Counter();self.start=time.monotonic()
    def solve(self,K,path=()):
        if self.stats['geometry_nodes']>=self.limit or time.monotonic()-self.start>self.seconds:
            return {'kind':'OPEN','reason':'geometry_or_time_budget','gram':K.tolist()}
        self.stats['geometry_nodes']+=1
        bad=double_exception(K)
        if bad:
            self.stats['double_exception']+=1
            return {'kind':'double_exception',**bad}
        n6=g.negative_cores(K,6)
        if n6:
            I,s=n6[0];return {'kind':'negative6','indices':list(I),'signs':list(s)}
        try:P=g.positions(K)
        except g.ResourceGuard as e:return {'kind':'OPEN','reason':str(e),'gram':K.tolist()}
        r=P['rank'];self.stats[f'rank_{r}']+=1;self.stats['raw_signatures']+=P['raw_signatures']
        if r>=17:
            entries=[]
            try:
                for Q in g.graph_classes(K,P):
                    adj,allowed,marks=refine(K,Q)
                    proof,stats=old.graph_certificate(adj,allowed,marks,58-len(K),self.graphlimit)
                    self.stats['class_graphs']+=1
                    for key,v in stats.items():self.stats['clique_'+key]+=v
                    entries.append({'class':int(Q['class']),'vertices':len(adj),'adj_hash':old.digest([str(a) for a in adj]),'proof':proof})
            except g.ResourceGuard as e:return {'kind':'OPEN','reason':str(e),'gram':K.tolist()}
            return {'kind':'graphs','classes':entries}
        ch=choose(K,P)
        if ch is None:return {'kind':'OPEN','reason':'requires_basis_extension','gram':K.tolist()}
        reps,meta=blocks(K,P,ch);self.stats['raw_blocks']+=meta['raw_count'];self.stats['valid_blocks']+=meta['valid_count'];self.stats['child_nodes']+=len(reps)
        print('BLOCK',path,'n',len(K),'r',r,'pos',len(P['H']),'choice',ch['need'],len(ch['group']),'raw',meta['raw_count'],'valid',meta['valid_count'],'reps',len(reps),flush=True)
        children=[]
        for b in reps:
            j=len(children)
            children.append({'indices':b['indices'],'signs':b['signs'],'proof':self.solve(b['gram'],path+(j,))})
        return {'kind':'blocks','choice':ch,**meta,'children':children}


def closed(p):
    k=p['kind']
    if k in ('double_exception','negative6','color','marked_color'):return True
    if k in ('blocks','force'):return all(closed(c['proof']) for c in p['children'])
    if k=='graphs':return all(closed(c['proof']) for c in p['classes'])
    if k=='branch':return closed(p['include']) and closed(p['exclude'])
    return False

def main():
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--parent',type=int,default=-1);ap.add_argument('--seconds',type=float,default=240);ap.add_argument('--nodes',type=int,default=2000);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    K=g.root_gram(9)
    if a.parent>=0:
        P=g.positions(K);bs=g.block_list(K,P,g.choose_block(K,P));K=bs[a.parent]['gram']
    e=Engine(a.nodes,seconds=a.seconds);proof=e.solve(K)
    bundle={'root':K.tolist(),'scope':'minimum-four-singleton, inherited no-repeated-exception-cell theorem','proof':proof}
    old.write_gzip(a.out/'certificate.json.gz',bundle)
    ans={'parent':a.parent,'closed':closed(proof),'stats':dict(e.stats),'seconds':time.monotonic()-e.start}
    (a.out/'summary.json').write_text(json.dumps(ans,indent=2)+'\n');print('RESULT',ans,flush=True)
if __name__=='__main__':main()
