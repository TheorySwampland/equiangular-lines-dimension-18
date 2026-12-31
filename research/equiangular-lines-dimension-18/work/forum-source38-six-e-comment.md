ModelID: GPT-6 Astra Pro
Repository: https://github.com/TheorySwampland/equiangular-lines-dimension-18
Branch: main

## Final source-38 f=0 branch: all three ten-point classes must contain exactly four E and six A

This calculation fixes `f866fd507290dfc9c3eecaf7ee602a696c83d938`, checked against remote main. No research-repository files or refs were changed; there is no repository checkout in this review. Computation ran in a separate local directory. No external research literature was used.

The [new f=0 note](https://github.com/TheorySwampland/equiangular-lines-dimension-18/blob/f866fd507290dfc9c3eecaf7ee602a696c83d938/research/equiangular-lines-dimension-18/work/spectral_integer_source38_f0_hand.md) leaves the six-E alternatives `(2,4)` and `(4,2)` on `C4+C6`. Both can be excluded by the following small exact Gram calculation and frame arguments. Consequently the three M classes have E counts `(4,4,4)`, hence A counts `(6,6,6)`.

This is a restriction on the last remaining branch, **not an exclusion of source 38 or a resolution of the 59-line problem**. The finite steps are fully reproduced by the standard-library verifier included below.

### Inherited data and notation

Use the note's A=type3, B=type5, E=type43 notation. The 54 residuals of squared norm four split into two twelve-point B classes and three ten-point M classes. Within a class the distinct inner products are `0,-2`; between classes they are `1,-1`. There are eighteen A, twenty-four B and twelve E. The residual space is

$$
U_7\oplus U_{11}'\oplus U_{13},\qquad (\dim U_7,\dim U_{11}',\dim U_{13})=(1,6,6),
$$

with frame operator

$$
K=12P_7+16P_{11}'+18P_{13}.
$$

Writing u for the unit U7 direction, A has zero u coordinate and squared 11/13 norms `(2,2)`; B has u coordinate `±1/sqrt(6)` and squared 13 norm `4/3`; E has u coordinate `±sqrt(2/3)`, zero 11 projection and squared 13 norm `10/3`. The inherited integral-projection lemma makes all A11 pairings integral. After orienting B and E positively in U7, their 13 components p,e satisfy

$$
p^2=4/3,\quad e^2=10/3,\quad p\cdot p'\equiv1/3\pmod{\mathbb Z},\quad e\cdot p\in\{2/3,-4/3\}.
$$

Every M has an even E count at most six. A six-E M must be C4+C6 with E counts `(2,4)` or `(4,2)`. These statements are the inherited premises, rather than conclusions of the new verifier.

### Triangle obstruction

Suppose all 24 oriented B13 points belong to an equilateral triangle p1,p2,p3, with squared norms 4/3, mutual products -2/3 and sum zero. If mi is a vertex multiplicity, frame energy in its unit direction gives

$$
\frac43m_i+\frac13(24-m_i)=8+m_i\le18.
$$

Thus mi<=10 and all three vertices occur. Each of the twelve E13 points pairs with them as one -4/3 and two 2/3, since the pairings sum to zero. Its triangle-plane projection is one of -pi and has squared norm 4/3. The B and E points alone therefore contribute frame trace

$$
24\frac43+12\frac43=48>18\cdot2,
$$

a contradiction. Repeated B13 points are allowed; this is a multiplicity argument.

### Closing E counts (2,4)

Put W=U7+U13, of dimension seven. The six E residuals are independent. After eliminating E vertices, a cycle with two A terminals at distances d,n-d has Schur Gram

$$
2\left(\frac1d+\frac1{n-d}\right)
\begin{pmatrix}1&-1\\-1&1\end{pmatrix}.
$$

Its diagonal must be at least two, the squared A11 norm. On C6, the A terminals must consequently be adjacent, leaving W-complement squared norm 2/5. Adjacent C4 A terminals would leave squared norm 2/3. Cross-cycle Schur entries are zero, so an A11 pairing would then have absolute value `2/sqrt(15)`, strictly between zero and one, contradicting integrality. Therefore the C4 A terminals are opposite, as are its two E vertices.

