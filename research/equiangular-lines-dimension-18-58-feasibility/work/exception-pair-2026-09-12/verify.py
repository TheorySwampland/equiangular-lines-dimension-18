"""Exact verification of the minimum four-exception (2,1,1) exclusion.

No optimizer, floating arithmetic, old scalar witness, or spectrum list is
used. A rational Gram-factor/SOS certificate is checked with a rigorous
box correction; exact dual stationarity is not assumed.
"""
from fractions import Fraction as F
from pathlib import Path
from copy import deepcopy
import base64,hashlib,json,time,zlib
from model import build,quadratic_linear,addto

HERE=Path(__file__).resolve().parent

def read_certificate():
 raw=zlib.decompress(base64.b64decode((HERE/'certificate.json.zlib.b64').read_bytes(),validate=False))
 return json.loads(raw),raw


def rows_and_caps(m):
 rows=list(m['rows']);upper=[F(1)]*m['nv']
 for j,(lo,hi) in enumerate(m['bounds']):
  if lo is not None:rows.append(({j:F(1)},-lo,'probability_lower_bound'))
  if hi is not None:rows.append(({j:F(-1)},hi,'probability_upper_bound'))
 for i,v in enumerate(m['id1']):upper[v]=min(upper[v],F(m['caps'][i],m['n']))
 for (i,j,s),v in m['id2'].items():
  upper[v]=min(upper[v],F(m['caps'][i],m['n']),F(m['caps'][j],m['n']))
 return rows,upper


def check(data):
 if data['name']!='double':raise ValueError('Certificate is only for (2,1,1).')
 m=build('double');D=data['denominator']
 if not isinstance(D,int) or D<=0:raise ValueError('Bad denominator')
 if len(data['gram_factors'])!=3:raise ValueError('Three moment blocks required')
 coeff={};constant=F(0);terms=0
 for k,Z in enumerate(data['gram_factors']):
  d=m['dims'][k]
  if not Z or any(len(row)!=d or any(not isinstance(x,int) for x in row) for row in Z):
   raise ValueError('Invalid integer Gram factor')
  Y=[[sum(z[i]*z[j] for z in Z) for j in range(d)] for i in range(d)]
  row,c=quadratic_linear(m,k,Y);constant+=c/(D*D);terms+=len(Z)
  for j,v in row.items():addto(coeff,j,v/(D*D))
 rows,upper=rows_and_caps(m)
 for field,source,positive in [('eq_weights',m['eq'],False),('inequality_weights',rows,True)]:
  used=set()
  for j,w in data[field]:
   if not isinstance(j,int) or not 0<=j<len(source) or j in used:raise ValueError('Bad row index')
   used.add(j);w=F(w)
   if positive and w<0:raise ValueError('Negative inequality weight')
   row,c,_=source[j];constant+=w*c
   for i,v in row.items():addto(coeff,i,w*v)
 # Every singleton variable is bounded by its type capacity /49.
 # Every pair probability is <= either endpoint marginal, by nonnegative
 # pair probabilities and their exact marginal equations.
 correction=sum(max(F(0),v)*upper[i] for i,v in coeff.items())
 bound=constant+correction
 if bound>=F(-1,40000):raise ValueError('No advertised strict gap')
 if str(bound)!=data['box_upper_bound'] or str(constant)!=data['constant']:
  raise ValueError('Published arithmetic does not match reconstruction')
 return {'verified':True,'scope':'No 58-line configuration of base size five has a minimum-exception negative five-core of shape (2,1,1). Not general 58 nonexistence.',
  'anchor_order':9,'anchor_rank':9,'outside_points':49,'residual_dimension_bound':9,
  'one_point_signatures':m['nt'],'anchor_group_order':len(m['maps']),
  'allowed_unordered_type_sign_pairs':len(m['pairs']),
  'single_orbits':len(set(m['id1'])),'pair_orbits':len(set(m['id2'].values())),
  'probability_variables':m['nv'],'marginal_rows_including_redundancy':len(m['eq']),
  'structural_inequalities_before_probability_bounds':len(m['rows']),
  'matrix_orders':m['dims'],'rational_squares_by_degree':list(map(len,data['gram_factors'])),
  'total_rational_squares':terms,'equation_weights':len(data['eq_weights']),
  'nonnegative_inequality_weights':len(data['inequality_weights']),
  'gram_factor_denominator':D,'constant':str(constant),'box_correction':str(correction),
  'exact_upper_bound':str(bound),'advertised_upper_bound':'-1/40000',
  'negative_core_shapes_remaining_after_inherited_reductions':[[2],[1,1],[3],[2,1],[1,1,1],[1,1,1,1]],
  'base_six_branch_closed':False,'four_distinct_exceptions_closed':False,'general_58_decided':False,
  'new_complete_parent_spectra_excluded':0,'status_58':'active','status_59_optimization':'pending'}


def run():
 start=time.monotonic();data,raw=read_certificate();result=check(data);mutations=[]
 bad=deepcopy(data);bad['inequality_weights'][0][1]='-1';mutations.append(('negative_inequality_weight',bad))
 bad=deepcopy(data);bad['gram_factors'][0][0].pop();mutations.append(('wrong_matrix_order',bad))
 bad=deepcopy(data);bad['name']='single';mutations.append(('wrong_exception_shape',bad))
 bad=deepcopy(data);bad['constant']='0';mutations.append(('corrupt_reported_constant',bad))
 rejected=[]
 for name,bad in mutations:
  try:check(bad)
  except (ValueError,AssertionError,IndexError):rejected.append(name)
  else:raise AssertionError('Invalid certificate accepted: '+name)
 result.update(certificate_sha256=hashlib.sha256(raw).hexdigest(),mutations_rejected=rejected,seconds=time.monotonic()-start)
 (HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 return result

if __name__=='__main__':print(json.dumps(run(),ensure_ascii=False,indent=2))
