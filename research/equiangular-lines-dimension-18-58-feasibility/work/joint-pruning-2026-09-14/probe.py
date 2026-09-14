from geometry import *
import subprocess,itertools
H=HERE

def prepare(k,c):
 z=np.load(H/'run'/f'graph-{k}-{c}.npz');S=z['signs'].copy();lab=sorted(set(map(tuple,z['H'][:,:6].tolist())));group=np.array([lab.index(tuple(v)) for v in z['H'][:,:6]])
 anchor=tuple(z['K'][-1,:6]);bad=(z['H'][:,-1]==-1)&(z['H'][:,:6]==anchor).all(axis=1)
 forbidden=(S==-1)&bad[:,None]&bad[None,:];assert np.array_equal(forbidden,forbidden.T)
 S[forbidden]=0
 return z,S,group,int(forbidden.sum())//2

def run_instance(S,group,target,limit=300000,seconds=10,cuts=True):
 # Sorting is explicit and witness is checked against original indices.
 A=S!=0;order=sorted(range(len(A)),key=lambda i:(-int(A[i].sum()),i));S=S[np.ix_(order,order)];group=group[order]
 file=H/'run'/'instance.txt';edges=np.argwhere(np.triu(S!=0,1))
 file.write_text(f'{len(A)} {len(edges)}\n'+' '.join(map(str,group))+'\n'+''.join(f'{i} {j} {S[i,j]}\n' for i,j in edges))
 r=json.loads(subprocess.run([str(H/'run'/'triangle'),str(file),str(target),str(limit),str(seconds),str(int(cuts))],capture_output=True,text=True,check=True).stdout)
 if r['found_target']:
  v=r['clique'];assert len(v)==target and len(set(v))==target and all(S[i,j]!=0 for i,j in itertools.combinations(v,2))
  if cuts:assert all(not (group[i]==group[j]==group[k] and group[i]>=0 and S[i,j]==S[i,k]==S[j,k]==-1) for i,j,k in itertools.combinations(v,3))
  r['clique']=[order[i] for i in v]
 return r

def pivots(z,c):
 A=z['adj'];p=[i for i in range(len(A)) if z['d'][i]>0 and z['orient'][i]>0];p.sort(key=lambda i:(-int(A[i].sum()),-int(z['d'][i]),int(z['old_ids'][i])))
 order={tuple(z['V'][i]):j for j,i in enumerate(p)};po=np.array([order.get(tuple(v),-1) for v in z['V']])
 return p,po

def main():
 subprocess.run(['g++','-O3','-std=c++17',str(H/'triangle.cpp'),'-o',str(H/'run'/'triangle')],check=True)
 rows=[]
 for k,c in [(0,1),(1,2),(2,2),(3,2),(4,2),(5,2),(6,2),(7,2),(8,1),(9,1),(10,1)]:
  z,S,grp,removed=prepare(k,c)
  st=time.monotonic();r=run_instance(S,grp,39);row=dict(orbit=k,squareclass=c,pre_removed_edges=removed,search=r)
  print('parent',row,flush=True);rows.append(row)
  (H/'run'/'triangle-probe.json').write_text(json.dumps(rows,indent=2)+'\n')
 z,S,grp,removed=prepare(0,1);p,po=pivots(z,1);rows=[]
 for j in [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,20,21,22,23,24,25,26,27]:
  v=p[j];ids=np.flatnonzero((S[v]!=0)&((z['d']==0)|(po>=j)))
  T=S[np.ix_(ids,ids)].copy();bad=(grp[ids]==grp[v])&(S[v,ids]==-1);rem=(T==-1)&bad[:,None]&bad[None,:];T[rem]=0
  r=run_instance(T,grp[ids],38);rows.append(dict(pivot=j,vertices=len(ids),pivot_edges_removed=int(rem.sum())//2,search=r));print('pivot',rows[-1],flush=True)
  (H/'run'/'pivot-probe.json').write_text(json.dumps(rows,indent=2)+'\n')
if __name__=='__main__':main()
