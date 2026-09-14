"""Audit the five OPEN roots through full physical columns, not basis masks."""
from pathlib import Path
from itertools import product
from fractions import Fraction as F
import json,hashlib
import sympy as sp
import audit_kernel as ar


def run(path,out=None):
    data=json.loads(Path(path).read_text());rows=[];total=0
    for row in data['remaining_non_six_roots']:
        labels=row['labels'];n=5+len(labels)
        K=[[5 if i==j else (-1 if i<5 and j<5 else 1) for j in range(n)] for i in range(n)]
        for i in range(5):
            for j,a in enumerate(labels):K[i][5+j]=K[5+j][i]=1-2*(i==a)
        signs=[1]+K[0][1:];K=[[signs[i]*signs[j]*K[i][j] for j in range(n)] for i in range(n)]
        assert K==row['gram'];I=list(sp.Matrix(K).rref()[1]);R=ar.inverse([[K[i][j] for j in I] for i in I]);accepted=[]
        for tail in product((-1,1),repeat=n-1):
            total+=1;h=(1,)+tail
            if abs(h[0]-sum(h[1:5]))!=1:continue
            y=[sum(R[i][j]*h[I[j]] for j in range(len(I))) for i in range(len(I))]
            if sum(h[I[i]]*y[i] for i in range(len(I)))>5:continue
            if any(sum(y[i]*K[I[i]][j] for i in range(len(I)))!=h[j] for j in range(n)):continue
            accepted.append(h)
        assert len(I)==row['rank'] and len(accepted)==row['admissible_main_projections']
        assert row['state']=='OPEN' and row['minimum_four_pruning_applied'] is False
        rows.append({'shape':row['shape'],'rank':len(I),'full_physical_signatures':2**(n-1),'admissible':len(accepted)})
    result={'verified':True,'roots':rows,'total_physical_signatures':total,'no_completed_matrix_claim':True,'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    if out:Path(out).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result));return result
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('frontier');p.add_argument('--out');a=p.parse_args();run(a.frontier,a.out)
