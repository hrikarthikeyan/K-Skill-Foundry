# Work Intelligence contract

**Status:** experimental, activation OFF in SkillFoundry 0.8.0.

`scripts/sf_work_intelligence.py` consumes an already-approved Context Manager
record, stages strict work proposals, and requires explicit human work approval.
Approved immutable work records remain under each project `Context/` boundary.
Their digest covers source identity, source envelope digest, source revision,
and normalized item. Revision lifecycle resolution is authoritative and fails
closed on ambiguity.

No source connector, automatic project creation, or automatic Work Intake route
is enabled by this contract.
