"""Replay the exact forcing certificate and optional independent audit."""
from pathlib import Path
import argparse
import hashlib
import json
import platform
import time
import verify
import pillar


def run(with_audit=False):
    start = time.monotonic()
    result = {'verified': True, 'forcing': verify.run(), 'pillar': pillar.run(),
              'general_58_decided': False, 'status_59_optimization': 'pending'}
    if with_audit:
        import audit
        result['independent_audit'] = audit.run()
    else:
        result['independent_audit'] = {'executed_this_run': False}
    here = Path(__file__).resolve().parent
    result['source_sha256'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                              for p in sorted(here.glob('*.py'))}
    result['python'] = platform.python_version()
    result['seconds'] = time.monotonic() - start
    (here/'replay-summary.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--audit', action='store_true')
    args = parser.parse_args()
    print(json.dumps(run(args.audit), ensure_ascii=False, indent=2))
