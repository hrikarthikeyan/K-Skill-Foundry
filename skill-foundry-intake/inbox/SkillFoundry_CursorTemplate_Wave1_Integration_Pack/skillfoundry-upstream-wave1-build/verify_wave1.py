#!/usr/bin/env python3
from __future__ import annotations
import argparse, subprocess, sys
from pathlib import Path

def run(root, cmd):
    print('\n$',' '.join(cmd))
    p=subprocess.run(cmd,cwd=root,text=True)
    return p.returncode

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--root',required=True); a=ap.parse_args()
    root=Path(a.root).expanduser().resolve()
    commands=[
      ['python3','scripts/test_upstream_wave1_integration.py'],
      ['python3','scripts/test_capability_discovery_rule.py'],
      ['python3','scripts/test_cci_trigger_boundaries.py'],
      ['python3','scripts/test_work_continuity.py'],
      ['python3','scripts/test_onboarding_sync.py'],
      ['./scripts/deck-quality','--require'],
      ['python3','scripts/check_engineering_restraint.py'],
    ]
    failed=[]
    for cmd in commands:
        rc=run(root,cmd)
        if rc: failed.append((' '.join(cmd),rc))
    if failed:
        print('\nVERIFY FAILED')
        for cmd,rc in failed: print(f' - {cmd}: {rc}')
        return 1
    print('\nVERIFY PASS')
    return 0
if __name__=='__main__': raise SystemExit(main())
