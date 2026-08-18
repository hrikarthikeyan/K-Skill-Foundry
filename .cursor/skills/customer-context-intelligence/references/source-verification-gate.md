# Source Verification Quality Gate

## Purpose

Use this gate to check whether a cited source actually supports the material claim attached to it. Treat **citation support**, **source authority**, **evidence confidence**, and **objective truth** as separate questions.

A `SUPPORTED` result means the supplied source contains grounded evidence for the cited claim. It does not by itself prove the claim is universally true or that the source is authoritative.

## When deep verification is required

Run deep source-support verification when a material output relies on an external citation and any of the following applies:

- the claim contains a material number, date, entity, benchmark, causal statement, regulatory requirement, or technical requirement;
- the claim materially changes a recommendation, scope, risk, value case, or executive decision;
- the output is customer-facing, executive-facing, or intended for reuse as durable project evidence;
- a citation looks relevant but its support for the exact claim is uncertain;
- a replacement source is being proposed for a failed citation.

Use a lightweight assessment first. Do not spend model/tool calls verifying every sentence. Usually skip deep verification for:

- clearly labeled consultant inference, assumptions, unknowns, or recommendations that are not presented as sourced facts;
- low-materiality narrative transitions;
- customer-stated claims that remain explicitly labeled `Customer-stated` rather than independently validated;
- Tier A/B evidence whose exact source location has already been inspected and whose citation integrity is not in doubt.

## Verdicts

Keep these states distinct:

| Verdict | Meaning | Quality action |
|---|---|---|
| `SUPPORTED` | The source text contains grounded evidence for the cited claim. | Pass the citation-support gate. |
| `PARTIAL` | The source is relevant but does not establish the whole cited claim. | Review, narrow, qualify, or find a stronger source. |
| `UNSUPPORTED` | Readable source evidence does not support the cited claim or materially contradicts it. | Fail the citation as written. |
| `UNREACHABLE` | The source could not be read because of access, not-found, rate-limit, network, or similar retrieval conditions. | Mark not verifiable; do not call the claim unsupported solely from access failure. |
| `SYSTEM_ERROR` | The verification tool/model failed before a support judgement was possible. | Retry or use another approved route; do not score the source. |

Never silently convert `PARTIAL`, `UNREACHABLE`, or `SYSTEM_ERROR` into `SUPPORTED`.

## Controlled workflow

### 1. Select material claims

Extract the claim, its cited span/anchor, and source. Verify only claims that meet the materiality rules above.

For markdown web citations, the deterministic helper can extract candidate claims:

```bash
python <CCI_SKILL_DIR>/scripts/source_verifier.py extract --file <document.md> --pretty
```

The helper does not fetch the web and does not call an AI provider. In the canonical Cursor workspace, `<CCI_SKILL_DIR>` is `.cursor/skills/customer-context-intelligence`; other agent surfaces should resolve the bundled skill directory rather than assuming the repository root.

### 2. Retrieve through the approved environment

Retrieve the source with the approved tool already available in the current environment.

- **Public:** use an approved public-web/research tool.
- **Internal / Confidential / Highly confidential:** use an approved controlled connector or source already present in the project workspace. Do not route source text through a public-web service.

Preserve source URL/ID, title, publisher/owner, date, location, confidentiality classification, and source tier where available.

### 3. Reduce the evidence window when useful

For long public pages or extracted documents, use the helper to select a high-signal evidence window before semantic assessment:

```bash
python <CCI_SKILL_DIR>/scripts/source_verifier.py prepare --input <claim-source.json> --pretty
```

This is a token-control aid, not a verification decision. If the focused window is insufficient, inspect the full relevant source section.

### 4. Make a provisional semantic assessment

Compare the exact cited claim with the retrieved source. Check the linked span first, then the full material claim. Pay particular attention to:

- numbers, units, denominators, ranges, and percentages;
- dates and periods;
- named entities and scope;
- causal versus correlational wording;
- conditions, exclusions, and qualifiers;
- whether the source states the point directly or only discusses the same topic.

For `SUPPORTED`, capture the smallest meaningful evidence quote that directly supports the claim. For `PARTIAL` or `UNSUPPORTED`, capture the missing element so repair search can target the actual gap.

### 5. Enforce deterministic grounding

Pass the provisional result and supplied source text through:

```bash
python <CCI_SKILL_DIR>/scripts/source_verifier.py validate --input <assessment.json> --strict --pretty
```

The guardrail enforces:

- `SUPPORTED` requires an evidence quote;
- the quote must occur in the supplied source text, allowing whitespace normalization only;
- material numbers in the cited span must occur in the evidence quote;
- access failures remain separate from semantic `UNSUPPORTED`;
- tool/model failures remain `SYSTEM_ERROR`;
- the full source text is not echoed in the result.

`--strict` exits non-zero unless the validated quality gate is `PASS`.

### 6. Repair only when it helps the decision

For a failed material citation:

1. Search specifically for the missing evidence using the approved research tool.
2. Prefer Tier C authoritative external sources over Tier D/E where available.
3. Verify every candidate against the same gate.
4. Accept a replacement only when the candidate is validated `SUPPORTED` and its quote is grounded.
5. Never present a `PARTIAL` candidate as a verified replacement.

The deterministic selector can rank already validated candidate results:

```bash
python <CCI_SKILL_DIR>/scripts/source_verifier.py select-replacement --input <candidates.json> --pretty
```

## Input contract for deterministic validation

Use this shape. `source.text` must come from the approved retrieval path; do not invent it.

```json
{
  "claim": "The cited material claim.",
  "anchor": "the linked or material span",
  "source": {
    "id": "SRC-12",
    "url": "https://example.org/report",
    "title": "Report title",
    "classification": "Public",
    "source_tier": "C",
    "http_status": 200,
    "location": "page 14",
    "text": "Retrieved source text ..."
  },
  "assessment": {
    "verdict": "SUPPORTED",
    "confidence": 0.91,
    "evidence_quote": "Exact supporting text from the source.",
    "reason": "Why the source does or does not support the claim.",
    "mismatch_type": "none",
    "missing_element": null
  }
}
```

Allowed mismatch types are `number`, `date`, `causality`, `topic`, `entity`, and `none`.

## Evidence-model integration

Record source support separately from the existing evidence type, source tier, and confidence dimensions.

Example:

`External evidence | Tier C | Citation support: SUPPORTED | Confidence: H`

A Tier C source can still be `PARTIAL`; a Tier D source can be `SUPPORTED` but lower-confidence for a material decision. Do not use support status as a substitute for authority, corroboration, recency, or specificity.

## Cost and latency controls

Keep this gate always available but selectively deep:

1. identify material claims first;
2. retrieve each source once per working task when possible;
3. verify the citation anchor before expanding to the whole sentence;
4. use focused evidence windows for long documents;
5. search for replacement sources only after a material citation fails;
6. stop when sufficient authoritative evidence exists for the decision.

Do not create a second independent project database or opaque long-lived cache. Durable verified findings belong in the existing SkillFoundry evidence/context model with normal provenance.

## Non-goals

This gate does not:

- prove objective truth from one source;
- score overall reasoning, writing quality, or recommendation quality;
- make a weak source authoritative;
- replace contradiction handling or corroboration;
- justify sending controlled customer content to an unapproved external provider;
- require the original Source Verifier web application, browser extension, API keys, or vendor SDKs.
