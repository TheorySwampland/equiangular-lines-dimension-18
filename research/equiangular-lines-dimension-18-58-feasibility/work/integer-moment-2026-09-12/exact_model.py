"""Rebuild the nine-anchor one/two-point domain using exact arithmetic only.

This is a necessary-data model. Its feasible probabilities are NOT an
assignment of 49 actual vectors, integral type counts, or a rank certificate.
"""
from fractions import Fraction as F
from itertools import combinations, product, permutations
from math import comb, lcm, prod
from functools import lru_cache


def inverse(A):
    n=len(A); M=[[F(x) for x in r]+[F(i==j) for j in range(n)] for i,r in enumerate(A)]
    for j in range(n):
        k=next(i for i in range(j,n) if M[i][j]);M[j],M[k]=M[k],M[j]
        z=M[j][j];M[j]=[x/z for x in M[j]]
        for i in range(n):
            if i!=j:
                z=M[i][j];M[i]=[a-z*b for a,b in zip(M[i],M[j])]
    return [r[n:] for r in M]


def signed_cores(G, containing=None):
    n=len(G)
    for C in combinations(range(n),5):
        if containing is not None and containing not in C:continue
        s=(1,)+tuple(-G[C[0]][j] for j in C[1:])
        if all(s[i]*s[j]*G[C[i]][C[j]]==-1 for i in range(5) for j in range(i)):
            yield C,s


def core_data(G,C,s):
    counts={};six=False
    for k in range(len(G)):
        if k in C:continue
        v=[s[j]*G[C[j]][k] for j in range(5)];sm=sum(v)
        if abs(sm)==5:six=True
        if abs(sm)==3:
            a=next(j for j in range(5) if v[j]*sm<0)
            counts[a]=counts.get(a,0)+1
    return six,counts


def forbidden(G):
    for C,s in signed_cores(G):
        six,counts=core_data(G,C,s)
        if six or any(v>1 for v in counts.values()):return True
    return False


def extend(B,b,c=None,sign=None):
    if c is None:return [r+[b[i]] for i,r in enumerate(B)]+[list(b)+[5]]
    return [r+[b[i],c[i]] for i,r in enumerate(B)]+[list(b)+[5,sign],list(c)+[sign,5]]


@lru_cache(None)
def geometry():
    B=[[5 if i==j else (-1 if i<5 and j<5 else (1 if i>=5 and j>=5 else 1-2*(abs(i-j)==5))) for j in range(9)] for i in range(9)]
    R=inverse(B);types=[];V=[]
    for T in combinations(range(5),2):
        for s in product((-1,1),repeat=4):
            b=tuple([1-2*(i in T) for i in range(5)]+list(s))
            g=sum(b[i]*R[i][j]*b[j] for i in range(9) for j in range(9))
            if g<=5:types.append((T,s));V.append(b)
    assert len(types)==104
    RV=[[sum(R[i][j]*b[j] for j in range(9)) for i in range(9)] for b in V]
    P=[[sum(a*b for a,b in zip(v,rv)) for rv in RV] for v in V]
    assert all((5*a).denominator==1 for r in P for a in r)
    A=[[int(5*a) for a in r] for r in P]
    U=[25-A[i][i] for i in range(104)]
    maps=[];lookup={t:i for i,t in enumerate(types)}
    for perm in permutations(range(4)):
        p=(*perm,4);mp=[]
        for T,s in types:
            t=tuple(sorted(p[i] for i in T));ss=[0]*4
            for i in range(4):ss[p[i]]=s[i]
            mp.append(lookup[t,tuple(ss)])
        maps.append(mp)
    return B,types,V,A,U,maps


def domain():
    B,types,V,A,U,maps=geometry();raw=[];allowed=[]
    assert not forbidden(B)
    for b in V:assert not forbidden(extend(B,b))
    for i in range(104):
        for j in range(i,104):
            for s in (-1,1):
                if (5*s-A[i][j])**2>U[i]*U[j]:continue
                raw.append((i,j,s))
                if not forbidden(extend(B,V[i],V[j],s)):allowed.append((i,j,s))
    return raw,allowed


