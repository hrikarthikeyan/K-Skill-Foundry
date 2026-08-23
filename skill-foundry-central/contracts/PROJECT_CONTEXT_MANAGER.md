# SkillFoundry Project Context Manager Contract

Status: pilot
Effective baseline: SkillFoundry 0.7.5
Purpose: provide a safe project-local bridge from approved enterprise/context sources into SkillFoundry customer projects without turning transient conversations into authoritative project context automatically.

## What this contract solves

The existing `project_context.py` identifies the active customer project and `work_continuity.py` protects cross-AI handoffs. They do not ingest Teams, email, meeting, call, ChatGPT, Copilot, or document updates into a project. This contract adds that missing layer without replacing either existing mechanism.

The context manager has three responsibilities:

1. **Route to exactly one immutable project identity.** Every context envelope carries the `sfp-<uuid>` project ID and is rejected when it does not match the active/target project.
2. **Preserve provenance and freshness.** Source system, source ID, event time, capture time, capture mechanism, source locator, and a SHA-256 content digest travel with the record.
3. **Require a human gate before authoritative project Context is changed.** Automated adapters may stage records in `Inbox/context-intake/pending/`; only explicit approval may create an approved record under `Context/context-intake/approved/`.

## Authority boundaries

- Source systems remain authoritative for original email, Teams, meeting/call, CRM, document, or chat evidence.
- `Inbox/context-intake/pending/` is **staging**, not project truth.
- `Context/context-intake/approved/` is approved project-local context and remains customer/project-owned content.
- Central SkillFoundry never receives the captured customer payload from this tool.
- No record is promoted to reusable/global knowledge by this workflow.
- Existing project identity, handoff freshness, security, provenance, promotion, and evidence-retention controls remain in force.

## Capture adapter boundary

The context manager deliberately contains no direct Microsoft Graph, Teams, Outlook, Copilot, ChatGPT, or CRM credentials. Approved external adapters prepare a JSON envelope conforming to:

`skill-foundry-central/contracts/context-ingestion-envelope.schema.json`

Recommended adapters include Power Automate or Copilot Studio flows operating under the user's approved enterprise access. A source adapter should do only source-specific retrieval/transformation. Project routing, cross-project isolation, deduplication/conflict handling, and the human approval boundary are enforced by SkillFoundry.

## Envelope fields

Required fields:

- `schema_version`: `1`
- `project_id`: immutable SkillFoundry project identity
- `source_type`: `teams`, `email`, `meeting`, `call`, `chatgpt`, `copilot`, `document`, `manual`, or `other`
- `source_system`: human-readable system name
- `source_id`: stable source-native message/event/item identifier
- `occurred_at`: source event timestamp with timezone
- `captured_at`: adapter capture timestamp with timezone
- `captured_by`: adapter/workflow name, not a secret credential
- `title`
- `summary`

Optional fields: `content`, `source_locator`, `participants`, `tags`.

The adapter must not put passwords, tokens, private keys, connection strings, or similar secrets into an envelope. Customer/project content must stay inside the applicable customer project and approved enterprise storage boundary.

## Deterministic duplicate and conflict behavior

The source identity is:

`project_id | source_type | source_id`

The normalized envelope receives a SHA-256 digest.

- same identity + same digest: idempotent; do not create another record
- same identity + different digest: hard conflict; stop for review
- different project ID: hard block
- modified pending envelope whose digest no longer matches: approval blocked

The tool never resolves a conflicting source identity by last-write-wins.

## Human approval gate

The command:

`python3 scripts/sf_context_manager.py approve <pending-record> --approved-by <actor> --reason <reason>`

is an explicit approval action. The `approved-by` and reason are evidence fields, not cryptographic proof of identity. Teams should invoke this command only after a human has reviewed source/provenance and decided the item belongs in project Context.

Approval creates both:

- a structured JSON provenance record; and
- a Markdown projection suitable for human/AI project-context reading.

The pending source record is retained for traceability.

## Power Automate / Copilot Studio pilot mapping

A low-code pilot can use one flow per source type or a shared child flow:

1. Trigger on an approved source event or scheduled query.
2. Resolve/select the target SkillFoundry `project_id` from an approved mapping table; do not infer a customer project from message text alone.
3. Build the schema-v1 envelope.
4. Save/export the JSON envelope into the applicable project workspace or hand it to the local context-manager ingestion command.
5. Run/trigger `validate` then `ingest`.
6. Surface the pending record to the consultant for review.
7. Only after explicit approval, invoke the approval action locally or through an approved governed automation boundary.

The first enterprise pilot should prove one source (for example Teams or Outlook) end to end before adding additional source types.

## CLI

- `sf_context_manager.py check` — validate governed contract/schema/task register.
- `sf_context_manager.py validate envelope.json` — validate only; no project write.
- `sf_context_manager.py ingest envelope.json [--project-root ...]` — stage pending record.
- `sf_context_manager.py approve pending.json --approved-by ... --reason ... [--project-root ...]` — explicit human gate into project Context.
- `sf_context_manager.py status [--project-root ...]` — pending vs approved counts.

Without `--project-root`, the existing SkillFoundry active-project state from `project_context.py` is used.

## What 0.7.5 does not claim

- It does not deploy a live Power Automate/Copilot Studio connector.
- It does not grant permission to ingest every enterprise source.
- It does not make pending context authoritative automatically.
- It does not change `LATEST_HANDOFF.md` or replace Universal Work Continuity.
- It does not approve PCC, Brand Presentation runtime dependencies, or any unrelated candidate.

The remaining CTX-01 work after 0.7.5 is the approved external-source adapter pilot and operational adoption, not the core routing/provenance/human-gate architecture.
