# Tool Selection for AI-Native Customer Work

## Principle

Keep the consultant in the current environment unless switching creates a clear advantage. Tool choice is an implementation detail, not a methodology step.

When another system would materially help, recommend it briefly, state why, and use SkillFoundry's **Do handoff** / **Continue** protocol to preserve context.

## Default roles

### Cursor / SkillFoundry — default controlled workspace

Prefer for:

- persistent project context and multi-file work;
- evidence synthesis and contradictions;
- opportunity hypothesis and scope correction;
- discovery plans and working artifacts;
- current-state assessment;
- integration of research back into the project;
- decisions, risks, assumptions, value, roadmap, and deliverables;
- invoking other SkillFoundry capabilities such as Lead Consultant or Brand Presentation.

Stay here when the work can be done well without switching.

### Microsoft 365 Copilot — internal Microsoft 365 evidence retrieval

Recommend when the best evidence primarily lives in:

- Teams;
- Outlook;
- SharePoint;
- OneDrive;
- other Microsoft 365 content available to the user.

Typical instruction:

> Use Copilot to retrieve and summarize the relevant first-party Microsoft 365 evidence, preserving source names and provenance. Then use **Do handoff** and continue in SkillFoundry.

Do not treat a Copilot summary as stronger evidence than the underlying source files.

### ChatGPT — external research and sparring

Recommend for:

- external customer/industry research;
- unfamiliar-domain exploration;
- comparing leading practices and public evidence;
- adversarial review of hypotheses;
- exploring alternative explanations;
- research synthesis when web access is useful.

Typical instruction:

> Use ChatGPT for this external research or hypothesis challenge, then **Do handoff** so the findings and sources can be reconciled with the controlled project evidence.

External research remains external evidence until reconciled with customer context.

### Claude Code — optional deep workspace alternative

Recommend only when there is a meaningful reason to use a repository/folder-oriented coding agent instead of Cursor, for example:

- maintainer-level repository work;
- complex scripted processing already supported in the workspace;
- deep code or folder changes where Claude Code is preferred by the maintainer.

Do not require a non-programming consultant to use both Cursor and Claude Code.

## Source-support verification routing

Keep source retrieval in the approved environment; the bundled deterministic helper performs no network calls and stores no provider credentials.

- **Public sources:** retrieve with the current approved web/research capability, then validate the provisional assessment with `scripts/source_verifier.py`.
- **Internal / Confidential / Highly confidential sources:** retrieve only through an approved controlled connector or from source text already in the governed project workspace. Do not send controlled source text through a public-web route merely to verify a citation.
- **Long sources:** use the helper's `prepare` command to reduce the evidence window before semantic assessment when that does not omit relevant context.
- **Failed citations:** search only when the claim is material, prefer authoritative sources, and accept a replacement only after it passes the same support gate.
- **Tool/model failure:** record `SYSTEM_ERROR`; an infrastructure failure is not evidence against the claim or source.

Read `source-verification-gate.md` for the complete workflow and verdict semantics.

## Stage guidance

| Method stage | Default | Consider another system when... |
|---|---|---|
| 0 Mobilize and govern | Cursor / SkillFoundry | Usually stay in SkillFoundry |
| 1 Decode opportunity signal | Cursor / SkillFoundry | M365 Copilot if the brief, emails, or Teams history contain missing first-party context |
| 2 Build customer profile | Cursor / SkillFoundry | ChatGPT for current external research; Copilot for internal account/customer material |
| 3 Research wave 1 | ChatGPT or current research-capable environment | Use Copilot only when research is internal M365 evidence rather than public research |
| 4 Design discovery | Cursor / SkillFoundry | ChatGPT may spar on question quality, but return the final plan to SkillFoundry |
| 5 Capture current-state evidence | Cursor / SkillFoundry | Copilot can retrieve meeting/transcript/source context from M365 |
| 6 Research wave 2 | ChatGPT or current research-capable environment | Stay in Cursor if enough authoritative research is already in the project |
| 7 Classify/reframe opportunity | Cursor / SkillFoundry | ChatGPT can challenge the hypothesis; SkillFoundry remains the controlled decision workspace |
| 8 Current-state assessment | Cursor / SkillFoundry | Usually stay in SkillFoundry |
| 9 Research wave 3 | ChatGPT or current research-capable environment | Copilot for relevant internal standards, policies, or prior work |
| 10 Design engagement | Cursor + AI-Native Lead Consultant | Use external research only for unresolved benchmark or value questions |
| 11 Decision pack | Cursor + Lead Consultant; Brand Presentation for PPTX | Avoid moving the final controlled narrative unnecessarily |

## Recommendation style

Do not present a long tool menu to the consultant. Use one of these patterns:

> We can continue here. I have enough project evidence for the next step.

> The missing evidence is mainly in Teams and SharePoint. I recommend using Microsoft 365 Copilot for retrieval, then bringing the result back with **Do handoff**.

> This is primarily external benchmark research. ChatGPT is a good environment for that research; bring the result back with **Do handoff** so we can reconcile it with customer evidence.

## Handoff requirements

When moving systems, preserve:

- project and current objective;
- current state;
- user decisions;
- source-backed findings;
- AI recommendations as recommendations;
- important sources/files;
- open questions;
- constraints;
- next action.

Never claim a handoff file was written into SharePoint/OneDrive when the current system only created a downloadable file.
