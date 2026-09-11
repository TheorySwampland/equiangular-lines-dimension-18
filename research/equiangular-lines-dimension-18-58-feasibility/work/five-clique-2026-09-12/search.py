"""Optional numerical discovery, never an exclusion certificate.

Eigenvectors propose rational quadratic cuts for the exact coefficient model.
Only verify.py and the written positivity argument justify the frozen theorem.
"""
from fractions import Fraction as F
from pathlib import Path
import argparse
import json
import time
import numpy as np
from scipy.optimize import linprog
from model import blocks, classes, matrix, negative_cliques, quadratic_coefficients


def run(iterations=45):
    start = time.monotonic()
    model = blocks(58)
    reps = classes(6)[0]
    allowed = [i for i, r in enumerate(reps) if not negative_cliques(matrix(6, r))]
    numeric = {k: np.array(B, dtype=float)[allowed] for k, B in model.items()}
    cuts, labels, log = [], [], []
    def add(key, z):
        row = quadratic_coefficients(model[key], z)
        scale = max(abs(row[i]) for i in allowed)
        if not scale:
            return
        cuts.append([x/scale for x in row])
        labels.append({'anchor':key[0], 'degree':key[1], 'vector':list(map(str, z))})
    for key, B in model.items():
        for i in range(len(B[0])):
            add(key, [F(i == j) for j in range(len(B[0]))])
    solved = None
    for iteration in range(iterations):
        A = np.array(cuts, dtype=float)[:, allowed]
        solved = linprog([0]*len(allowed)+[-1],
                         A_ub=np.column_stack((-A, np.ones(len(A)))), b_ub=np.zeros(len(A)),
                         A_eq=[[1]*len(allowed)+[0]], b_eq=[1],
                         bounds=[(0,None)]*len(allowed)+[(None,None)], method='highs')
        if not solved.success:
            raise RuntimeError('Discovery LP failed: '+solved.message)
        x, margin, count = solved.x[:-1], float(solved.x[-1]), 0
        for key, B in numeric.items():
            eigenvalues, U = np.linalg.eigh(np.einsum('v,vij->ij', x, B))
            for i, eigenvalue in enumerate(eigenvalues):
                if eigenvalue < -1e-10:
                    add(key, [F(round(v*10000), 10000) for v in U[:,i]])
                    count += 1
        log.append({'iteration':iteration, 'numerical_margin':margin, 'new_quadratic_cuts':count})
        if count == 0:
            break
    # All data here are a proposal, including a negative floating margin.
    result = {'scope':'Numerical discovery only; no nonexistence certificate',
              'N':58, 'dimension':18, 'allowed_indices':allowed,
              'iterations':log, 'quadratic_labels':labels,
              'numerical_margin':float(solved.x[-1]), 'seconds':time.monotonic()-start}
    Path(__file__).with_name('search-proposal.json').write_text(json.dumps(result,indent=2)+'\n')
    return {'scope':result['scope'], 'iterations':len(log),
            'numerical_margin':result['numerical_margin'], 'seconds':result['seconds']}

if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('--iterations',type=int,default=45)
    args=p.parse_args()
    if args.iterations <= 0:
        p.error('iterations must be positive')
    print(json.dumps(run(args.iterations),indent=2))
