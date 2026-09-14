"""Audit explicit old-to-representative isometries and merge a labelled ledger.

The previous 128 large terminal proofs are an inherited dependency, NOT rerun
here. Their frozen frontier is used only in the separately labelled union.
"""
from pathlib import Path
from collections import Counter
import gzip,hashlib,json,time
import catalogue
MAP_SHA='7a2860b11d1a895f8556dfdc6f2280f7795a79de0a42e4ed8aab079f81887e0e'
PRIOR_SHA='f0f306438c35808c9080c0147314f2f771de9a64d09b32621034680bd545e81f'


def run(cover,transport,previous,excluded,out):
    start=time.monotonic();raw=gzip.decompress(Path(cover).read_bytes())
    if hashlib.sha256(raw).hexdigest()!=catalogue.COVER_SHA:raise ValueError('unbound cover')
    rows=json.loads(raw);N=len(rows);labels=[]
    for r in rows:labels.append([next((j+1)*x for j,x in enumerate(l) if x) for l in r['L']])
    data=gzip.decompress(Path(transport).read_bytes())
    if hashlib.sha256(data).hexdigest()!=MAP_SHA:raise ValueError('unreviewed transport map')
    ar=catalogue.actions();allowed={tuple(catalogue.signed(a['labels'][2*j]) for j in range(3)) for a in ar}
    reps=[];rank={};entries=0
    for i,line in enumerate(data.splitlines()):
        v=list(map(int,line.split()))
        if len(v)!=16 or v[0]!=i:raise ValueError('missing or malformed map row')
        old,rep,r=v[:3];a=tuple(v[3:6]);p=v[6:]
        if not 0<=rep<=i<N or sorted(p)!=list(range(10)) or a not in allowed:raise ValueError('invalid signed transporter')
        if r!=rows[i]['residual_rank']+7 or r!=rows[rep]['residual_rank']+7:raise ValueError('wrong mapped rank')
        A=rows[i]['A'];B=rows[rep]['A'];left=labels[i];right=labels[rep]
        if any(B[j][k]!=A[p[j]][p[k]] for j in range(10) for k in range(10)):raise ValueError('graph transport fails')
        if any(right[j]!=(1 if left[p[j]]>0 else -1)*a[abs(left[p[j]])-1] for j in range(10)):raise ValueError('cross-column transport fails')
        if rep<i and reps[rep]!=rep:raise ValueError('representative is not fixed')
        reps.append(rep);rank[rep]=r;entries+=110
    if len(reps)!=N:raise ValueError('truncated map')
    new=json.loads(gzip.decompress(Path(excluded).read_bytes()))
    if new!=sorted(set(new)) or any(not 0<=i<N for i in new):raise ValueError('bad new proof IDs')
    newset=set(new);newreps={reps[i] for i in new}
    if any((i in newset)!=(rep in newreps) for i,rep in enumerate(reps)):raise ValueError('new match set not closed under the verified map')
    priorraw=Path(previous).read_bytes()
    if hashlib.sha256(priorraw).hexdigest()!=PRIOR_SHA:raise ValueError('unbound inherited frontier')
    prior=json.loads(priorraw);priorids=set(prior['closed_old_ids']);priorreps={reps[i] for i in priorids}
    if len(priorids)!=190 or len(priorreps)!=98 or any((i in priorids)!=(rep in priorreps) for i,rep in enumerate(reps)):raise ValueError('bad inherited mapping')
    common=newset & priorids;closed=newreps|priorreps
    answer={'baseline_commit':'fba4c6506167267350084fad41c43088161a2f0e','scope':'same-column minimum-three branch; unlisted representatives and other roots OPEN','cover_sha256':catalogue.COVER_SHA,'transporter_sha256':MAP_SHA,'previous_frontier_sha256':PRIOR_SHA,'old_core_count':N,'representatives':len(rank),'transporters_checked':len(reps),'block_entries_checked':entries,'new_closed_old_ids':len(newset),'new_closed_representatives':len(newreps),'new_closed_representatives_by_rank':dict(Counter(rank[i] for i in newreps)),'inherited_closed_old_ids':len(priorids),'inherited_closed_representatives':len(priorreps),'previous_terminal_proofs_rerun':False,'overlap_old_ids':len(common),'union_closed_old_ids':len(newset|priorids),'union_closed_representatives':len(closed),'union_open_old_ids':N-len(newset|priorids),'union_open_representatives':len(rank)-len(closed),'union_open_representatives_by_rank':dict(Counter(r for i,r in rank.items() if i not in closed)),'all_other_geometric_roots':'OPEN','new_global_parent_spectrum_exclusions':0,'general_58_decided':False,'59_optimization':'pending','seconds':time.monotonic()-start}
    Path(out).write_text(json.dumps(answer,indent=2)+'\n');return answer

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    for a in ('cover','transport','previous','excluded','out'):p.add_argument('--'+a,type=Path,required=True)
    a=p.parse_args();print(run(a.cover,a.transport,a.previous,a.excluded,a.out))
