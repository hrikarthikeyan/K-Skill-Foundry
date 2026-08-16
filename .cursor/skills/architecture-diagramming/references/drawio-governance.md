# Draw.io Architecture Governance

## Purpose

Use architecture diagrams to capture requirements, context, relationships, and early-stage design for consulting decisions and Solution Architect handover.

## Rules

- Use Draw.io (`.drawio`) for governed architecture artifacts.
- Edit the Draw.io XML directly; scripts may validate but must not generate the diagram.
- Resolve final output through `./scripts/artifact-output resolve diagram -f "<filename>.drawio"` when an active project exists.
- Keep central stencils, examples, and methodology in this skill; never copy them into a customer project unless they are intentionally part of the deliverable.
- Label relationships with the relationship/flow type when meaning is not self-evident.
- Include title, version/date, owner/maintainer role, and a legend/notation key when needed.
- Use role/group names instead of personal names unless a named-person view is explicitly requested.
- Split crowded concerns into multiple views rather than shrinking content until it is unreadable.
- Treat unknown customer facts as assumptions/open questions, not diagram facts.

## Consultant-friendly selection

If the user named the diagram type, use it unless it is clearly inappropriate and explain the concern. If the user did not name a type, infer the best type from purpose/audience/scope when confidence is high. Ask only when two materially different diagrams remain plausible.

## Update rule

Read the existing `.drawio` fully before updating it. Preserve unrelated elements and existing conventions unless the user asks for a redesign.