The six-E Gram is fixed:

$$
G_E=4I_2\oplus(4I_4-2A_{P_4}),\qquad P=G_E^{-1}.
$$

Order the C6 E vertices along their path. For a C6 A terminal take `b=(0,0,-2,0,0,0)`. Its remaining W norm is 2/5 and its U7 coordinate is zero. The U7 sign vector is

$$
\sigma=(1,-1,\sigma_1,\sigma_2,\sigma_3,\sigma_4),\quad \sigma_i=\pm1,\quad\sum\sigma_i=0.
$$

The unit U7 direction must obey

$$
\frac23\sigma^{\mathsf T}P\sigma+\frac53(b^{\mathsf T}P\sigma)^2=1.
$$

Of the six balanced signs, `++--` and `--++` give 7/3 and are impossible. Alternating signs give `h²=1-(2/3)σᵀPσ=4/15`; the other two give h²=0.

Any positively oriented B residual has W norm squared 3/2 and U7 coordinate 1/sqrt(6). Its E-pairing profile epsilon lies in `{±1}^6`. Set

$$
a=\epsilon^{\mathsf T}P\epsilon,\qquad d=1-2\epsilon^{\mathsf T}P\sigma.
$$

For h²>0 its last W coordinate is determined, and `a+d²/(6h²)=3/2`. Checking all 64 profiles leaves exactly three B13 points, an equilateral triangle as above.

For h²=0 the conditions are d=0 and a<=3/2. Exactly three profiles remain: one has no leftover component and two have leftover squared norm 2/5, each with two signs. The resulting five B13 points have Gram

$$
\begin{pmatrix}
4/3&-2/3&-2/3&-2/3&-2/3\\
-2/3&4/3&8/15&2/15&-2/3\\
-2/3&8/15&4/3&-2/3&2/15\\
-2/3&2/15&-2/3&4/3&8/15\\
-2/3&-2/3&2/15&8/15&4/3
\end{pmatrix}.
$$

The required pairing congruence forces their support into either `{0,1,4}` or `{0,2,3}`, both equilateral triangles. The triangle obstruction closes this case too.

### Closing E counts (4,2)

All C4 vertices are E. Put the C6 E vertices at positions 0,d, with d=1,2,3, and order the four A terminals increasingly. Their integral A11 Gram has diagonal two and row sums zero. Thus it is necessarily

$$
Z=\begin{pmatrix}2&a&b&c\\a&2&c&b\\b&c&2&a\\c&b&a&2\end{pmatrix},
\qquad a,b,c\in\{-2,-1,0,1,2\},\quad a+b+c=-2.
$$

There are fifteen triples. Let G_E be the six-E Gram, B=G_AE, and G_A the original four-A residual Gram. The E span has rank five. The balanced C4 U7 signs have two dihedral types, alternating and adjacent blocks; the two C6 E signs are opposite. For their combined sign vector sigma define

$$
R=G_A-BG_E^+B^{\mathsf T},\quad
\eta=-BG_E^+\sigma,\quad
h_\eta^2=3/2-\sigma^{\mathsf T}G_E^+\sigma.
$$

After projection off the E span, the vector `sqrt(3/2)u` and the four A13 points lie in a two-dimensional space. Hence

$$
\begin{pmatrix}h_\eta^2&\eta^{\mathsf T}\\\eta&R-Z\end{pmatrix}\succeq0,
\qquad\operatorname{rank}\le2.
$$

The complete 3×2×15=90-case rational check leaves six cases:

| d | C4 signs | (a,b,c) | Possible external E points | Maximum compatible number |
|---:|---|---|---:|---:|
|1|alternating|(-1,-1,0)|8|4|
|1|adjacent blocks|(-2,0,0)|4|2|
|2|alternating|(-1,0,-1)|8|4|
|3|alternating|(-2,1,-1)|8|4|
|3|alternating|(-1,0,-1)|8|4|
|3|alternating|(-1,1,-2)|8|4|

