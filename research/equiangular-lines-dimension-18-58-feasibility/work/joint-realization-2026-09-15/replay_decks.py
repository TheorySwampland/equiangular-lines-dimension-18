from pathlib import Path
import json,gzip,sys,hashlib,time
import sympy as sp
HERE=Path(__file__).resolve().parent
from deletion import X,enumerate_deck
start=time.monotonic()
src=HERE/'run-source/records.json.gz'
rs=json.loads(gzip.decompress(src.read_bytes()))
selected=[r for r in rs if r['joint']['status']=='NECESSARY_CONFIGURATION_REMAINS']
results=[]
for r in selected:
    p=sp.Poly.from_list(r['basic'],X)*sp.Poly(X+8,X)**40
    z=enumerate_deck(p,early_mod4=True,budget=1000000,seconds=60)
    if not z['complete'] or z['pending']:raise ValueError(('OPEN fresh deck',r['id']))
    if z['deck']!=r['deck'] or z['target']!=r['target']:raise ValueError(('Deck mismatch',r['id']))
    results.append({'id':r['id'],'nodes':z['nodes'],'types':len(z['deck']),'deck_sha256':hashlib.sha256(json.dumps(z['deck'],separators=(',',':')).encode()).hexdigest()})
    if len(results)%20==0:print('fresh',len(results),flush=True)
result={'complete':True,'parents':len(results),'nodes':sum(r['nodes'] for r in results),'types':sum(r['types'] for r in results),'records':results,'seconds':time.monotonic()-start}
(HERE/'fresh-decks.json').write_text(json.dumps(result,indent=2)+'\n')
print({k:v for k,v in result.items() if k!='records'},flush=True)
