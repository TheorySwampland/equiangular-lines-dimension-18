"""Optional independent finite audit with SymPy/NumPy and a C++ clique implementation.

This does not certify the general 58-line problem or the main written
linear-algebra lemmas. It rechecks the exact concrete core calculation.
"""
from pathlib import Path
import json,time,tempfile,subprocess
import numpy as np
import sympy as s
from construction import build,BASIS,EXTRA_CORE
from completion import sphere,reorder
from exact import submatrix

HERE=Path(__file__).resolve().parent

def run():
    start=time.monotonic();_,G=build();B=submatrix(G,BASIS)
    Bi=s.Matrix(B).inv();D=s.ilcm(*[x.q for x in Bi]);C=np.array(Bi*D,dtype=np.int64)
    assert int(D)==12
    V0,C0,D0,A=sphere(B);assert C.tolist()==C0 and int(D)==D0
    masks=np.arange(1<<17,dtype=np.int64);Z=np.ones((1<<17,18),dtype=np.int64)
    Z[:,1:]=1-2*((masks[:,None]>>np.arange(17))&1)
    assert sum(abs(int(x)) for x in C.flat)<2**63
    q=np.einsum('ni,ij,nj->n',Z,C,Z,optimize=True);V=Z[q==5*int(D)]
    assert V.tolist()==V0 and len(V)==548
    dot=V@C@V.T;adj=(abs(dot)==int(D));np.fill_diagonal(adj,False)
    assert all(int(adj[i].sum())==A[i].bit_count() for i in range(len(A)))
    assert all((sum(1<<int(j) for j in np.where(adj[i])[0]))==A[i] for i in range(len(A)))
    lookup={tuple(v):i for i,v in enumerate(V.tolist())};orig={}
    for j in range(57):
        if j in BASIS:continue
        b=[G[i][j] for i in BASIS];b=[x*b[0] for x in b];orig[j]=lookup[tuple(b)]
    P=set(range(len(V)))
    for j in EXTRA_CORE:P={i for i in P if adj[orig[j],i]}
    rows,ids=reorder(A,P);index={v:i for i,v in enumerate(ids)}
    seed=[index[orig[j]] for j in orig if j not in EXTRA_CORE]
    with tempfile.TemporaryDirectory() as td:
        td=Path(td);graph=td/'graph.txt';edges=[(i,j) for i in range(len(rows)) for j in range(i+1,len(rows)) if rows[i]>>j&1]
        with graph.open('w') as f:
            print(len(rows),len(edges),file=f)
            for i,j in edges:print(i,j,file=f)
            print(len(seed),*seed,file=f)
        exe=td/'clique';subprocess.run(['g++','-O3','-std=c++17',str(HERE/'clique_search.cpp'),'-o',str(exe)],check=True,timeout=30)
        p=subprocess.run([str(exe),str(graph),'30','33','34'],check=True,capture_output=True,text=True,timeout=35)
        cpp=json.loads(p.stdout)
    assert cpp['complete'] and not cpp['found_target'] and cpp['clique_size']==33 and cpp['nodes']==264123
    result={'verified':True,'all_signatures_compared_against_Gray_enumeration':1<<17,
       'complete_signature_pool':548,'complete_graphs_compared':1,
       'conditional_core_size':24,'candidate_vertices':99,'cpp_clique_result':cpp,
       'scope':'Independent arithmetic implementation and separate C++ graph-search implementation; same mathematical coloring bound. No independently proven global core-forcing statement for the 24-core.',
       'seconds':time.monotonic()-start}
    (HERE/'independent-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');return result
if __name__=='__main__':print(json.dumps(run(),indent=2))
