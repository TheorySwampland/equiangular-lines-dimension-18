"""Restore frozen compressed inputs and run exact checks; audit is explicit."""
from pathlib import Path
import argparse,gzip,hashlib,subprocess,sys
HERE=Path(__file__).resolve().parent

def prepare():
    packed=b''.join((HERE/'data'/f'witness.gz.part{i}').read_bytes() for i in range(4))
    assert hashlib.sha256(packed).hexdigest()=='0902f8ab4dd42aaf359aba985c778d7a060441f4bc5bbf71dd0b45cea9f15b7f'
    data=gzip.decompress(packed)
    assert hashlib.sha256(data).hexdigest()=='7282f85209f9e9c8bed4b80cd413961993954269216df954a7eb8a68c298cf06'
    (HERE/'witness.json').write_bytes(data)
    packed=(HERE/'data/count-mixture.json.gz').read_bytes()
    assert hashlib.sha256(packed).hexdigest()=='1f0e7fc868f6314d7f877b4e1338423bd90611df0faf21c25aeba0f3bffe1b04'
    (HERE/'count-mixture.json').write_bytes(gzip.decompress(packed))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--audit',action='store_true');args=parser.parse_args()
    prepare()
    subprocess.run([sys.executable,str(HERE/'verify.py')],cwd=HERE,check=True)
    if args.audit:subprocess.run([sys.executable,str(HERE/'audit.py')],cwd=HERE,check=True)
