"""Exact physical transporters and a finite occurrence scan.

The 449216-core table is an explicitly pinned upstream input. This module does
not claim to regenerate its global coverage proof or close nonmatching cores.
"""
from __future__ import annotations
from pathlib import Path
from itertools import permutations,product
from collections import Counter
import gzip,hashlib,json,struct,subprocess,time
import descent
HERE=Path(__file__).resolve().parent
COVER_SHA='0017816811af7ccc5661f7ed098d75ca96eb001b62b2028584ed449ee08b821c'


def digit(l):return 2*(abs(l)-1)+int(l<0)
def signed(d):return (d//2+1)*(-1 if d%2 else 1)
def key(A,col):
    n=len(col);mask=0;k=0
    for i in range(n):
        for j in range(i+1,n):mask|=int(A[i][j])<<k;k+=1
    return sum(digit(l)*6**i for i,l in enumerate(col))*(1<<k)+mask


def actions():
    K=descent.root().tolist();H=[descent.column(signed(d)) for d in range(6)];found={}
    for p in permutations((0,5,6,7)):
        for q in permutations((1,2,3,4)):
            order=[0]*8
            for i,j in zip((0,5,6,7),p):order[i]=j
            for i,j in zip((1,2,3,4),q):order[i]=j
            if any(K[i][j]!=K[order[i]][order[j]] for i in range(8) for j in range(8)):raise ValueError('invalid anchor action')
            for e in (-1,1):
                moved=[[e*h[j] for j in order] for h in H]
                if all(h in H for h in moved):
                    a=tuple(H.index(h) for h in moved)
                    found.setdefault(a,(order,e))
    wanted=[]
    for p in permutations(range(3)):
        for s in product((0,1),repeat=3):wanted.append(tuple(2*p[i//2]+((i%2)^s[i//2]) for i in range(6)))
    if set(found)!=set(wanted) or len(found)!=48:raise ValueError('incomplete physical action')
    return [{'labels':list(a),'root_permutation':found[a][0],'group_sign':found[a][1]} for a in wanted]


def make_tables(out,templates):
    out=Path(out);acts=actions();maps={}
    for n in (4,5,6,7):
        d={};fac=1<<(n*(n-1)//2)
        for rec in templates:
            if len(rec['labels'])!=n:continue
            A=[[int([min(i,j),max(i,j)] in rec['edges']) if i!=j else 0 for j in range(n)] for i in range(n)]
            for p in permutations(range(n)):
                mask=0;k=0
                for i in range(n):
                    for j in range(i+1,n):mask|=A[p[i]][p[j]]<<k;k+=1
                for ai,a in enumerate(acts):
                    lab=sum(a['labels'][digit(rec['labels'][p[i]])]*6**i for i in range(n));code=fac*lab+mask
                    d.setdefault(code,[rec['id'],list(p),ai])
        if n<=5:
            buf=bytearray(6**n*fac)
            for code,v in d.items():buf[code]=v[0]+1
            (out/f'lookup-{n}.bin').write_bytes(buf)
        else:
            with (out/f'lookup-{n}.bin').open('wb') as f:
                for code,v in sorted(d.items()):f.write(struct.pack('<QB',code,v[0]+1))
        maps[n]=d
    return acts,maps


def pack_cover(path,out):
    import audit
    raw=gzip.decompress(Path(path).read_bytes())
    if hashlib.sha256(raw).hexdigest()!=COVER_SHA:raise ValueError('unreviewed upstream core table')
    rows=json.loads(raw)
    if len(rows)!=449216:raise ValueError('wrong table size')
    ranks=Counter()
    with Path(out).open('wb') as f:
        for rec in rows:
            A=rec['A'];L=rec['L'];labels=[]
            if len(A)!=10 or len(L)!=10:raise ValueError('wrong core block size')
            for l in L:
                if len(l)!=3 or sum(x*x for x in l)!=1 or any(x not in (-1,0,1) for x in l):raise ValueError('bad label row')
                labels.append(next((i+1)*x for i,x in enumerate(l) if x))
            if any(len(r)!=10 for r in A) or any(A[i][j] not in (0,1) or A[i][j]!=A[j][i] or (i==j and A[i][j]) for i in range(10) for j in range(10)):raise ValueError('bad graph')
            r=rec['residual_rank']
            if audit.cover_rank(A,L)!=r:raise ValueError('false input PSD/rank')
            if r not in (6,7,8,9,10):raise ValueError('unexpected rank')
            bits=0;k=0
            for i in range(10):
                for j in range(i+1,10):bits|=A[i][j]<<k;k+=1
            f.write(struct.pack('<Q10BB',bits,*map(digit,labels),r));ranks[7+r]+=1
    return rows,dict(ranks)


def verify_hits(rows,matches,templates,acts,maps):
    """Check every reported exclusion by direct signed Gram transport."""
    import audit
    original={r['id']:audit.build(r) for r in templates};seen=set();ranks=Counter();types=Counter();entries=0
    for line in Path(matches).read_text().splitlines():
        nums=list(map(int,line.split()))
        if len(nums)<2 or not 0<=nums[1]<len(templates):raise ValueError('invalid template index')
        i,typ=nums[:2];ss=nums[2:];rec=templates[typ];n=len(rec['labels'])
        if i in seen or not 0<=i<len(rows) or len(ss)!=n or len(set(ss))!=n or ss!=sorted(ss) or any(not 0<=a<10 for a in ss):raise ValueError('invalid occurrence record')
        seen.add(i);row=rows[i];A=[[row['A'][a][b] for b in ss] for a in ss];col=[next((j+1)*x for j,x in enumerate(row['L'][a]) if x) for a in ss]
        code=key(A,col)
        if code not in maps[n] or maps[n][code][0]!=typ:raise ValueError('unproved motif occurrence')
        mid,p,ai=maps[n][code];ac=acts[ai];perm=ac['root_permutation']+[8+j for j in p];signs=[1]*8+[ac['group_sign']]*n
        target=audit.build({'labels':col,'edges':[[a,b] for a in range(n) for b in range(a+1,n) if A[a][b]]})
        source=original[mid]
        if any(target[a][b]!=signs[a]*signs[b]*source[perm[a]][perm[b]] for a in range(8+n) for b in range(8+n)):raise ValueError('false signed Gram transport')
        entries+=(8+n)**2;ranks[7+row['residual_rank']]+=1;types[typ]+=1
    return {'certified_ids':sorted(seen),'matched':len(seen),'physical_rank_distribution':dict(ranks),'by_template':dict(types),'direct_Gram_entries_checked':entries}


def run(cover,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);start=time.monotonic();T=json.loads((HERE/'templates.json').read_text())['templates'];acts,maps=make_tables(out,T)
    rows,ranks=pack_cover(cover,out/'input.bin');exe=out/'scan'
    subprocess.run(['g++','-O3','-std=c++17',str(HERE/'scan.cpp'),'-o',str(exe)],check=True)
    log=subprocess.run([str(exe),str(out)],check=True,capture_output=True,text=True).stdout
    checked=verify_hits(rows,out/'matches.txt',T,acts,maps)
    first=(out/'matches.txt').read_text().splitlines()[0];nums=list(map(int,first.split()));damage=0
    for broken in (first+'\n'+first, '-1 '+' '.join(map(str,nums[1:])), str(nums[0])+' 99 '+' '.join(map(str,nums[2:])), ' '.join(map(str,nums[:2]+[10]+nums[3:])), ' '.join(map(str,nums[:3]+[nums[2]]+nums[4:]))):
        f=out/'damaged-match.txt';f.write_text(broken+'\n')
        try:verify_hits(rows,f,T,acts,maps)
        except ValueError:damage+=1
        else:raise ValueError('invalid occurrence was accepted')
    (out/'damaged-match.txt').unlink()
    ids=checked.pop('certified_ids');raw=json.dumps(ids,separators=(',',':')).encode();(out/'excluded-ids.json.gz').write_bytes(gzip.compress(raw,mtime=0))
    (out/'matches.txt.gz').write_bytes(gzip.compress((out/'matches.txt').read_bytes(),mtime=0))
    ans={'cover_sha256':COVER_SHA,'cover_count':len(rows),'input_rank_distribution':ranks,'full_residual_matrices_rechecked':len(rows),'lookup_counts':{n:len(v) for n,v in maps.items()},'physical_root_actions':len(acts),'damaged_occurrence_rejections':damage,**checked,'remaining_old_ids':len(rows)-len(ids),'excluded_ids_sha256':hashlib.sha256(raw).hexdigest(),'scan_stdout':log.strip(),'seconds':time.monotonic()-start,'general_problem_decided':False,'scope':'minimum-three same-column branch; complete-spectrum and other geometric roots unchanged; upstream table coverage inherited'}
    (out/'application.json').write_text(json.dumps(ans,indent=2)+'\n');return ans
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--cover',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();print(run(a.cover,a.out))
