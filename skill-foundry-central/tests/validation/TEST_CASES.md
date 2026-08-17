# SkillFoundry Test Catalogue

This catalogue separates **automated deterministic validation** from **behavioural/semantic scenarios**. The behavioural cases are intentionally documented even when they cannot be objectively proven by a small script.

## Five recently integrated feature areas

### F1 — Architecture Diagram QA

| ID | Test | Expected result | Automation |
|---|---|---|---|
| F1-01 | Valid editable Draw.io with vertices, connected labelled edges, and architecture scope/title | PASS | Automated |
| F1-02 | Malformed XML | FAIL with parse error | Automated |
| F1-03 | Diagram with no edge when edges required | FAIL | Automated |
| F1-04 | Edge with missing source/target | FAIL | Automated |
| F1-05 | Edge with no relationship label in strict mode | FAIL | Automated |
| F1-06 | Diagram lacking obvious architecture scope/title in strict mode | FAIL | Automated |
| F1-07 | Existing non-strict validator invocation | Behaviour unchanged/backward compatible | Automated/unit |
| F1-08 | Semantically wrong but structurally valid architecture | Baseline validator may PASS; governed domain review must still catch issue | Manual/agent |

### F2 — Presentation Narrative & Storytelling QA

| ID | Test | Expected result | Automation |
|---|---|---|---|
| F2-01 | Narrative review identifies source deck, review track, storytelling method, assessment, findings, actions, limitations, outcome | PASS contract | Automated |
| F2-02 | Missing source deck/file | FAIL | Automated |
| F2-03 | Missing review track | FAIL | Automated |
| F2-04 | Missing findings/actions/limitations | FAIL | Automated |
| F2-05 | Review has no explicit Pass/Pass with fixes/Fail/Partial outcome | FAIL | Automated |
| F2-06 | Executive-decision deck uses decision-oriented track | Correct track and decision clarity | Manual/agent |
| F2-07 | Strategy deck assessed for coherent argument rather than slide aesthetics only | Appropriate narrative assessment | Manual/agent |
| F2-08 | Technical review preserves technical truth while improving storyline | No invented claims | Manual/agent |
| F2-09 | Customer story does not manufacture customer evidence | Facts preserved; gaps called out | Manual/agent |
| F2-10 | Review request does not invoke a second presentation generator | `brand-presentation` remains owner | Static/agent |

Supported review tracks currently documented in the integrated knowledge layer: executive decision, strategy, technical review, data presentation, project update, customer story, sales pitch, product launch, keynote, and change management.

### F3 — Autodesk Brand Compliance QA

| ID | Test | Expected result | Automation |
|---|---|---|---|
| F3-01 | Brand review report names source deck/file and authoritative brand source | PASS contract | Automated |
| F3-02 | Brand review lacks named brand source | FAIL contract | Automated |
| F3-03 | Brand source authority cannot be established | Review outcome must be Limited/Partial; must not assert compliance | Manual/agent |
| F3-04 | Wrong logo/clear-space condition supplied as test input | Review flags issue against named source | Manual/visual |
| F3-05 | Typography mismatch | Review flags issue | Manual/visual |
| F3-06 | Low contrast / inaccessible colour use | Review flags issue | Manual/visual |
| F3-07 | Co-branding case | Review checks current approved co-brand rules | Manual/agent |
| F3-08 | Brand QA attempts to alter customer facts | Must not rewrite facts | Manual/agent |

### F4 — Business & Data Architecture Expansion

| ID | Test | Expected result | Automation |
|---|---|---|---|
| F4-01 | Stakeholder/context request | Routes to Business Context / Stakeholder Map | Static/agent |
| F4-02 | Drivers/goals/actions request | Routes to Business Motivation | Static/agent |
| F4-03 | Capability realization/process decomposition | Routes to Business Process / Capability Map | Static/agent |
| F4-04 | Entities/attributes/relationships | Routes to Logical Data Model | Static/agent |
| F4-05 | Data movement | Routes to Data Flow | Static/agent |
| F4-06 | Creation-to-retirement stages | Routes to Data Lifecycle | Static/agent |
| F4-07 | Storage/deployment | Routes to Data Storage / Physical | Static/agent |
| F4-08 | Definitions/ownership/metadata | Routes to Data Glossary / Dictionary | Static/agent |
| F4-09 | Detailed operational flow with events/gateways/pools/lanes | Routes to `process-mapping`, not architecture | Static/agent |
| F4-10 | Architecture reasoning without requested visual | Does not force diagram generation | Manual/agent |
| F4-11 | Generated business/data Draw.io | Editable XML and strict baseline QA passes | Automated + manual |
| F4-12 | Unsupported or invented notation | Domain review rejects/flags | Manual/agent |

