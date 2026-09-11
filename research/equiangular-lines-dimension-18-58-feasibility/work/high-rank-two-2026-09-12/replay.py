"""Replay the finite theorem checks; complete-ledger rechecking is explicit."""
from pathlib import Path
import argparse, json, time
import verify

HERE=Path(__file__).resolve().parent

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--audit',action='store_true')
    p.add_argument('--ledger-directory',type=Path)
    a=p.parse_args();start=time.monotonic()
    out={'finite_checks':verify.run(),'ledger_recomputed':False,'general_58_decided':False}
    if a.audit:
        import audit
        out['independent_audit']=audit.run()
    if a.ledger_directory:
        import impact
        out['complete_four_layer_impact']=impact.run(a.ledger_directory,independent=True)
        out['ledger_recomputed']=True
    out['verified']=True;out['seconds']=time.monotonic()-start
    (HERE/'replay-result.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({'verified':True,'ledger_recomputed':out['ledger_recomputed'],'seconds':out['seconds'],'general_58_decided':False}))

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Do not use -O.')
    main()
