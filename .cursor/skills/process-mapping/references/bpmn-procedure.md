# BPMN 2.0 Creation / Update Procedure

## 1. Gather only material context

Identify process name, level, pools, lanes if useful, start trigger, end outcome(s), major activities, decisions, and cross-pool messages. Reuse available project evidence. Ask only for missing information that changes the map materially.

## 2. Plan

- Use **verb + noun** activity names.
- Prefer a single end-to-end Level 1 for major stages/handoffs; split Level 2 detail into subprocess diagrams.
- Use gateways for control-flow decisions and label outgoing paths.
- Use sequence flow within a pool and message flow between pools.
- Include title, version/date, owner/maintainer role, and concise notation/legend information.

## 3. Create/update

Use Draw.io and edit XML directly. For updates, preserve unrelated structure/styling and update version/date. Keep the layout readable and minimize crossings.

## 4. Save

For a normal final artifact in an active project, use `./scripts/artifact-output resolve diagram -f "<process-name>-l1.drawio"`. Do not guess a customer path when no project is active.

## 5. Validate

Run `scripts/validate_drawio.py --require-edges`, then perform semantic QA from `bpmn-quality.md`.
