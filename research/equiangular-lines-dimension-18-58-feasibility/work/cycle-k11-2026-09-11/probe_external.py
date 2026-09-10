"""All individual A extensions of the 25 complete core geometries."""
from pathlib import Path
import sys,itertools,json,time,math
from collections import Counter
import sympy as s
import numpy as np
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'cycle-extension-2026-09-11'))
from verify_cycle_extension import cycle_gram,psd_rank

def run():
    start=time.monotonic();out=[]
    for row in json.load(open(P/'geometries.json')):
        W=s.Matrix(row['W']);Y=s.Matrix(row['Y']);B=row['B'];Z=s.diag(*[cycle_gram(n)[0] for n in row['parts']])-s.Rational(2,3)*W*W.T
        for i,u in enumerate(B):
            for j,v in enumerate(B):Z[u,v]-=Y[i,j]
        assert psd_rank(Z)==(True,8)
        ids=list(Z.rref()[1]);Zi=Z.extract(ids,ids).inv();C=Z[:,ids]*Zi;assert C*Z.extract(ids,ids)*C.T==Z
        den=math.lcm(*(s.denom(x) for x in C));Cm=np.array(C*den,dtype=np.int64);den2=math.lcm(*(s.denom(x) for x in Zi));Zm=np.array(Zi*den2,dtype=np.int64)
        Yplus=Y.pinv();hs=[]
        for h in itertools.product(range(-2,3),repeat=4):
            v=s.Matrix(h)
            if Y*Yplus*v!=v:continue
            norm=(v.T*Yplus*v)[0]
            if norm<=s.Rational(7,2):hs.append((h,norm))
        sig=[]
        for n in row['parts']:
            ss=[]
            for minus in itertools.combinations(range(n),n//2):
                vv=np.ones(n,dtype=np.int64);vv[list(minus)]=-1;ss.append(vv.tolist())
            sig.append(ss)
        sig=np.array([sum(chunks,[]) for chunks in itertools.product(*sig) if chunks[0][0]==1],dtype=np.int64)
        found=[];range_count=0;norm_hist=Counter();Wis=np.array(W,dtype=np.int64)
        for ax in range(3):
            for sign in(-1,1):
                u=np.zeros(3,dtype=np.int64);u[ax]=sign
                for h,normq in hs:
                    he=np.zeros(14,dtype=np.int64);he[B]=h
                    t3=3*sig-(Wis@u)[None,:]-3*he[None,:];v=t3[:,ids]
                    good=np.all(v@Cm.T==den*t3,axis=1);range_count+=int(good.sum())
                    for index in np.flatnonzero(good):
                        vrow=v[index];normn=int(vrow@Zm@vrow);norm_hist[str(s.Rational(normn,9*den2))]+=1
                        if normn!=12*den2:continue
                        found.append({'u':u.tolist(),'h':list(h),'s':sig[index].tolist(),'q_fixed_norm':str(normq),'z_basis3':vrow.tolist()})
        out.append({**row,'Yrank':Y.rank(),'Zbasis':ids,'A_tested':len(sig)*6*len(hs),'A_range':range_count,'A_extensions':found,'norm_histogram':dict(norm_hist)})
        print('id',row['id'],'parts',row['parts'],'B',B,'rY',Y.rank(),'rW',row['axis_rank'],'h',len(hs),'range',range_count,'Afit',len(found),'s',time.monotonic()-start,flush=True)
    (P/'external-discovery.json').write_text(json.dumps(out,indent=2,default=str));print('SURVIVING',sum(bool(r['A_extensions']) for r in out))
    return out
if __name__=='__main__':run()