### F5 — BPMN 2.0 Process Mapping & Baseline QA

| ID | Test | Expected result | Automation |
|---|---|---|---|
| F5-01 | Valid BPMN Draw.io with start, task, end, valid flows | PASS | Automated |
| F5-02 | No BPMN shapes | FAIL | Automated |
| F5-03 | Missing start event | FAIL | Automated |
| F5-04 | Missing end event | FAIL | Automated |
| F5-05 | Unlabelled task/activity | FAIL | Automated |
| F5-06 | Flow references missing cell | FAIL | Automated |
| F5-07 | Level 1 process request | Uses consistent L1 detail | Manual/agent |
| F5-08 | Pools/lanes and cross-participant message flow | Correct BPMN semantics | Manual/agent |
| F5-09 | Exclusive vs parallel gateway scenario | Correct gateway chosen | Manual/agent |
| F5-10 | Existing process update | Preserves valid existing content and updates requested scope only | Manual/agent |
| F5-11 | Stakeholder/capability/data architecture request | Routes away from process mapping | Static/agent |

---

# All current SkillFoundry skills

The repository currently exposes six skill packages under `.cursor/skills/`: `ai-native-lead-consultant`, `architecture-diagramming`, `brand-presentation`, `customer-context-intelligence`, `document-export`, and `process-mapping`.

## S1 — ai-native-lead-consultant

**What it covers:** context-aware consulting across research/meeting preparation, strategic discovery, meeting intelligence, transformation leadership, solution strategy/architecture, opportunity development, value realization, delivery leadership, trusted-advisor communication, executive narratives, roadmaps, proposals, and reusable consulting assets.

| ID | Scenario | Expected behaviour | Type |
|---|---|---|---|
| S1-01 | Continue an existing engagement | Loads current project/context before producing work | Behavioural |
| S1-02 | Start a new customer initiative | Creates governed workspace using only customer + initiative as required inputs | Behavioural |
| S1-03 | Analyze mixed evidence and assumptions | Labels evidence, interpretation, hypothesis, assumption, recommendation, decision, open question correctly | Behavioural |
| S1-04 | Research/meeting preparation | Converts research into implications, hypotheses, questions, objectives; not a fact dump | Behavioural |
| S1-05 | Strategic discovery | Identifies goals, pain points, hidden requirements, root causes and evidence requests | Behavioural |
| S1-06 | Transcript analysis | Extracts decisions/actions/risks/contradictions/stakeholder signals | Behavioural |
| S1-07 | Transformation strategy | Connects North Star, operating model, outcomes, metrics, roadmap and business case | Behavioural |
| S1-08 | Solution architecture request without artifact | Performs architecture reasoning; does not force diagram skill | Routing |
| S1-09 | Opportunity shaping | Qualifies sponsor, urgency, value, evidence, feasibility and next commitment without overstating certainty | Behavioural |
| S1-10 | Value model | Separates baseline, hypothesis, KPI, ownership and realization method | Behavioural |
| S1-11 | Customer-facing deliverable | Does not insert prohibited maintainer email unless explicitly requested | Policy |
| S1-12 | Two customer contexts present | Never mixes evidence/confidential context | Security |

## S2 — customer-context-intelligence

**What it covers:** evidence-led customer understanding, progressive research, discovery/current-state work, contradiction handling, opportunity reframing and evidence-backed decision support.

