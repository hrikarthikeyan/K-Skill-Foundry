#!/usr/bin/env python3
"""Wave 1 upstream integration contract test (stdlib only where practical)."""
from __future__ import annotations
import re
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent

def text(rel): return (ROOT/rel).read_text(encoding='utf-8')
def fail(msg): print('FAIL:',msg); return 1

def main():
    errors=[]
    for skill in ['architecture-diagramming','process-mapping']:
        base=ROOT/'.cursor/skills'/skill
        for rel in ['SKILL.md','onboarding.yaml','agents/openai.yaml','scripts/validate_drawio.py','references/source-provenance.md']:
            if not (base/rel).is_file(): errors.append(f'{skill}: missing {rel}')
    caps=text('skill-foundry-central/catalog/capabilities.yaml')
    checks={
      'architecture available': r'- id: architecture-diagram-creation[\s\S]*?availability: available',
      'architecture default': r'- id: architecture-diagram-creation[\s\S]*?default_implementation: architecture-diagramming-skill',
      'process capability': r'- id: process-map-creation[\s\S]*?default_implementation: process-mapping-skill',
      'architecture approved impl': r'id: architecture-diagramming-skill[\s\S]*?governance_status: approved[\s\S]*?default: true',
      'process approved impl': r'id: process-mapping-skill[\s\S]*?governance_status: approved[\s\S]*?default: true',
    }
    for label,pattern in checks.items():
        if not re.search(pattern,caps): errors.append(label)
    alc=text('.cursor/skills/ai-native-lead-consultant/SKILL.md')
    if 'lead-consultant-role-method-selection.md' not in alc: errors.append('ALC method-selection reference not linked')
    if not (ROOT/'.cursor/skills/ai-native-lead-consultant/references/lead-consultant-role-method-selection.md').is_file(): errors.append('ALC method-selection reference missing')
    manifest=text('skill-foundry-central/onboarding/ppt/capability-slide-manifest.yaml')
    if 'capability_id: architecture-diagram-creation' not in manifest: errors.append('architecture onboarding row missing')
    inventory=text('.cursor/skills/README.md')
    for name in ['architecture-diagramming','process-mapping']:
        if name not in inventory: errors.append(f'{name} missing from technical inventory')
    for rel in ['AGENTS.md','CLAUDE.md','.github/copilot-instructions.md']:
        body=text(rel)
        for name in ['architecture-diagramming','process-mapping']:
            if name not in body: errors.append(f'{rel}: {name} pointer missing')
    # Central skills must not preserve upstream customer-project output roots.
    for skill in ['architecture-diagramming','process-mapping']:
        sk=text(f'.cursor/skills/{skill}/SKILL.md')
        if 'Development Rules&References/' in sk or '`Documentation/`' in sk:
            errors.append(f'{skill}: upstream repository paths leaked into SKILL.md')
    # Do not import bulky upstream standards/temp scaffolding into skills.
    for base in [ROOT/'.cursor/skills/architecture-diagramming',ROOT/'.cursor/skills/process-mapping']:
        for f in base.rglob('*'):
            if not f.is_file():
                continue
            relative_path = f.relative_to(base)
            if f.suffix.lower()=='.pdf' or 'tmp' in relative_path.parts:
                errors.append(f'prohibited copied source: {f}')
    if errors:
        for e in errors: print('FAIL:',e)
        return 1
    print('PASS: upstream Wave 1 integration contracts')
    return 0
if __name__=='__main__': raise SystemExit(main())
