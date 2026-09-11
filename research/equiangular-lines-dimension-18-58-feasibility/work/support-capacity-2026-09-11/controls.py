"""Actual-coordinate controls for the matrix-projection identity."""
from fractions import Fraction as F

def dot(a,b):return sum(x*y for x,y in zip(a,b))

def run():
    tests=0;occupancy=0
    examples=[]
    for n in (1,2,3,5,8,17):
        v=[]
        for i in range(n):
            q=[0]*18;q[0]=1;q[i+1]=2;v.append(q)
        examples.append(v)
    v=[[0]*18 for _ in range(3)];edges=[(0,1,1),(0,2,1),(1,2,-1)]
    for k,(i,j,sign) in enumerate(edges):v[i][k]=1;v[j][k]=sign
    for i in range(3):v[i][3+3*i:6+3*i]=[1]*3
    examples.append(v)
    for V in examples:
        n=len(V);assert all(dot(v,v)==5 for v in V)
        assert all(abs(dot(V[i],V[j]))==1 for i in range(n) for j in range(i))
        for r in range(1,18):
            for inds in (list(range(r)),list(range(18-r,18))):
                g=[sum(v[k]**2 for k in inds) for v in V];sg=sum(g)
                c=[(F(a)-F(sg,n+24))/24 for a in g]
                residual=[[F(int(i==j and i in inds))-sum(w*v[i]*v[j] for w,v in zip(c,V)) for j in range(18)] for i in range(18)]
                norm=sum(a*a for row in residual for a in row)
                expected=F(r)-(sum(F(a*a) for a in g)-F(sg*sg,n+24))/24
                assert norm==expected and norm>=0;tests+=1
                for k in range(1,n+1):
                    trace=sum(g[:k]);lower=F(trace*trace,r)+F((5*k-trace)**2,18-r)
                    assert lower<=k*(k+24);occupancy+=1
    return {'verified':True,'matrix_projection_actual_coordinate_controls':tests,'subset_compression_controls':occupancy,'includes_negative_triangle':True,'ambient_dimension':18,'not_58_line_constructions':True}