def load_probabilities(data):
    assert data['N']==58 and data['main_count']==49 and data['ambient_dimension']==18
    assert data['anchor_exception_labels']==[0,1,2,3]
    assert data['tail_degree']==40 and F(data['limiting_matrix_gap'])==F(1,100000)
    B,types,V,A,U,maps=geometry();lookup={t:i for i,t in enumerate(types)}
    def idx(t):return lookup[tuple(t[0]),tuple(t[1])]
    p={};q={}
    for rec in data['point_orbits']:
        i=idx(rec['type']);v=F(rec['p']);assert v>=0
        for mp in maps:
            a=mp[i];assert a not in p or p[a]==v;p[a]=v
    for rec in data['pair_orbits']:
        i,j,s=idx(rec['left']),idx(rec['right']),rec['sign'];v=F(rec['p']);assert v>=0 and s in (-1,1)
        for mp in maps:
            a,b=sorted((mp[i],mp[j]));key=a,b,s
            assert key not in q or q[key]==v;q[key]=v
    assert set(p)==set(range(104))
    return [p[i] for i in range(104)],q


def structural_check(p,q,allowed):
    B,types,V,A,U,maps=geometry();n=49;allowed=set(allowed)
    assert sum(p)==1 and all(x>=0 for x in p)
    assert all(v==0 or k in allowed for k,v in q.items())
    def at(i,j,s):return q.get((min(i,j),max(i,j),s),F(0))
    slacks=[];ne=0;nc=0
    for i in range(104):
        assert sum(at(i,j,s) for j in range(104) for s in (-1,1))==p[i];ne+=1
        g=F(A[i][i],5);cap=min(n,int(4/(g-1))) if g>1 else n
        slacks += [F(cap,n)-p[i],(cap-1)*p[i]-(n-1)*sum(at(i,i,s) for s in (-1,1))]
    for C,s in signed_cores(B):
        fixed=sum(core_data(B,C,s)[1].values())
        val=n*sum(p[j] for j,b in enumerate(V) if abs(sum(s[k]*b[C[k]] for k in range(5)))==3)
        slacks += [val+fixed-4,5-fixed-val];nc+=1
    for i,b in enumerate(V):
        G=extend(B,b)
        for C,s in signed_cores(G,containing=9):
            fixed=sum(core_data(G,C,s)[1].values());extra=F(0)
            for j,bj in enumerate(V):
                for sign in (-1,1):
                    z=sum(s[k]*(sign if C[k]==9 else bj[C[k]]) for k in range(5))
                    if abs(z)==3:extra+=at(i,j,sign)
            slacks += [(n-1)*extra-(4-fixed)*p[i],(5-fixed)*p[i]-(n-1)*extra];nc+=1
    H=[]
    for i in range(4):
        hi=[a for a,(T,s) in enumerate(types) if i in T and s[i]==-1];H.append(hi)
        m1=n*sum(p[a] for a in hi)
        m2=m1+n*(n-1)*sum(at(a,b,s) for a in hi for b in hi for s in (-1,1))
        assert m2-7*m1+12==0;ne+=1
        for j in range(5):
            if j==i:continue
            cell=[a for a in hi if j in types[a][0]]
            slacks.append(1-n*sum(p[a] for a in cell))
            assert sum(at(a,b,s) for a in cell for b in cell for s in (-1,1))==0;ne+=1
    assert min(slacks)>=0,(min(slacks),slacks.index(min(slacks)))
    triangles=[]
    for i,j in combinations(range(9),2):
        fixed=sum(B[i][j]*B[i][k]*B[j][k]==-1 for k in range(9) if k not in (i,j))
        v=F(fixed)+n*sum(p[a] for a,b in enumerate(V) if B[i][j]*b[i]*b[j]==-1)
        triangles.append(v)
    return {'probability_equalities':ne,'core_minimality_rows':2*nc,'linear_inequalities':len(slacks),'minimum_linear_slack':str(min(slacks)),
            'negative_triangle_mean_range':list(map(str,[min(triangles),max(triangles)])),
            'negative_triangle_bound_passed':all(10<=x<=39 for x in triangles),
            'pivot_H_means':[str(n*sum(p[a] for a in hi)) for hi in H]}


def integer_matrix(M):
    D=lcm(*(x.denominator for row in M for x in row))
    return [[int(x*D) for x in row] for row in M],D


def positive_definite(M):
    """Fraction-free symmetric elimination; Sylvester's criterion, no tolerances."""
    A=[list(row) for row in M];n=len(A);prev=1;piv=[]
    assert all(A[i][j]==A[j][i] for i in range(n) for j in range(i))
    for k in range(n):
        a=A[k][k]
        if a<=0:raise ValueError(('Nonpositive leading principal minor',k,a))
        piv.append(a)
        for i in range(k+1,n):
            b=A[i][k]
            for j in range(i,n):
                z=a*A[i][j]-b*A[k][j];v,rem=divmod(z,prev)
                assert rem==0
                A[i][j]=A[j][i]=v
        prev=a
    return {'dimension':n,'positive_leading_minors':n,'largest_pivot_bits':max(x.bit_length() for x in piv)}


