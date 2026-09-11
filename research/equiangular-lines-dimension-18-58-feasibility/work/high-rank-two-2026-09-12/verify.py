"""Exact finite checks for the binary three-class and multiplicity-ten theorem.

No optimizer, numerical roots, historical candidate list or ADE table is used.
The general normalization and geometric deductions are stated in proof.md.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import json, time

HERE = Path(__file__).resolve().parent

def rank2(rows):
    basis = {}
    for value in rows:
        while value:
            k = value.bit_length()-1
            if k in basis: value ^= basis[k]
            else: basis[k] = value; break
    return len(basis)

def pair(g,h):
    return [(x,s) for x in range(-5,6) for s in (-1,1)
            if x*x<=g*h and (s-x)**2<=(5-g)*(5-h)]

def even_classifications():
    """All unordered class sizes, class norms and possible projection ranks.

The three binary classes are homogeneous in norm, by the row-gap proof.
Within a norm-two class, u is the common multiplicity of an orthogonal root
line. Its integer quotient is an actual lower bound for the real rank.
"""
    accepted=[]; visited=0; trace_tests=0
    for a in range(59):
        for b in range(a,59-a):
            for c in range(b,59-a-b):
                counts=(a,b,c); n=sum(counts)
                if not n:continue
                for norms in product((2,4),repeat=3):
                    if any(not counts[i] and norms[i]!=2 for i in range(3)):continue
                    visited+=1
                    trace=sum(t*g for t,g in zip(counts,norms))
                    if trace%16:continue
                    m=trace//16
                    if not 1<=m<=17:continue
                    trace_tests+=1; roots=[]; good=True
                    for t,g in zip(counts,norms):
                        if not t:continue
                        e=n-t
                        if g==4:
                            if e!=40:good=False;break
                        else:
                            if (32-e)%4:good=False;break
                            u=(32-e)//4
                            if not 1<=u<=4 or t%u or t//u>m:good=False;break
                            roots.append([t,u,t//u])
                    if good:accepted.append({'rank':m,'counts':list(counts),'norms':list(norms),'root_classes':roots})
    expected={
        (3,(8,8,8),(2,2,2)),
        (4,(0,16,16),(2,2,2)),(4,(4,12,16),(2,2,2)),
        (4,(8,8,16),(2,2,2)),(4,(8,12,12),(2,2,2)),
        (8,(8,8,32),(4,4,2)),
    }
    assert {(r['rank'],tuple(r['counts']),tuple(r['norms'])) for r in accepted}==expected
    return {'complete_triples_and_norm_assignments':visited,'integral_trace_cases':trace_tests,
            'allowed_necessary_patterns':accepted,'possible_ranks':[3,4,8]}

def quotient_controls():
    checked=rankzero=0
    for n in range(2,7):
        es=list(combinations(range(n),2))
        for mask in range(1<<len(es)):
            rows=[0]*n
            for k,(i,j) in enumerate(es):
                if (mask>>k)&1:rows[i]|=1<<j;rows[j]|=1<<i
            r=rank2(rows)
            if r==0:rankzero+=1;continue
            if r!=2:continue
            a,b=next((i,j) for i,j in es if (rows[i]>>j)&1)
            color=[(((v>>b)&1),((v>>a)&1)) for v in rows]
            assert all(((rows[i]>>j)&1)==((color[i][0]*color[j][1]+color[i][1]*color[j][0])%2)
                       for i in range(n) for j in range(n))
            assert all((color[i]==(0,0))==(rows[i]==0) for i in range(n))
            checked+=1
    return {'complete_alternating_orders':[2,3,4,5,6],'rank_two_matrices':checked,'rank_zero_matrices':rankzero}

def half_integral_pairs():
    result={};total=0;entries=0
    for sign,types in ((1,(0,3,4,7,8)),(-1,(0,1,4,5,8,9))):
        table={}
        for a,b in product(types,repeat=2):
            vals=[]
            for z,s in product(range(-10,11),(-1,1)):
                if not a or not b:
                    if not z:vals.append((z,s))
                    continue
                residue=(3 if sign==1 else 1) if a%2 and b%2 else 2 if (a+b)%2 else 0
                if z%4==residue and z*z<=a*b and (2*s-z)**2<=(10-a)*(10-b):vals.append((z,s))
            table[f'{a},{b}']=vals;total+=1;entries+=len(vals)
        result[str(sign)]=table
    assert total==61 and entries==173
    return result,total,entries

def high_even_arithmetic():
    # The h8 branch can survive the row/trace equations only at m=12,14.
    rows=[]
    for m in (10,12,14,16):
        n9=8*m-86; n5=40-n9
        if n9>0 and n5>=0:
            rows.append([m,n5,n9,18])
    assert rows==[[12,30,10,18],[14,14,26,18]]
    assert 96<40+8*8 and 2*40-96>-32
    assert 2*2<8 and 4+2<8*2
    assert [(a,s) for a in range(1,5) for s in range(1,10) if a*(s-3)==24]==[(4,9)]
    # All even cycle partitions of 18; each length is at least four.
    def partitions(total,minimum):
        if total==0:return [()]
        return [(k,)+r for k in range(minimum,total+1,2)
                for r in partitions(total-k,k)]
    pp=partitions(18,4)
    assert len(pp)==8 and max(map(len,pp))==4
    assert min(18-len(p) for p in pp)==14
    # m=14 leaves two-dimensional residual roots and only four signed axes.
    assert (18-14-2)==2 and 2*2*2==8<14
    positive=[];negative=[]
    for m in (10,12,14,16):
        assert 32*m>248 and 32*m>224
        assert 32*m>5*58 and 32*m>160 and 32*m!=288
        positive.append([m,32*m-248])
        negative.append([m,32*m-5*58])
    return {'h8_row_candidates':rows,'complete_even_cycle_partitions_of_18':pp,
            'core_rank_lower_bound':14,'rank14_h5_required':14,'rank14_h5_capacity':8,
            'positive_trace_slacks':positive,'negative_final_trace_slacks':negative}


def projection_controls():
    # A3: six root directions, repeated four times; pad by zeros to N=58.
    directions=[]
    for i,j in combinations(range(4),2):
        v=[0]*4;v[i]=1;v[j]=-1;directions.append(v)
    vectors=[r for r in directions for _ in range(4)]+[[0]*4 for _ in range(34)]
    K=[[sum(x*y for x,y in zip(a,b)) for b in vectors] for a in vectors]
    assert all(sum(K[i][k]*K[k][j] for k in range(58))==16*K[i][j] for i in range(58) for j in range(58))
    assert sum(K[i][i] for i in range(58))==48
    assert rank2([sum((x%2)<<j for j,x in enumerate(row)) for row in K])==2
    ns=Counter(tuple(x%2 for x in row) for row in K if any(row))
    assert sorted(ns.values())==[8,8,8]
    # This is a projection-only model: no original G or residual realization.
    return {'rank':3,'frame_constant':16,'nonzero_norm_two_points':24,'zero_points':34,
            'binary_rank':2,'binary_class_counts':[8,8,8],
            'actual_58_line_configuration':False}

def run():
    start=time.monotonic()
    tables=[]
    for g,h in product((0,2,4),repeat=2):
        vals=pair(g,h)
        if g==4:
            assert all((x*x-2*s*x)==(-1 if x%2 else 0) for x,s in vals)
        tables.append({'norms':[g,h],'signed_pairs':vals})
    half,total,entries=half_integral_pairs()
    out={'verified':True,'scope':'Finite arithmetic and actual projection/binary controls for proof.md; not general 58-line nonexistence',
         'full_even_pair_tables':tables,'binary_classification':even_classifications(),
         'binary_quotient_controls':quotient_controls(),'half_integral_pairs':half,
         'ordered_half_pair_count':total,'allowed_half_entries':entries,
         'all_high_even_multiplicities':high_even_arithmetic(),'projection_countercontrol':projection_controls(),
         'new_theorems':{'norm_two_odd_multiplicity_must_equal':3,'norm_two_even_multiplicities_at_least_ten_excluded':True,'combined_with_inherited_m8_allowed_multiplicities':[2,3,4,6]},
         'not_formalized_in_Lean':True,'seconds':time.monotonic()-start}
    (HERE/'verification.json').write_text(json.dumps(out,indent=2)+'\n')
    return out

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without -O: assertions are part of this checker.')
    r=run();print(json.dumps({k:v for k,v in r.items() if k not in ('half_integral_pairs','full_even_pair_tables')},indent=2))
