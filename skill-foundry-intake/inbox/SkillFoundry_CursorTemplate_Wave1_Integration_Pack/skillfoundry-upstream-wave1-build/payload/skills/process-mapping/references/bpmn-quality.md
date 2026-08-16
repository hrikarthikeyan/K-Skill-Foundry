# BPMN Semantic Quality Gate

The upstream `BPMN QA_QC.md` file in the supplied snapshot was empty, so SkillFoundry does **not** treat it as an implemented QA method. This gate is derived from the substantive upstream process-mapping rules and creation procedure.

Before finishing, verify:

- BPMN 2.0 notation is used consistently.
- Every intended path starts at a Start Event and ends at an End Event.
- Activities use **verb + noun** names.
- Gateways represent control-flow decisions; outgoing branches are labelled.
- Sequence flows remain within a pool.
- Message flows cross pools; they do not replace sequence flow inside a pool.
- Pools represent organisations/systems/major actors; lanes represent roles within a pool when useful.
- Detail level is consistent; subprocess detail is split rather than mixed.
- The diagram contains title, version/date, owner/maintainer role, and enough legend/annotation to interpret it.
- No evidence gap is silently represented as fact.
- The layout has no obvious overlap and avoids unnecessary line crossings.