def moments(p,q,max_degree):
    B,T,V,A,U,maps=geometry();n=49;D=lcm(*(z.denominator for z in p),*(z.denominator for z in q.values()));pi=[int(z*D) for z in p];qi={k:int(v*D) for k,v in q.items()}
    # For k=0 keep the augmented constant coordinate and delete one type;
    # the deleted row is exactly the constant row minus all other type rows.
    # Zero-probability rows and columns vanish by nonnegativity and marginals.
    # On the positive support remove one type using the sum-to-constant kernel.
    support=[i for i,v in enumerate(p) if v];kept=support[:-1];index={i:k+1 for k,i in enumerate(kept)}
    size=len(support);M0=[[0]*size for _ in range(size)];M0[0][0]=n*D
    for i in kept:M0[0][index[i]]=M0[index[i]][0]=n*pi[i];M0[index[i]][index[i]]+=pi[i]
    for (i,j,s),v in qi.items():
        if i in index and j in index:
            a,b=index[i],index[j];M0[a][b]+=(n-1)*v
            if i!=j:M0[b][a]+=(n-1)*v
    yield 0,M0
    active=[i for i,u in enumerate(U) if u];idx={i:k for k,i in enumerate(active)};nn=len(active)
    keys=[k for k,v in qi.items() if v and k[0] in idx and k[1] in idx]
    prev={key:1 for key in keys};cur={key:7*(5*key[2]-A[key[0]][key[1]]) for key in keys};C=7
    for degree in range(1,max_degree+1):
        if degree>=2:
            C*=degree+6
            nxt={key:(2*degree+5)*(5*key[2]-A[key[0]][key[1]])*cur[key]-(degree-1)*(degree+5)*U[key[0]]*U[key[1]]*prev[key] for key in keys}
            prev,cur=cur,nxt
        M=[[0]*nn for _ in range(nn)]
        for i in active:M[idx[i]][idx[i]]=C*U[i]**degree*pi[i]
        for key in keys:
            i,j,s=key;a,b=idx[i],idx[j];val=(n-1)*qi[key]*cur[key];M[a][b]+=val
            if i!=j:M[b][a]+=val
        yield degree,M


def tail_check(p,q,K=40,gap=F(1,200000)):
    assert K%2==0 and K>=2
    B,T,V,A,U,maps=geometry();active=[i for i,v in enumerate(U) if v];idx={i:k for k,i in enumerate(active)};n=49;l=K//2;nn=len(active)
    L=[[[F(0) for _ in active] for _ in active] for _ in range(2)];err=[F(0)]*nn;bounds={}
    for parity in (0,1):
        for i in active:L[parity][idx[i]][idx[i]]=p[i]/n-gap
    def envelope(z):
        if z not in bounds:
            mom=F(1);val=F(0)
            for j in range(l+1):
                if j: mom*=F(2*j-1,2*j+6)
                val+=comb(l,j)*z**(l-j)*(1-z)**j*mom
            bounds[z]=val
        return bounds[z]
    for (i,j,s),prob in q.items():
        if not prob or i not in idx or j not in idx:continue
        a,b=idx[i],idx[j];t=5*s-A[i][j];z=F(t*t,U[i]*U[j]);v=F(n-1,n)*prob
        if z==1:
            for k in (0,1):
                e=v*(1 if t>=0 or k==0 else -1);L[k][a][b]+=e
                if a!=b:L[k][b][a]+=e
        else:
            assert z<1
            e=v*envelope(z);err[a]+=e
            if a!=b:err[b]+=e
    tests=[positive_definite(integer_matrix(M)[0]) for M in L]
    assert max(err)<gap,(max(err),gap)
    return {'all_degrees_from':K,'limiting_matrix_gap':str(gap),'row_sum_error_upper_bound':str(max(err)),
            'row_sum_error_less_than':str(gap),'angle_square_values':len(bounds),'largest_nonparallel_angle_squared':str(max(bounds)),
            'limiting_parities':tests,'meaning':'Laplace-integral envelope is decreasing in degree; this bounds EVERY degree >= K.'}
