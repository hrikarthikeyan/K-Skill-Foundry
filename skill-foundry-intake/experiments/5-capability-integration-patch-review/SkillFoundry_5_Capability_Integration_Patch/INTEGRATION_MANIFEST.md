# SkillFoundry five-capability integration patch

## Scope

This patch intentionally **enhances existing SkillFoundry owners** instead of creating competing skills.

| Requested improvement | Existing owner retained | Patch contribution |
|---|---|---|
| Architecture Diagram QA | `architecture-diagramming` | small extension to the existing Draw.io validator + tests |
| Presentation Narrative & Storytelling QA | `brand-presentation` | internal narrative review methodology; no new generator |
| Autodesk Brand Compliance QA | `brand-presentation` | internal review contract with authoritative-source gate |
| Business/Data Architecture expansion | `architecture-diagramming` | no duplicate skill; existing capability remains authoritative |
| BPMN 2.0 Process Mapping | `process-mapping` | deterministic structural/semantic baseline validator + tests |

## Engineering restraint

- No new runtime dependency.
- Python standard library only.
- No new user-facing skill trigger.
- No new capability registry.
- No replacement of current default implementations.
- No copied presentation generator.
- No copied timestamp-based deployment/update mechanism.
- No claim that deterministic validators prove full semantic correctness.
- No copied brand guideline promoted as authoritative policy.

## Deliberately deferred under YAGNI

- Full BPMN 2.0 formal conformance engine.
- Full ArchiMate relationship theorem/checker.
- Automated visual brand inspection of arbitrary PPTX files.
- Per-track numerical scoring framework for all ten presentation tracks.
- New orchestration framework.
- New dependencies or plugin installation.

Those should be implemented only when a verified requirement and test corpus justify them.
