# Assurance Fabric contract

**Status:** experimental, activation OFF in SkillFoundry 0.8.0.

`scripts/sf_assurance.py` validates structured evidence and creates a Trust
Receipt only inside the matching project's `Context/assurance-receipts/`
boundary. The receipt binds project ID, governed subject ID/schema/digest,
evaluated-input digest, evaluator records and the receipt seal. It does not
replace CCI evidence analysis, Source Verifier grounding, Context Manager
approval, or human promotion/pilot review.

No evaluator is operationally trusted until it is in the approved evaluator
registry and runtime activation is separately authorized.
