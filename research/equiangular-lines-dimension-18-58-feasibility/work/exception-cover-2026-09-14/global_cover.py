"""Exhaustive exception multiplicities and bounded residual computation.
Neither integer-rooted spectra nor a partial list is assumed complete.
"""
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor,as_completed
import sys,os,json,time,subprocess
from auxiliary import library,verify as auxiliary_verify
from templates import verify as verify_templates
from polynomial import moments,divides,exact_finish
from evaluation import grid
from support import radius
from domain_templates import additional
from rational_log import auxiliary_certificate
HERE=Path(__file__).resolve().parent

def write(path,obj):
    path=Path(path);temp=path.with_name(path.name+'.tmp')
    temp.write_text(json.dumps(obj,separators=(',',':'))+'\n');os.replace(temp,path)
def lines(path):return [json.loads(r) for r in path.read_text().splitlines() if r]

def decompose():
    L=library();by=defaultdict(list);calls=0
    def rec(i,deg,tr,sq,row):
        nonlocal calls
        calls+=1
        if i==len(L):
            d=18-deg;t=1-tr;q=21-sq
            if d==0:
                if t==q==0:by[(0,0,0)].append(row)
            elif 4*q>7*d and t*t<=d*q and (t*t-q)%2==0:by[(d,t,q)].append(row)
            return
        r=L[i]
        bound=min((18-deg)//r['degree'],(21-sq)//r['square_trace'] if r['square_trace'] else 18)
        for k in range(bound+1):rec(i+1,deg+k*r['degree'],tr+k*r['trace'],sq+k*r['square_trace'],row+[k])
    rec(0,0,0,0,[])
    return L,[{'domain':list(k),'multiplicities':v} for k,v in sorted(by.items())],calls

def prepare(out):
    out.mkdir(parents=True,exist_ok=True);L=library()
    fs=out/'coprime.txt';fs.write_text(''.join(' '.join(map(str,r['polynomial']))+'\n' for r in L))
    auxiliary_certificate()
    tests=json.loads((HERE/'selected-templates.json').read_text());verify_templates(tests)
    ts=out/'tests.txt';ts.write_text(''.join(str(int(r['bound']=='16/11-strict'))+' '+' '.join(map(str,r['q']))+'\n' for r in tests))
    exe=out/'residual';subprocess.run(['g++','-O3','-std=c++17',str(HERE/'residual.cpp'),'-o',str(exe)],check=True)
    return exe,fs,ts

def run_domain(domain,out,exe,fs,ts,seconds=12,nodes=3000000,prefixes=None,energy=True,newton=True,evaluation=True,support=True,reflection=False,domain_energy=False):
    out.mkdir(parents=True,exist_ok=True);n,t,q=domain
    lib=[r['polynomial'] for r in library()]
    if n<2:
        polys=[[1]] if n==0 and t==q==0 else [[1,-t]] if n==1 and t*t==q and abs(t)<5 else []
        polys=[p for p in polys if not any(divides(f,p) for f in lib)]
        return {'domain':domain,'polynomials':polys,'open':[],'handoffs':[],'stats':{'work_steps':0},'complete':True}
    env={k:v for k,v in os.environ.items() if k not in ('COPRIME_FACTORS','RESULTANT_TESTS','SPECTRAL_CUTS','NO_NEWTON','EVALUATION_GRID','ROOT_BOUND','CANONICAL_REFLECTION')}
    env['COPRIME_FACTORS']=str(fs)
    if support:env['ROOT_BOUND']=' '.join(map(str,radius(n,q)))
    if reflection:
        assert t==0;env['CANONICAL_REFLECTION']='1'
    if energy:
        env['RESULTANT_TESTS']=str(ts)
        if domain_energy:
            tests={tuple(map(int,v.split()[1:])):int(v.split()[0]) for v in ts.read_text().splitlines()}
            more=additional(domain)
            for r in more:tests[tuple(r['q'])]=max(tests.get(tuple(r['q']),-1),r['mode'])
            sf=out/'domain-tests.txt';sf.write_text(''.join(str(mode)+' '+' '.join(map(str,poly))+'\n' for poly,mode in sorted(tests.items())))
            write(out/'domain-test-certificate.json',more);env['RESULTANT_TESTS']=str(sf)
    if not newton:env['NO_NEWTON']='1'
    values=grid(n,q) if evaluation else None
    if values is not None:
        gf=out/'grid.txt';gf.write_text(f'{n} {q}\n'+''.join(f'{u} {v} {w}\n' for u,v,w in values));env['EVALUATION_GRID']=str(gf)
    cmd=[str(exe),*map(str,domain),str(out/'tree'),str(nodes),str(seconds)]
    if prefixes is not None:
        inp=out/'prefixes.txt';inp.write_text(''.join(' '.join(map(str,p))+'\n' for p in prefixes));cmd.append(str(inp))
    res=subprocess.run(cmd,env=env,text=True,capture_output=True,timeout=seconds+30)
    if res.returncode:raise RuntimeError((domain,res.stderr))
    stats=json.loads(res.stdout);polys=lines(out/'tree-leaves.jsonl');pending=[];handoffs=[]
    for op in lines(out/'tree-open.jsonl'):
        if op['reason']=='budget':pending.append(op['prefix']);continue
        h=exact_finish(n,op['prefix'],budget=100000,seconds=10);handoffs.append(h)
        polys.extend(p for p in h['leaves'] if not any(divides(f,p) for f in lib));pending.extend(h['open'])
    assert len(polys)==len(set(map(tuple,polys)))
    raw_count=len(polys);raw_open=list(pending)
    if reflection:
        polys=sorted(set(map(tuple,polys))|{tuple(a*(-1)**i for i,a in enumerate(p)) for p in polys})
        polys=list(map(list,polys))
        pending=sorted(set(map(tuple,pending))|{tuple(a*(-1)**i for i,a in enumerate(p)) for p in pending})
        pending=list(map(list,pending))
    for p in polys:
        assert len(p)==n+1 and moments(p,n)[:3]==[n,t,q] and not any(divides(f,p) for f in lib)
    row={'domain':domain,'polynomials':sorted(polys),'open':sorted(pending),'handoffs':handoffs,'stats':stats,'complete':not pending,'raw_leaf_count':raw_count,'raw_open':raw_open}
    write(out/'result.json',row);return row

def run(out,workers=4,seconds=12,nodes=3000000):
    out=Path(out).resolve()
    if out.exists() and any(out.iterdir()):raise ValueError('new empty output required')
    out.mkdir(parents=True,exist_ok=True);start=time.monotonic();auxiliary_verify();L,domains,calls=decompose()
    write(out/'decomposition.json',{'library':L,'domains':domains,'recursive_calls':calls})
    exe,fs,ts=prepare(out);results=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        future={pool.submit(run_domain,d['domain'],out/f'domain-{i:03}',exe,fs,ts,seconds,nodes):i for i,d in enumerate(domains)}
        for f in as_completed(future):
            i=future[f];r=f.result();r['id']=i;results.append(r)
            write(out/'results.json',sorted(results,key=lambda r:r['id']))
            if len(results)%30==0 or not r['complete'] or len(results)==len(domains):
                print('DOMAINS',len(results),'of',len(domains),'OPEN',sum(not r['complete'] for r in results),'POLYS',sum(len(r['polynomials']) for r in results),'last',r['domain'],'secs',round(time.monotonic()-start,2),flush=True)
    summary={'domains':len(results),'complete':sum(r['complete'] for r in results),'open':sum(not r['complete'] for r in results),'residual_polynomials':sum(len(r['polynomials']) for r in results),'steps':sum(r['stats']['work_steps'] for r in results),'seconds':time.monotonic()-start}
    write(out/'summary.json',summary);print('SUMMARY',summary,flush=True)
    return results

if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser();a.add_argument('--out',type=Path,required=True);a.add_argument('--workers',type=int,default=4);a.add_argument('--seconds',type=float,default=12);a.add_argument('--nodes',type=int,default=3000000);args=a.parse_args()
    run(args.out,args.workers,args.seconds,args.nodes)
