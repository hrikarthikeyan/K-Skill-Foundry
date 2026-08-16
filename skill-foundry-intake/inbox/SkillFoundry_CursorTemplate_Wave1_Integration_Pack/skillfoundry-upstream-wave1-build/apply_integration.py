#!/usr/bin/env python3
from __future__ import annotations
import argparse, datetime as dt, hashlib, json, shutil, sys
from pathlib import Path

HERE=Path(__file__).resolve().parent

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser(description='Apply prepared SkillFoundry upstream Wave 1 integration.')
    ap.add_argument('--root', required=True, help='SkillFoundry repository root')
    ap.add_argument('--upstream-commit', required=True, help='Current CursorTemplateDevelopment origin/main hash')
    a=ap.parse_args()
    root=Path(a.root).expanduser().resolve()
    if not (root/'.cursor/skills').is_dir() or not (root/'skill-foundry-central/catalog/capabilities.yaml').is_file():
        print('ERROR: --root is not the expected SkillFoundry repository', file=sys.stderr); return 2
    baselines=json.loads((HERE/'baseline-hashes.json').read_text())
    mismatches=[]
    for rel,expected in baselines.items():
        p=root/rel
        if not p.is_file(): mismatches.append(f'{rel}: missing')
        elif sha(p)!=expected: mismatches.append(f'{rel}: changed since GPT prepared this pack')
    if mismatches:
        print('BASELINE MISMATCH — do not improvise or redesign. Return these files to ChatGPT:', file=sys.stderr)
        for m in mismatches: print(' -',m,file=sys.stderr)
        return 3
    for skill in ['architecture-diagramming','process-mapping']:
        dst=root/'.cursor/skills'/skill
        if dst.exists():
            print(f'ERROR: {dst} already exists; refusing overwrite', file=sys.stderr); return 4
    # Prepared replacements.
    for src in (HERE/'planned-files').rglob('*'):
        if not src.is_file(): continue
        rel=src.relative_to(HERE/'planned-files')
        dst=root/rel
        dst.parent.mkdir(parents=True,exist_ok=True)
        body=src.read_text(encoding='utf-8', errors='strict')
        if rel.as_posix()=='tracked-repos/repositories.yaml':
            now=dt.datetime.now().astimezone().replace(microsecond=0).isoformat()
            body=body.replace('__UPSTREAM_COMMIT__',a.upstream_commit).replace('__UPSTREAM_OBSERVED_AT__',now)
        dst.write_text(body,encoding='utf-8')
    # New skills and ALC reference.
    for skill in ['architecture-diagramming','process-mapping']:
        shutil.copytree(HERE/'payload/skills'/skill, root/'.cursor/skills'/skill)
    shutil.copy2(HERE/'payload/alc/lead-consultant-role-method-selection.md', root/'.cursor/skills/ai-native-lead-consultant/references/lead-consultant-role-method-selection.md')
    shutil.copy2(HERE/'payload/tests/test_upstream_wave1_integration.py', root/'scripts/test_upstream_wave1_integration.py')
    # Intake and governance records.
    intake=root/'skill-foundry-intake/candidates/cursor-template-development-wave1/intake-record'
    intake.mkdir(parents=True,exist_ok=True)
    for src in (HERE/'payload/intake').iterdir():
        if src.is_file(): shutil.copy2(src,intake/src.name)
    gov=root/'governance/reviews/2026-08-11-cursor-template-development-wave1.md'
    gov.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(HERE/'payload/governance/2026-08-11-cursor-template-development-wave1.md',gov)
    print('APPLY COMPLETE')
    print('Next: run ./scripts/onboarding-sync, then python3 verify_wave1.py --root .')
    return 0
if __name__=='__main__': raise SystemExit(main())
