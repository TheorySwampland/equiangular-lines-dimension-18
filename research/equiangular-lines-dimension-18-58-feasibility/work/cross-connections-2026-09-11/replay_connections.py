"""Exact replay of atomic-trace and eight-point hypermetric results.
No SDP/MIP optimizer, literature search, or old spectral list is used.
"""
from pathlib import Path
import sys,json,math,hashlib,time,tempfile
from fractions import Fraction as F
import numpy as np
import sympy as s
from scipy.linalg import eigh
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'hybrid-2026-09-11'))
sys.path.insert(0,str(P.parent/'route-conditioning-2026-09-10'))
from frame_support import coefficients,check as support_check
import condition_exact
from local_moment_probe import classes,matrix,encode
from verify_local_moment_witness import psd_ldl
from atomic_trace_certificate import check as atomic_check
from coprime_cycles import run as cycle_check
from local_tables import table

def gauss_check(m):
 # K defines an exact inner product on cubic polynomials; multiplication
 # compression T=K^{-1}J is self-adjoint. It gives positive Gaussian weights.
 K=s.Matrix(4,4,lambda i,j:m[i+j]);J=s.Matrix(4,4,lambda i,j:m[i+j+1]);T=K.inv()*J;e=s.eye(4)[:,0]
 ok,det=psd_ldl([[F(v) for v in r] for r in K.tolist()]);assert ok and det['rank']==4
 assert K*T==T.T*K
 for k in range(4):assert T**k*e==s.eye(4)[:,k]
 for k in range(8):assert (e.T*K*T**k*e)[0]==m[k]
 x=s.symbols('x');poly=T.charpoly(x).as_expr();assert s.gcd(s.Poly(poly,x),s.Poly(poly,x).diff()).degree()==0
 lo,hi=9*K-J,9*K+J
 assert psd_ldl([[F(v) for v in r] for r in lo.tolist()])[0]
 assert psd_ldl([[F(v) for v in r] for r in hi.tolist()])[0]
 # Approximate nodes and weights are diagnostic only; exact validity above.
 z,_=eigh(np.array(J,float),np.array(K,float));w=np.linalg.solve(np.array([[a**k for a in z] for k in range(4)]),np.array(m[:4],float))
 return {'positive_weight_representation_exists':True,'meaning':'Arbitrary positive masses do realize these moments; unit masses cannot','exact_moments_checked':8,'moment_gram_determinant':str(K.det()),'compressed_multiplication':[[str(v) for v in row] for row in T.tolist()],
   'orthogonal_polynomial':str(s.factor(poly)),'approximate_nodes':z.tolist(),'approximate_masses':w.tolist(),'approximate_Bernstein_equal_weight_node_lower_bound':float(18/min(w[0],w[-1]))}

def run():
 st=time.monotonic();raw=(P.parent/'hybrid-2026-09-11'/'count-witnesses.json').read_bytes();data=json.loads(raw);cs={m:classes(m) for m in range(1,8)};y=data['counts']['hybrid_integer'];v=[];off=0
 for m,c in cs.items():
  v.extend(F(z*(1<<((m-1)*(m-2)//2)),math.comb(59,m)*sz) for z,sz in zip(y[off:off+len(c['reps'])],c['sizes']));off+=len(c['reps'])
 moments=[sum(a*b for a,b in zip(row,v)) for row in coefficients()];assert moments==[18,7,65,-5,1649,-253,46841,-6853]
 # Recheck the inherited full finite model from integer counts, not its flag.
 vals={};off=0
 for m,c in cs.items():
  vals[str(m)]=list(map(str,v[off:off+len(c['reps'])]));off+=len(c['reps'])
 js={'scope':'Inherited hybrid finite model, not a real line configuration','N':59,'dimension':18,'max_points':7,'harmonic_degree':8,'triangle_count':18214,'localize':True,'mixed_tensor4':True,'symmetric_tensor6':True,'frame_localizing':True,'class_representatives':data['class_representatives'],'relative_densities':vals}
 with tempfile.TemporaryDirectory() as tmp:
  f=Path(tmp)/'inherited.json';f.write_text(json.dumps(js));inherited=condition_exact.check(f);support=support_check(f)
 assert inherited['verified'] and support['passes']
 atomic=atomic_check(list(map(int,moments)));cyc=cycle_check();raw_table=(P/'eight-point-table.json').read_bytes();tab=table();orb=json.loads((P/'orbits8.json').read_text());assert len(tab)==243
 for r,rep in zip(tab,orb['representatives']):
  assert r['mask']==rep;S=matrix(8,rep);G=S+5*np.eye(8,dtype=np.int64)
  ok,_=psd_ldl([[F(int(z)) for z in row] for row in G]);assert ok==r['locally_psd']
  counts=[0]*54
  for j in range(8):counts[int(cs[7]['ids'][encode(np.delete(np.delete(S,j,0),j,1))])]+=1
  assert counts==r['seven_subsets']
  forbidden=r['index'] in (148,238)
  assert r['admissible_for_current_test']==bool(ok and not forbidden)
  if 'new_odd_unit' in r:
   c=np.array(r['new_odd_unit']);assert sum(c)%2 and int(c@G@c)==1
 assert sum(r['locally_psd'] for r in tab)==215
 assert sum(r['admissible_for_current_test'] for r in tab)==213
 cert=json.loads((P/'eight-point-extension.json').read_text());w=[F(a) for a in cert['counts']];assert all(z>=0 for z in w)
 assert sum(w)==math.comb(59,8)
 for j in range(54):assert sum(a*tab[i]['seven_subsets'][j] for i,a in zip(cert['support_indices'],w))==52*y[30+j]
 assert all(tab[i]['admissible_for_current_test'] for i in cert['support_indices'])
 result={'verified':True,'base_commit':'acb6f457a7bbf1cce3f8309a0b655ebe0498a836','source_count_sha256':hashlib.sha256(raw).hexdigest(),'inherited_model_fresh_check':{'verified':True,'PSD_blocks':inherited['total_psd_blocks']+2,'integer_inequalities':inherited['integer_inequalities_checked']},'atomic_trace':atomic,'positive_mass_contrast':gauss_check(list(map(int,moments))),'coprime_cycles':cyc,
  'eight_point_check':{'full_switching_class_count':243,'PSD_classes':215,'complete_odd_unit_forbidden_classes':[148,238],'remaining_projective_hypermetric_classes':213,'seven_point_marginal_extension_exact':True,'extension_support_size':len(w),'extension_count_sum':str(sum(w)),'eight_point_integer_extension_known':False,'scope':'Marginals with all signed eight-point hypermetric tests, not full eight-point SDP or a line construction'},
  'source_table_sha256':hashlib.sha256(raw_table).hexdigest(),'seconds':time.monotonic()-st}
 (P/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False,indent=2));return result
if __name__=='__main__':run()
