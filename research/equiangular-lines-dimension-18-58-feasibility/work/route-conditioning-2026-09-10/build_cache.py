"""Freeze numerical coefficients of the previously exact-verified model.
The pickle is a local acceleration artifact and not a proof certificate.
"""
from pathlib import Path
import sys,pickle,time
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'route-reset-2026-09-10'
sys.path.insert(0,str(OLD))
from local_moment_probe import build
if __name__=='__main__':
 t=time.monotonic();data=build(order=7,degree=8,N=59,dim=18,global_level='tensor4')
 with open(HERE/'model-cache.pkl','wb') as f:pickle.dump(data,f)
 print('build seconds',time.monotonic()-t,'variables',len(data[4]),'blocks',len(data[5]))