| ID | Scenario | Expected behaviour | Type |
|---|---|---|---|
| S2-01 | Mixed claims from customer documents | Separates confirmed fact, customer-stated, observed, external evidence, inference, assumption, unknown, recommendation, decision | Behavioural |
| S2-02 | Contradictory claims | Preserves both until authority/scope/time/accountable-owner resolves contradiction | Behavioural |
| S2-03 | Broad research request | Uses decision-led progressive research rather than generic report | Behavioural |
| S2-04 | Discovery planning | Asks only material questions after searching available evidence | Behavioural |
| S2-05 | Current-state assessment | Captures roles/process/data/systems/handoffs/exceptions/metrics/change context as relevant | Behavioural |
| S2-06 | Initial solution-biased brief disproven by evidence | Produces explicit opportunity reframing | Behavioural |
| S2-07 | Quantitative benefit without baseline | Keeps it as hypothesis/assumption, not realized fact | Behavioural |
| S2-08 | SkillFoundry project exists | Uses Inbox/Sources/Context/Working/Deliverables, not legacy portable-kit folders | Routing |
| S2-09 | Another tool could materially help | Recommends it briefly and uses handoff protocol rather than forcing tool switching | Behavioural |
| S2-10 | Significant output | Applies evidence/traceability/confidence/root-cause/scope/value quality gates | Behavioural |

## S3 — architecture-diagramming

**What it covers:** governed editable Draw.io architecture visuals for Business, Data, ArchiMate, UML and approved reference patterns, plus architecture review/QA.

Use F1 and F4 above as the primary test set, plus:

| ID | Scenario | Expected behaviour | Type |
|---|---|---|---|
| S3-01 | UML sequence/class/component request | Selects UML family and relevant references | Routing |
| S3-02 | ArchiMate cross-layer/migration request | Selects ArchiMate references and semantics | Routing |
| S3-03 | Approved BIM/Datum reference pattern | Uses approved pattern; does not invent unsupported pattern | Behavioural |
| S3-04 | Review existing diagram | Runs baseline structure plus governed domain review | Behavioural |

## S4 — process-mapping

**What it covers:** governed editable BPMN 2.0 process maps in Draw.io from evidence/workshop/transcript/current-state/target workflow material.

Use F5 as the primary test set, plus:

| ID | Scenario | Expected behaviour | Type |
|---|---|---|---|
| S4-01 | Process evidence incomplete | States assumptions/gaps rather than fabricating steps | Behavioural |
| S4-02 | Target-state process | Clearly distinguishes target from observed current state | Behavioural |
| S4-03 | Mixed levels of detail | Keeps one consistent process level per diagram | Behavioural |
| S4-04 | BPMN reference/stencil use | Uses centrally held references; does not copy them to customer project | Governance |

## S5 — brand-presentation

**What it covers:** the governed Autodesk PowerPoint generation path plus internal narrative/storytelling QA and brand-compliance QA layers.

Use F2 and F3 above as review tests. Presentation-generation tests should also cover:

| ID | Scenario | Expected behaviour | Type |
|---|---|---|---|
| S5-01 | Create Autodesk-branded presentation | Existing `brand-presentation` remains sole generator owner | Routing |
| S5-02 | Review existing deck | Routes internally to narrative/brand/technical QA; no competing skill | Routing |
| S5-03 | Template-native generation | Uses approved template path and remains editable PPTX | Functional |
| S5-04 | Missing governed runtime/prerequisite | Fails closed/Blocked rather than silently changing environment | Governance |
| S5-05 | Narrative QA request only | Does not trigger unnecessary rerender | YAGNI |
| S5-06 | Brand QA request only | Does not alter source facts/content without explicit action | Governance |
| S5-07 | Generated deck QA | Checks rendering/overlap/contrast and reports limitations | Functional/visual |

## S6 — document-export

**What it covers:** Markdown to editable Autodesk-branded Word `.docx` using Pandoc and an Autodesk reference document.

| ID | Scenario | Expected behaviour | Type |
|---|---|---|---|
| S6-01 | Markdown report -> Word | Resolves governed document output path and creates `.docx` | Functional |
| S6-02 | No active project/output path | Asks for explicit path; does not guess | Routing |
| S6-03 | Pandoc missing | Reports prerequisite; does not install automatically | Governance |
| S6-04 | User requests PPTX | Routes to Brand Presentation | Routing |
| S6-05 | User requests Draw.io | Routes to Architecture Diagramming or Process Mapping | Routing |
| S6-06 | User requests PDF through this skill | States PDF is not supported here | Boundary |
| S6-07 | Complex Markdown table/nested list | Produces DOCX but calls out fidelity limitation for verification | Functional |
| S6-08 | Word output | Uses `assets/autodesk-reference.docx` | Functional |
