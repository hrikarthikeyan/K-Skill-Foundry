# Wave 1 Design Summary

## Architecture

SkillFoundry remains the platform. The upstream repository is a candidate knowledge source, not a project template to merge. New specialist skills are intentionally thin control planes with central references/assets. Customer projects receive only produced `.drawio` artifacts.

## UX changes from upstream

Upstream mandatory Guided/Best-effort/confirm-path ceremonies are simplified. SkillFoundry infers high-confidence diagram type/level, states the choice briefly, and asks only when ambiguity materially changes the result.

## Capability boundaries

- CCI: understand/validate evidence and current state.
- ALC: advise/design/recommend.
- Architecture Diagramming: create architecture visual artifact.
- Process Mapping: create BPMN visual artifact.
- Brand Presentation: create presentation artifact.