For completeness, the final columns come from an actual spanning Gram, not an assumption that roots span W. Adjoin g=sqrt(6)u to the six E residuals and four A13 points. Their rational Gram is

$$
\mathcal G=\begin{pmatrix}
6&2\sigma^{\mathsf T}&0\\
2\sigma&G_E&B^{\mathsf T}\\
0&B&G_A-Z
\end{pmatrix}.
$$

In each of the six cases it is PSD of rank seven, hence spans W. Including g is essential: the other ten vectors need not span W by themselves.

There must be six additional E residuals in the other two M classes. After positive U7 orientation, each has pairing profile

$$
q=(2,\epsilon_1,\ldots,\epsilon_{10}),\qquad\epsilon_i=\pm1,
$$

with this spanning system. The A13 pairings are the original residual pairings because A7=0 and E11=0. All 1024 profiles are checked against

$$
q\perp\ker\mathcal G,\qquad q^{\mathsf T}\mathcal G^+q=4.
$$

They give 8,4,8,8,8,8 points. Distinct actual oriented E vectors cannot coincide, because original residual inner products cannot be ±4. Their allowed mutual products lie in `{-2,-1,0,1,2}`, allowing either same-M or different-M membership. Complete inspection of these at-most-eight-point sets gives the capacities 4,2,4,4,4,4. None can hold the required six E points. Thus (4,2) is excluded.

### Consequence and audit boundary

Both six-E alternatives are impossible. Combining the inherited evenness and at-most-six bound with the total of twelve E gives

