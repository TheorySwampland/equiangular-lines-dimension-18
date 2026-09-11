"""Reconcile the frozen four-layer ledger against remote and two added rules.

The default theorem replay does not require these external ledger files.
This command checks source identities, products and exact predicate coverage;
it does not rerun original irreducible generation or historical exclusions.
"""
from pathlib import Path
from collections import Counter
import argparse,gzip,hashlib,json,time
HERE=Path(__file__).resolve().parent
LAYERS=[('low','low-ledger.json.gz',44475,20214,74,1204),
 ('single5','single-high-5-ledger.json.gz',50992,18920,6,1675),
 ('single6','single-high-6-ledger.json.gz',88652,31118,3,4102),
 ('single7','single-high-7-ledger.json.gz',123030,29912,0,4097)]

def mul(a,b):
    out=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):out[i+j]+=x*y
    return out

def zero_data(p):
    k=len(p)-1
    while p[k]==0:k-=1
    return len(p)-1-k,p[k]

def run(directory):
    if not __debug__:raise RuntimeError('Do not use -O')
    start=time.monotonic();directory=Path(directory)
    expected_hash=json.loads((HERE/'input-ledger-sha256.json').read_text());seen=set();hits=[];results={};norm3_m=Counter();profile=Counter()
    for label,name,total,prior,n2,n3 in LAYERS:
        raw=(directory/name).read_bytes();assert hashlib.sha256(raw).hexdigest()==expected_hash[name]
        rows=json.loads(gzip.decompress(raw));assert len(rows)==total
        counts=Counter();local_m=Counter()
        for i,row in enumerate(rows):
            p=row['polynomial'];assert len(p)==19 and p[:3]==[1,-1,-10] and all(type(c) is int for c in p)
            key=tuple(p);assert key not in seen;seen.add(key);m,c=zero_data(p)
            if label=='low':
                rebuilt=[1]
                for f,r in row['factors']:
                    assert f[0]==1 and r>0
                    for _ in range(r):rebuilt=mul(rebuilt,f)
            else:rebuilt=mul(row['high_factor'],row['complement'])
            assert rebuilt==p
            if row['exclusion_reasons']:counts['historical']+=1;continue
            if m>0 and abs(c)==2 and m not in (2,3,4,6):counts['parallel_high_rank_two']+=1;continue
            counts['remote_unexcluded']+=1
            reason='synced_binary_m3' if m==3 and abs(c)==2 else 'new_high_even_three' if m>=10 and m%2==0 and abs(c)==3 else None
            if reason:
                counts[reason]+=1;hits.append({'layer':label,'index':i,'polynomial':p,'m':m,'cofactor':c,'reason':reason})
                if reason=='new_high_even_three':local_m[m]+=1;norm3_m[m]+=1
            else:counts['remaining']+=1;profile[(m,abs(c))]+=1
        assert counts['remote_unexcluded']==prior and counts['synced_binary_m3']==n2 and counts['new_high_even_three']==n3
        results[label]={'basic_count':total,**dict(counts),'new_even_three_multiplicities':dict(sorted(local_m.items()))}
    assert len(seen)==307149 and len(hits)==11161
    assert norm3_m==Counter({10:8732,12:2320,14:26})
    # Independently reconstruct the hit set using polynomial division and a
    # positive membership description of the remote unexcluded set.
    independent=set()
    for label,name,total,prior,n2,n3 in LAYERS:
        for i,row in enumerate(json.loads(gzip.decompress((directory/name).read_bytes()))):
            p=list(row['polynomial']);m=0
            while p[-1]==0:p.pop();m+=1
            c=p[-1]
            remote=not row['exclusion_reasons'] and (abs(c)!=2 or m==0 or m in (2,3,4,6))
            if remote and ((abs(c)==2 and m==3) or (abs(c)==3 and m in (10,12,14,16))):independent.add((label,i))
    assert independent=={(r['layer'],r['index']) for r in hits}
    encoded=(json.dumps(hits,separators=(',',':'))+'\n').encode();packed=gzip.compress(encoded,mtime=0)
    (HERE/'new-exclusions.json.gz').write_bytes(packed)
    result={'verified':True,'scope':'Four frozen complete basic layers only; not all 58-line candidates',
      'remote_baseline_commit':'26033b9b9a65ed3fab59e19eabc94427da56f96c',
      'basic_total':307149,'remote_unexcluded':100164,'new_theorem_exclusions':11078,
      'old_m3_exclusions_synced':83,'remaining':89003,'layers':results,
      'new_norm3_multiplicities':dict(sorted(norm3_m.items())),
      'largest_remaining_buckets':[[m,c,n] for (m,c),n in profile.most_common(10)],
      'input_sha256':expected_hash,'new_exclusions_sha256':hashlib.sha256(packed).hexdigest(),
      'historical_factor_generation_and_exclusions_reproved':False,
      'eight_to_ten_degree_headers_completed_this_round':0,'seconds':time.monotonic()-start}
    (HERE/'ledger-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ['verified','new_theorem_exclusions','old_m3_exclusions_synced','remaining','seconds']},indent=2));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('ledger_directory');run(p.parse_args().ledger_directory)
