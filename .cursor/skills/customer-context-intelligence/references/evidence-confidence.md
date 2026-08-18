# Evidence, Confidence, and Traceability

## Contents

1. Evidence taxonomy
2. Source hierarchy
3. Confidence model and citation support
4. Evidence ledger format
5. Facts-assumptions-unknowns format
6. Contradiction handling
7. Quantitative claims
8. Citation and traceability rules
9. Confidentiality
10. Review checklist

## 1. Evidence taxonomy

Use these labels consistently.

### Confirmed customer fact

Directly supported by authoritative customer material or multiple consistent first-party sources.

Examples:

- approved organization chart;
- system inventory from the accountable owner;
- signed scope;
- measured KPI from a governed report.

### Customer-stated

A claim made by a customer stakeholder that has not yet been independently validated.

Example: "The approval process usually takes two weeks."

### Observed

Directly seen during a workflow walkthrough, site observation, system demonstration, or artifact review.

### External evidence

Supported by a current authoritative public or licensed source. Keep separate from customer facts.

### Consultant inference

A reasoned interpretation built from evidence. State the evidence and alternative explanations.

### Assumption

A temporary proposition required to proceed. Include owner, impact, and validation method.

### Unknown

A material question for which evidence is not yet available.

### Recommendation

A proposed action. Link it to findings, value, dependencies, and evidence strength.

## 2. Source hierarchy

Rank sources by relevance and authority, not by format alone.

### Tier A — authoritative first-party project evidence

- signed agreements and approved documents;
- governed operational data;
- accountable process-owner confirmation;
- direct system or workflow observation;
- official customer strategy and policy.

### Tier B — first-party working evidence

- meeting transcripts;
- stakeholder presentations;
- emails and notes;
- local reports and spreadsheets;
- demonstrations and screenshots.

These are valuable but may contain perception, outdated information, or local variation.

### Tier C — authoritative external evidence

- regulators and standards bodies;
- official company publications;
- audited filings;
- official vendor documentation;
- peer-reviewed research;
- recognized industry associations.

### Tier D — credible secondary research

- respected consulting, analyst, academic, and trade publications;
- reputable journalism;
- high-quality case studies.

### Tier E — exploratory evidence

- search snippets;
- community discussions;
- unverified presentations;
- marketing claims without methods;
- AI-generated summaries.

Use Tier E to find better sources, not as the sole basis for a material conclusion.

## 3. Confidence model and citation support

Treat **citation support** as a separate dimension from evidence confidence. When a material cited claim triggers source verification, record one of `SUPPORTED`, `PARTIAL`, `UNSUPPORTED`, `UNREACHABLE`, or `SYSTEM_ERROR` using `source-verification-gate.md`. A supported citation is not automatically authoritative or true; source tier and confidence still apply.

Assess confidence using four dimensions:

1. **Authority** — how close is the source to ownership of the fact?
2. **Corroboration** — how many independent sources agree?
3. **Recency** — is the evidence current enough for the decision?
4. **Specificity** — does it apply to the relevant site, team, process, or period?

### High confidence

- authoritative and current;
- specific to the scope;
- corroborated or directly observed;
- no unresolved contradiction.

### Medium confidence

- credible but not fully corroborated;
- may represent one site or stakeholder;
- some assumptions remain.

### Low confidence

- indirect, old, generic, or unverified;
- material contradictions exist;
- based mainly on inference.

### Confidence notation

Use `H`, `M`, or `L` in working tables. In executive material, use plain language.

## 4. Evidence ledger format

Maintain one row or block per material claim.

| Field | Purpose |
|---|---|
| Evidence ID | Stable identifier, such as E-0042 |
| Claim | Atomic statement |
| Evidence type | Confirmed, customer-stated, observed, external, inference, assumption, unknown |
| Source ID | Link to source register |
| Location | Page, slide, section, timestamp, sheet, or cell |
| Date | Source or observation date |
| Scope | Enterprise, site, function, team, product, process |
| Confidence | High, medium, low |
| Citation support | When applicable: SUPPORTED, PARTIAL, UNSUPPORTED, UNREACHABLE, or SYSTEM_ERROR |
| Evidence quote/location | Grounded supporting text/location for a verified material citation, when applicable |
| Supports | Finding, hypothesis, recommendation, or decision |
| Contradicts | Related evidence IDs |
| Owner | Person accountable for validation |
| Status | Open, validated, superseded, rejected |
| Notes | Context and limitations |

Keep claims atomic. Do not place five conclusions in one evidence row.

## 5. Facts-assumptions-unknowns format

### Facts

| ID | Fact | Evidence | Scope | Confidence | Implication |
|---|---|---|---|---|---|

### Assumptions

| ID | Assumption | Why needed | Impact if wrong | Validation owner | Due | Status |
|---|---|---|---|---|---|---|

### Unknowns

| ID | Question | Decision affected | Priority | Best source | Owner | Status |
|---|---|---|---|---|---|---|

## 6. Contradiction handling

Never silently choose the more convenient source.

Use this process:

1. Record both claims and source locations.
2. Determine whether they refer to different scopes, periods, definitions, or sites.
3. Check whether one source is more authoritative or recent.
4. Ask the accountable owner when the contradiction affects a decision.
5. Mark the earlier claim as superseded only when justified.
6. Explain the effect on the hypothesis or recommendation.

Typical contradiction causes:

- enterprise versus local practice;
- policy versus actual behavior;
- average versus exceptional case;
- current versus historic state;
- different metric definitions;
- desired state presented as current state;
- account-team interpretation versus customer statement.

## 7. Quantitative claims

For every material number capture:

- definition;
- unit;
- period;
- population or denominator;
- source owner;
- baseline date;
- whether measured, estimated, or benchmarked;
- confidence and limitations.

Do not use industry benefit ranges as customer forecasts. Use them only as external reference points until customer baselines and causal logic exist.

## 8. Citation and traceability rules

For project sources, cite:

`[Source ID, filename, page/slide/section/timestamp]`

For web research, cite the authoritative source according to the platform's citation capability. Record URL, title, publisher, publication date, and access date in the research source log.

A material recommendation should trace through:

`Recommendation -> Finding -> Evidence IDs -> Source locations`

A maturity score should trace through:

`Score -> Criterion -> Observed evidence -> Gap -> Confidence`

## 9. Confidentiality

Classify each source:

- Public
- Internal
- Confidential
- Highly confidential / restricted

By default:

- keep raw customer files out of public or broadly shared Git repositories;
- do not copy secrets, credentials, personal data, or restricted IP into prompts unnecessarily;
- create sanitized derivatives for collaboration;
- preserve source IDs so sanitized findings remain traceable inside the controlled workspace;
- confirm recording and transcript permissions.

## 10. Review checklist

Before publishing:

- Are customer facts separated from external facts?
- Are stakeholder claims labeled as statements until validated?
- Are all material numbers defined?
- Where a material cited claim triggered source verification, does the cited source support the exact claim with grounded evidence?
- Are inferences visibly marked?
- Are contradictions retained and resolved transparently?
- Can every major finding be traced to a source?
- Are recommendations proportional to evidence confidence?
- Are confidential files kept in approved locations?