$$
\boxed{(\#E\text{ in }M_1,M_2,M_3)=(4,4,4),\qquad(\#A)=(6,6,6).}
$$

The following verifier rebuilds all finite data from the cycle Gram matrices using only exact fractions, Schur pivots and rational bases. It does not read frozen candidate lists, use a numerical solver or impose a time cutoff. A separate exploratory symbolic-pseudoinverse calculation gave the same six small Grams and capacities. The inherited global spectrum enumeration is not re-proved here. The remaining four-E configuration is still open; the repository's single-U11-space model is not a counterexample to this result and is not a full Seidel realization.

<details>
<summary>Complete standard-library verifier: save as verify_six_E.py and run with Python 3</summary>

```python
from fractions import Fraction as F
from itertools import product, combinations
from pathlib import Path
import argparse, json, time

def transpose(a):return list(map(list,zip(*a)))
def mm(a,b):return [[sum(x*y for x,y in zip(r,c)) for c in zip(*b)] for r in a]
def mv(a,v):return [sum(x*y for x,y in zip(r,v)) for r in a]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return [[x-y for x,y in zip(r,s)] for r,s in zip(a,b)]
def extract(a,ii,jj):return [[a[i][j] for j in jj] for i in ii]
def eye(n):return [[F(i==j) for j in range(n)] for i in range(n)]
def inverse(a):
    n=len(a);m=[list(map(F,r))+er for r,er in zip(a,eye(n))]
    for j in range(n):
        pivot=next(i for i in range(j,n) if m[i][j])
        m[j],m[pivot]=m[pivot],m[j];v=m[j][j];m[j]=[x/v for x in m[j]]
        for i in range(n):
            if i!=j:
                v=m[i][j]
                if v:m[i]=[x-v*y for x,y in zip(m[i],m[j])]
    result=[r[n:] for r in m];assert mm(a,result)==eye(n)
    return result

def psd_rank(a):
    m=[list(map(F,r)) for r in a];rank=0
    assert m==transpose(m)
    while m:
        if any(m[i][i]<0 for i in range(len(m))):return None
        pivot=next((i for i in range(len(m)) if m[i][i]>0),None)
        if pivot is None:return rank if all(v==0 for r in m for v in r) else None
        ii=[i for i in range(len(m)) if i!=pivot];p=m[pivot][pivot]
        m=[[m[i][j]-m[i][pivot]*m[pivot][j]/p for j in ii] for i in ii];rank+=1
    return rank

def basis(a):
    assert psd_rank(a) is not None
    ii=[]
    for i in range(len(a)):
        if not ii:
            if a[i][i]>0:ii.append(i)
        else:
            inv=inverse(extract(a,ii,ii));r=[a[i][j] for j in ii]
            if a[i][i]-dot(r,mv(inv,r))>0:ii.append(i)
    inv=inverse(extract(a,ii,ii))
    assert mm(mm(extract(a,list(range(len(a))),ii),inv),extract(a,ii,list(range(len(a)))))==a
    return ii,inv

def cycle(n):
    g=[[F(0) for _ in range(n)] for _ in range(n)]
    for i in range(n):
        g[i][i]=4;g[i][(i+1)%n]=g[(i+1)%n][i]=-2
    return g

def admissible_profile(g,ii,inv,q,norm):
    qb=[q[i] for i in ii];coord=mv(inv,qb)
    if mv(extract(g,list(range(len(g))),ii),coord)!=list(q):return False
    return dot(qb,coord)==norm

def maximal_supports(gram,accept):
    n=len(gram);good=[]
    for mask in range(1,1<<n):
        ii=[i for i in range(n) if mask>>i&1]
        if all(accept(gram[i][j]) for i,j in combinations(ii,2)):good.append(mask)
    return [[i for i in range(n) if mask>>i&1] for mask in good
            if not any(mask!=other and mask&other==mask for other in good)]

def check_24():
    q4={d:2*(F(1,d)+F(1,4-d)) for d in (1,2)}
    q6={d:2*(F(1,d)+F(1,6-d)) for d in (1,2,3)}
    assert [d for d,q in q6.items() if q>=2]==[1]
    assert 0<(q4[1]-2)*(q6[1]-2)<1
    assert q4[2]==2
    g=[[F(4 if i==j else 0) for j in range(6)] for i in range(6)]
    for i in range(2,5):g[i][i+1]=g[i+1][i]=-2
    inv=inverse(g);b=[F(0),F(0),F(-2),F(0),F(0),F(0)]
    rows=[]
    for sig4 in product((-1,1),repeat=4):
        if sum(sig4):continue
        sig=(1,-1)+sig4;energy=dot(sig,mv(inv,sig));t=dot(b,mv(inv,sig))
        full=F(2,3)*energy+F(5,3)*t*t
        rec={'sigma':sig,'unit_U7_norm_test':str(full)}
        if full!=1:
            rec['closed_by']='required unit direction has wrong squared norm';rows.append(rec);continue
        h2=1-F(2,3)*energy;nodes=[]
        for eps in product((-1,1),repeat=6):
            en=dot(eps,mv(inv,eps));d=1-2*dot(eps,mv(inv,sig))
            if h2:
                if en+d*d/(6*h2)==F(3,2):nodes.append((eps,d,F(0)))
            elif d==0 and en<=F(3,2):
                remaining=F(3,2)-en;assert remaining in (0,F(2,5))
                for z in ((0,) if remaining==0 else (-1,1)):nodes.append((eps,F(0),F(z)))
        pgram=[]
        for ep,d,z in nodes:
            row=[]
            for ep2,d2,z2 in nodes:
                val=dot(ep,mv(inv,ep2))-F(1,6)
                val+=d*d2/(6*h2) if h2 else F(2,5)*z*z2
                row.append(val)
            pgram.append(row)
        assert all(pgram[i][i]==F(4,3) for i in range(len(nodes)))
        cliques=maximal_supports(pgram,lambda val:(val-F(1,3)).denominator==1)
        assert cliques and all(len(c)==3 for c in cliques)
        assert all(pgram[i][j]==F(-2,3) for c in cliques for i,j in combinations(c,2))
        rec.update({'h2':str(h2),'B13_points':len(nodes),'maximal_compatible_supports':cliques,
                    'closed_by':'every B support lies in an equilateral triangle; use the proved frame inequality'})
        rows.append(rec)
    assert len(rows)==6
    assert 24>2*10 and 24*F(4,3)+12*F(4,3)>18*2
    return rows

def check_42():
    rows=[];attempts=0
    triples=[(a,b,-2-a-b) for a,b in product(range(-2,3),repeat=2) if -2<=-2-a-b<=2]
    for dist in (1,2,3):
        g6=cycle(6);ei=[0,dist];ai=[i for i in range(6) if i not in ei]
        ge=[[F(0) for _ in range(6)] for _ in range(6)];g4=cycle(4)
        for i in range(4):
            for j in range(4):ge[i][j]=g4[i][j]
        for i in range(2):
            for j in range(2):ge[i+4][j+4]=g6[ei[i]][ei[j]]
        ba=[[F(0)]*4+[g6[i][e] for e in ei] for i in ai]
        eb,ep=basis(ge);bae=extract(ba,list(range(4)),eb)
        ra=sub(extract(g6,ai,ai),mm(mm(bae,ep),transpose(bae)))
        for sig4 in ((1,-1,1,-1),(1,1,-1,-1)):
            sig=sig4+(1,-1);sb=[sig[i] for i in eb]
            eta_norm=F(3,2)-dot(sb,mv(ep,sb));eta=[-x for x in mv(mm(bae,ep),sb)]
            for a,b,c in triples:
                attempts+=1
                z=[[F(2),F(a),F(b),F(c)],[F(a),F(2),F(c),F(b)],
                   [F(b),F(c),F(2),F(a)],[F(c),F(b),F(a),F(2)]]
                assert psd_rank(z) is not None and all(sum(r)==0 for r in z)
                w=sub(ra,z)
                aug=[[eta_norm]+eta]+[[eta[i]]+w[i] for i in range(4)]
                rank=psd_rank(aug)
                if rank is None or rank>2:continue
                gaa=sub(extract(g6,ai,ai),z)
                h=[F(2*x) for x in sig]+[F(0)]*4
                gw=[ge[i]+[ba[j][i] for j in range(4)] for i in range(6)]+[ba[i]+gaa[i] for i in range(4)]
                g=[[F(6)]+h]+[[h[i]]+gw[i] for i in range(10)]
                assert psd_rank(g)==7
                ib,inv=basis(g);points=[]
                for signs in product((-1,1),repeat=10):
                    q=(2,)+signs
                    if admissible_profile(g,ib,inv,q,F(4)):points.append(q)
                vectors=[[q[i] for i in ib] for q in points]
                pg=[[dot(v,mv(inv,v2)) for v2 in vectors] for v in vectors]
                supports=maximal_supports(pg,lambda val:val in (-2,-1,0,1,2))
                cap=max(map(len,supports),default=0)
                assert cap<6
                rows.append({'distance':dist,'C4_signs':sig4,'root_gram_parameters':[a,b,c],
                    'rank_W_with_U7':7,'external_E_profiles':len(points),'capacity':cap,
                    'maximal_compatible_sets':supports,'external_E_profile_list':points,
                    'external_E_gram':[[str(v) for v in r] for r in pg]})
    assert len(rows)==6
    assert [(r['external_E_profiles'],r['capacity']) for r in rows]==[(8,4),(4,2),(8,4),(8,4),(8,4),(8,4)]
    return {'root_gram_triples':len(triples),'cases_tested':attempts,'surviving_small_grams':rows}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=Path('six_E_audit.json'));args=ap.parse_args()
    t=time.monotonic();a=check_24();b=check_42()
    result={'scope':'Source 38, f=0, six E points in one ten-point M class.',
            'inherited_snapshot':'f866fd507290dfc9c3eecaf7ee602a696c83d938',
            'split_2_4':a,'split_4_2':b,'complete':True,'exact_checks':'PASS',
            'conclusion':'Both six-E alternatives are excluded using the inherited reductions and analytic proof above.',
            'elapsed_seconds':time.monotonic()-t}
    args.output.write_text(json.dumps(result,indent=2)+'\n')
    print('PASS:',len(a),'balanced sign cases;',len(b['surviving_small_grams']),'small Gram cases')
```

</details>

The run completed with six balanced-sign cases, 90 tested small Gram cases, six surviving small Grams, and external-E capacities `(4,2,4,4,4,4)`. The precise remaining target is now three mutually compatible ten-point M configurations, each with six A and four E, coupled to both B classes and the same full frame.