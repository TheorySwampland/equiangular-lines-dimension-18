"""Cache-free complete general basic-spectrum replay.
The expected hashes are acceptance checks, never enumeration inputs. Every
initial domain and every cubic split is regenerated from the proved formulas.
Any unfinished task invalidates a claim of complete coverage.
"""
from __future__ import annotations
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
from fractions import Fraction as F
from math import ceil,floor
from collections import defaultdict
import gzip,hashlib,json,os,subprocess,time,argparse,sys
from auxiliary import verify as verify_auxiliary
from global_cover import decompose,prepare,run_domain,write
from support import radius
from assemble import assemble,digest_rows
from controls import decomposition_audit,small_spectra,graph_control
HERE=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('Verification requires assertions; do not use Python -O.')


def plan():
    L,ds,calls=decompose();keys=sorted({(d['domain'][0],abs(d['domain'][1]),d['domain'][2]) for d in ds});jobs=[]
    for key in keys:
        n,T,Q=key
        if n<10:jobs.append({'domain':list(key),'prefixes':None,'reflection':T==0,'domain_energy':False});continue
        u,v=radius(n,Q);r=F(u,v);assert r*n>abs(T)
        lower=-r*Q+(r*T+Q)**2/(r*n+T);upper=r*Q-(r*T-Q)**2/(r*n-T);s=F(3*T*Q-T**3,2)
        lo=ceil((s-upper)/3);hi=floor((s-lower)/3)
        if T==0:hi=min(hi,0)
        assert lo<=hi
        for a in range(lo,hi+1):jobs.append({'domain':list(key),'prefixes':[[1,-T,(T*T-Q)//2,a]],'reflection':T==0,'domain_energy':True,'cubic_cover':[lo,hi],'root_bound':[u,v],'third_moment_bound':[str(lower),str(upper)]})
    return keys,jobs


def validate_results(keys,jobs,results):
    if len(results)!=len(jobs) or sorted(r['job'] for r in results)!=list(range(len(jobs))):raise ValueError('Missing or duplicate job')
    by=defaultdict(list)
    for r in results:
        j=jobs[r['job']]
        if r['domain']!=j['domain'] or not r['complete'] or r['open'] or r.get('raw_open'):raise ValueError('Mismatched or unfinished computation')
        by[tuple(r['domain'])].append(r)
    if set(by)!=set(keys):raise ValueError('Missing header')
    rows=[]
    for key in keys:
        polynomials=[p for r in by[key] for p in r['polynomials']]
        if len(polynomials)!=len(set(map(tuple,polynomials))):raise ValueError('Overlapping polynomial jobs')
        rows.append({'domain':list(key),'polynomials':sorted(polynomials),'open':[],'complete':True,'stats':{'work_steps':sum(r['stats']['work_steps'] for r in by[key])},'jobs':[r['job'] for r in by[key]],'handoffs':sum(len(r['handoffs']) for r in by[key])})
    return rows


def run(out,workers=4,seconds=600,nodes=1000000000,controls=True):
    out=Path(out).resolve()
    if out.exists() and any(out.iterdir()):raise ValueError('Use a fresh output directory')
    out.mkdir(parents=True,exist_ok=True);start=time.monotonic()
    aux=verify_auxiliary();dec=decomposition_audit();keys,jobs=plan();write(out/'plan.json',{'keys':keys,'jobs':jobs})
    source={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in HERE.iterdir() if f.is_file() and f.suffix in ('.py','.cpp','.json')};write(out/'source-sha256.json',source)
    exe,fs,ts=prepare(out);results=[]
    # Scheduling changes no mathematical domain. Heavy, central prefixes go first.
    order=sorted(range(len(jobs)),key=lambda i:(-jobs[i]['domain'][0],abs(jobs[i]['prefixes'][0][3]-8) if jobs[i]['prefixes'] else 0,i))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures={pool.submit(run_domain,jobs[i]['domain'],out/f'job-{i:04}',exe,fs,ts,seconds,nodes,**{k:jobs[i][k] for k in ('prefixes','reflection','domain_energy')}):i for i in order}
        for future in as_completed(futures):
            r=future.result();r['job']=futures[future];results.append(r)
            if len(results)%25==0 or not r['complete'] or len(results)==len(jobs):
                write(out/'progress.json',{'finished':len(results),'total':len(jobs),'unfinished':[x['job'] for x in results if not x['complete']],'seconds':time.monotonic()-start})
                print('REPLAY',len(results),'/',len(jobs),'OPEN',sum(not x['complete'] for x in results),'last',r['domain'],jobs[r['job']]['prefixes'],'seconds',round(time.monotonic()-start,2),flush=True)
    write(out/'job-results.json',sorted(results,key=lambda r:r['job']))
    rows=validate_results(keys,jobs,results);write(out/'results.json',rows)
    expected=json.loads((HERE/'certificate.json').read_text())
    actual=[{'domain':r['domain'],'count':len(r['polynomials']),'sha256':digest_rows(r['polynomials'])} for r in rows]
    if actual!=expected['residuals']:raise ValueError('Residual catalog mismatch')
    full=assemble(out/'results.json',out/'assembly')
    if not full['complete'] or full['emitted_polynomials']!=expected['basic_count'] or full['polynomials_sha256']!=expected['basic_sha256']:raise ValueError('Full catalog mismatch')
    # Independent output arithmetic: Hermite/Newton real-root criterion.
    audit=out/'audit-polynomials';subprocess.run(['g++','-O3','-std=c++17',str(HERE/'audit_polynomials.cpp'),'-o',str(audit)],check=True)
    inp=out/'audit-input.txt'
    with inp.open('w') as f:
        for r in rows:
            h=' '.join(map(str,r['domain']))+' '
            for p in r['polynomials']:f.write(h+' '.join(map(str,p))+'\n')
    audited=json.loads(subprocess.run([str(audit),str(fs),str(inp)],check=True,capture_output=True,text=True).stdout)
    if audited['checked']!=sum(len(r['polynomials']) for r in rows):raise ValueError('Incomplete arithmetic audit')
    extra={}
    if controls:
        extra['small_spectra']=small_spectra(out,exe,fs,ts);extra['matrix']=graph_control()
    after={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in HERE.iterdir() if f.is_file() and f.suffix in ('.py','.cpp','.json')}
    if after!=source:raise ValueError('Mathematical inputs changed during replay')
    result={'baseline':'67f3db08ceb0ba8b0ff4d672a8a8d25ec4c5234a','basic_spectral_cover_complete':True,'general_58_problem_decided':False,'auxiliary':aux,'decomposition':dec,'reflection_representatives':len(keys),'full_jobs':len(jobs),'work_steps':sum(r['stats']['work_steps'] for r in results),'handoff_count':sum(len(r['handoffs']) for r in results),'basic_count':full['emitted_polynomials'],'basic_sha256':full['polynomials_sha256'],'output_arithmetic_audit':audited,'extra':extra,'seconds':time.monotonic()-start}
    write(out/'verification.json',result);print('COMPLETE PASS',result['basic_count'],result['seconds'],flush=True);return result

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--out',type=Path,required=True);a.add_argument('--workers',type=int,default=4);a.add_argument('--seconds',type=float,default=600);a.add_argument('--nodes',type=int,default=1000000000);x=a.parse_args();run(x.out,x.workers,x.seconds,x.nodes)
