#!/usr/bin/env python3
"""Experimental deterministic output assurance for SkillFoundry.

This module consumes existing SkillFoundry controls. It does not replace the
Customer Context Intelligence evidence model, Source Verifier, or Project
Context Manager. It verifies structural evidence integrity and evaluator
provenance, then creates project-local Trust Receipts.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Import rather than copy the authoritative v0.7.5 implementation.
REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
from project_identity import ProjectIdentityError, read_project_identity, validate_project_id
from work_project_layout import context_directory

SCHEMA_VERSION = 2
CLAIM_TYPES = {"FACT_PROJECT_EVIDENCE", "FACT_AUTHORITATIVE_REFERENCE", "INFERENCE", "RECOMMENDATION", "ASSUMPTION", "UNKNOWN"}
SOURCE_AUTHORITIES = {"project_evidence", "authoritative_reference", "supporting_reference", "untrusted_external_data"}
EXTERNAL_DATA_TYPES = {"email", "teams", "meeting", "call", "document", "chatgpt", "copilot", "other"}
OUTPUT_INTENTS = {"internal_working", "customer_draft", "customer_final"}
EVALUATION_STATES = {"PASS", "FAIL", "ABSTAIN"}
DEFAULT_FINAL_EVALUATIONS = {"groundedness", "response_completeness", "citation_correctness"}
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")

BUNDLE_KEYS = {"schema_version", "project_id", "artifact_id", "generated_at", "skillfoundry_version", "output_intent", "sources", "claims", "contradictions", "external_evaluations", "required_evaluations", "evaluation_subject_sha256", "subject_binding", "extensions"}
SUBJECT_BINDING_KEYS = {"subject_type", "subject_id", "subject_project_id", "subject_schema_version", "subject_digest", "authoritative_record_locator", "extensions"}
SOURCE_KEYS = {"source_id", "source_type", "source_system", "project_id", "authority", "instruction_trust", "occurred_at", "extensions"}
CLAIM_KEYS = {"claim_id", "type", "text", "evidence", "basis_claim_ids", "extensions"}
EVIDENCE_KEYS = {"source_id", "excerpt", "excerpt_sha256", "locator", "extensions"}
CONTRADICTION_KEYS = {"id", "severity", "status", "extensions"}
EVALUATION_KEYS = {"evaluator_id", "evaluator_version", "dimension", "threshold_rule_version", "evaluated_input_sha256", "evaluated_at", "result", "score", "extensions"}


class AssuranceError(Exception):
    pass


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _canonical(value: Any) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode("utf-8")


def _digest(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _parse_timestamp(value: Any, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise AssuranceError(f"{field} must be a non-empty ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError as exc:
        raise AssuranceError(f"{field} is not valid ISO-8601: {value!r}") from exc
    if parsed.tzinfo is None:
        raise AssuranceError(f"{field} must include timezone information")
    return parsed.astimezone(timezone.utc)


def _required_str(obj: dict[str, Any], key: str, limit: int = 20000) -> str:
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        raise AssuranceError(f"{key} must be a non-empty string")
    value = value.strip()
    if len(value) > limit:
        raise AssuranceError(f"{key} exceeds {limit} characters")
    return value


def _project_id(value: Any, field: str = "project_id") -> str:
    try:
        return validate_project_id(value)
    except ProjectIdentityError as exc:
        raise AssuranceError(f"{field}: {exc}") from exc


def _object(raw: object, allowed: set[str], label: str) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise AssuranceError(f"{label} must be an object")
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise AssuranceError(f"{label} contains undeclared fields: {', '.join(unknown)}")
    if "extensions" in raw and not isinstance(raw["extensions"], dict):
        raise AssuranceError(f"{label}.extensions must be an object")
    return raw


def evaluation_subject(bundle: dict[str, Any]) -> dict[str, Any]:
    return {key: bundle.get(key) for key in ("schema_version", "project_id", "artifact_id", "generated_at", "skillfoundry_version", "output_intent", "sources", "claims", "contradictions", "required_evaluations", "subject_binding", "extensions") if key in bundle}


def _validate_subject_binding(raw: object, project_id: str) -> dict[str, Any] | None:
    if raw is None:
        return None
    item = _object(raw, SUBJECT_BINDING_KEYS, "subject_binding")
    subject_type = _required_str(item, "subject_type", 80)
    if subject_type not in {"wp_c_work_item", "approved_project_context_artifact"}:
        raise AssuranceError("subject_binding.subject_type is unsupported")
    bound_project = _project_id(item.get("subject_project_id"), "subject_binding.subject_project_id")
    if bound_project != project_id:
        raise AssuranceError("subject binding project does not match assurance project")
    digest = _required_str(item, "subject_digest", 64)
    if not SHA256_RE.fullmatch(digest):
        raise AssuranceError("subject_binding.subject_digest must be lowercase SHA-256")
    version = item.get("subject_schema_version")
    if not isinstance(version, int) or version < 1:
        raise AssuranceError("subject_binding.subject_schema_version must be a positive integer")
    locator = item.get("authoritative_record_locator")
    if locator is not None and (not isinstance(locator, str) or locator.startswith("/") or ".." in Path(locator).parts):
        raise AssuranceError("subject binding locator must be a safe project-relative reference")
    return {"subject_type": subject_type, "subject_id": _required_str(item, "subject_id", 500), "subject_project_id": bound_project, "subject_schema_version": version, "subject_digest": digest, "authoritative_record_locator": locator}


def subject_binding_sha256(binding: dict[str, Any] | None) -> str | None:
    """Stable digest for the declared authoritative subject binding."""
    return _digest(_canonical(binding)) if binding is not None else None


def receipt_binding_sha256(*, project_id: str, artifact_id: str, evaluation_digest: str,
                           binding_digest: str | None, evaluator_records: list[dict[str, Any]]) -> str:
    """Logical seal tying the receipt, subject, and evaluator records together."""
    return _digest(_canonical({
        "project_id": project_id,
        "artifact_id": artifact_id,
        "evaluation_subject_sha256": evaluation_digest,
        "subject_binding_sha256": binding_digest,
        "evaluator_records": evaluator_records,
    }))


def resolve_receipt_for_work(receipts: list[dict[str, Any]], work_record: dict[str, Any]) -> dict[str, Any]:
    """Authoritative candidate binding resolver consumed by WP-B; no guessing."""
    item = work_record.get("item") if isinstance(work_record.get("item"), dict) else None
    if not item or not isinstance(work_record.get("project_id"), str):
        return {"state": "invalid_work_record"}
    if work_record.get("source_revision", {}).get("source_state") in {"superseded", "retracted", "deleted", "corrected"} or work_record.get("source_revision", {}).get("requires_reapproval"):
        return {"state": "superseded_or_stale"}
    matches=[]
    for receipt in receipts:
        binding=receipt.get("subject_binding")
        if not isinstance(binding, dict) or binding.get("subject_type") != "wp_c_work_item":
            continue
        try:
            bound = _validate_subject_binding(binding, str(receipt.get("project_id", "")))
        except AssuranceError:
            return {"state": "invalid_binding", "receipt": receipt}
        if bound is None or receipt.get("trust_receipt_schema_version") != 3:
            return {"state": "invalid_binding", "receipt": receipt}
        binding_digest = subject_binding_sha256(bound)
        if receipt.get("subject_binding_sha256") != binding_digest:
            return {"state": "invalid_binding", "receipt": receipt}
        evaluators = receipt.get("evaluator_records")
        if not isinstance(evaluators, list) or any(
            not isinstance(record, dict) or record.get("evaluated_input_sha256") != receipt.get("evaluation_subject_sha256")
            for record in evaluators
        ):
            return {"state": "evaluation_binding_mismatch", "receipt": receipt}
        if receipt.get("receipt_binding_sha256") != receipt_binding_sha256(
            project_id=bound["subject_project_id"], artifact_id=str(receipt.get("artifact_id", "")),
            evaluation_digest=str(receipt.get("evaluation_subject_sha256", "")), binding_digest=binding_digest,
            evaluator_records=evaluators,
        ):
            return {"state": "invalid_binding", "receipt": receipt}
        if bound["subject_project_id"] != work_record["project_id"] or bound["subject_id"] != item.get("item_id"):
            continue
        if bound["subject_digest"] != work_record.get("item_sha256"):
            return {"state": "digest_mismatch", "receipt": receipt}
        matches.append(receipt)
    if not matches: return {"state": "no_receipt"}
    receipt=matches[-1]
    verdict = receipt.get("verdict")
    state = {"PASS": "current_pass", "PASS_WITH_CONDITIONS": "current_conditional", "BLOCK": "assurance_failure"}.get(verdict, "invalid_receipt")
    return {"state": state, "receipt": receipt}


def evaluation_subject_sha256(bundle: dict[str, Any]) -> str:
    return _digest(_canonical(evaluation_subject(bundle)))


def _validate_source_binding(source: dict[str, Any], output_project_id: str, source_id: str) -> None:
    authority = _required_str(source, "authority", 80)
    bound_id = source.get("project_id")
    if authority == "project_evidence" and bound_id is None:
        raise AssuranceError(f"source[{source_id}].project_id is required for project_evidence")
    if bound_id is not None and _project_id(bound_id, f"source[{source_id}].project_id") != output_project_id:
        raise AssuranceError(f"source[{source_id}].project_id does not match output project_id")


def _validate_evaluation(raw: object, subject_digest: str, generated_at: datetime, index: int) -> dict[str, Any]:
    item = _object(raw, EVALUATION_KEYS, f"external_evaluations[{index}]")
    fields = {key: _required_str(item, key, 200) for key in ("evaluator_id", "evaluator_version", "dimension", "threshold_rule_version")}
    digest = _required_str(item, "evaluated_input_sha256", 64)
    if not SHA256_RE.fullmatch(digest):
        raise AssuranceError(f"external_evaluations[{index}].evaluated_input_sha256 must be lowercase SHA-256")
    if digest != subject_digest:
        raise AssuranceError(f"external_evaluations[{index}] is stale or bound to a different evaluated input")
    evaluated_at = _parse_timestamp(item.get("evaluated_at"), f"external_evaluations[{index}].evaluated_at")
    if evaluated_at < generated_at:
        raise AssuranceError(f"external_evaluations[{index}] predates the evaluated artifact and is stale")
    state = _required_str(item, "result", 20).upper()
    if state not in EVALUATION_STATES:
        raise AssuranceError(f"external_evaluations[{index}].result must be one of {sorted(EVALUATION_STATES)}")
    score = item.get("score")
    if not isinstance(score, (int, float)) or isinstance(score, bool) or not 0.0 <= float(score) <= 1.0:
        raise AssuranceError(f"external_evaluations[{index}].score must be a number from 0 to 1")
    return {**fields, "evaluated_input_sha256": digest, "evaluated_at": item["evaluated_at"].strip(), "result": state, "score": float(score)}


def evaluate_bundle(raw_bundle: object) -> dict[str, Any]:
    bundle = _object(raw_bundle, BUNDLE_KEYS, "assurance bundle")
    if bundle.get("schema_version") != SCHEMA_VERSION:
        raise AssuranceError(f"schema_version must be {SCHEMA_VERSION}")
    project_id = _project_id(bundle.get("project_id"))
    subject_binding = _validate_subject_binding(bundle.get("subject_binding"), project_id)
    artifact_id = _required_str(bundle, "artifact_id", 500)
    generated_at = _parse_timestamp(_required_str(bundle, "generated_at", 100), "generated_at")
    output_intent = _required_str(bundle, "output_intent", 50)
    if output_intent not in OUTPUT_INTENTS:
        raise AssuranceError(f"output_intent must be one of {sorted(OUTPUT_INTENTS)}")
    skillfoundry_version = _required_str(bundle, "skillfoundry_version", 50)
    subject_digest = evaluation_subject_sha256(bundle)
    if _required_str(bundle, "evaluation_subject_sha256", 64) != subject_digest:
        raise AssuranceError("evaluation_subject_sha256 does not match the exact artifact/evidence claim set")

    errors: list[str] = []
    warnings: list[str] = []
    checks: list[dict[str, str]] = []
    def check(name: str, ok: bool, detail: str, severity: str = "error") -> None:
        checks.append({"check": name, "status": "PASS" if ok else "FAIL", "detail": detail})
        if not ok:
            (errors if severity == "error" else warnings).append(f"{name}: {detail}")

    sources_raw, claims_raw = bundle.get("sources", []), bundle.get("claims", [])
    if not isinstance(sources_raw, list) or not isinstance(claims_raw, list):
        raise AssuranceError("sources and claims must be arrays")
    sources: dict[str, dict[str, Any]] = {}
    for index, raw in enumerate(sources_raw):
        source = _object(raw, SOURCE_KEYS, f"sources[{index}]")
        sid = _required_str(source, "source_id", 500)
        if sid in sources:
            check("unique_source_ids", False, f"duplicate source_id {sid}")
            continue
        authority = _required_str(source, "authority", 80)
        check(f"source_authority:{sid}", authority in SOURCE_AUTHORITIES, f"authority={authority}")
        try:
            _validate_source_binding(source, project_id, sid)
            check(f"project_binding:{sid}", True, "source project binding is valid")
        except AssuranceError as exc:
            check(f"project_binding:{sid}", False, str(exc))
        source_type = _required_str(source, "source_type", 50).lower()
        if source_type in EXTERNAL_DATA_TYPES:
            check(f"instruction_trust:{sid}", source.get("instruction_trust") == "data_only", "retrieved/external content must be marked data_only")
        if source.get("occurred_at") is not None:
            try:
                _parse_timestamp(source["occurred_at"], f"source[{sid}].occurred_at")
                check(f"timestamp:{sid}", True, "source timestamp is timezone-aware")
            except AssuranceError as exc:
                check(f"timestamp:{sid}", False, str(exc))
        sources[sid] = source

    claims: dict[str, dict[str, Any]] = {}
    for index, raw in enumerate(claims_raw):
        claim = _object(raw, CLAIM_KEYS, f"claims[{index}]")
        cid = _required_str(claim, "claim_id", 300)
        if cid in claims:
            check("unique_claim_ids", False, f"duplicate claim_id {cid}")
            continue
        ctype = _required_str(claim, "type", 80)
        check(f"claim_type:{cid}", ctype in CLAIM_TYPES, f"type={ctype}")
        _required_str(claim, "text", 50000)
        evidence, basis = claim.get("evidence", []), claim.get("basis_claim_ids", [])
        if not isinstance(evidence, list) or not isinstance(basis, list):
            raise AssuranceError(f"claim {cid}: evidence and basis_claim_ids must be arrays")
        if ctype.startswith("FACT_"):
            check(f"fact_has_evidence:{cid}", bool(evidence), "factual claims require at least one evidence reference")
        elif ctype in {"INFERENCE", "RECOMMENDATION"}:
            check(f"reasoning_has_basis:{cid}", bool(evidence) or bool(basis), "inference/recommendation requires evidence or supported basis claims")
        authority_ok = True
        for eidx, raw_evidence in enumerate(evidence):
            evidence_item = _object(raw_evidence, EVIDENCE_KEYS, f"claim[{cid}].evidence[{eidx}]")
            sid = evidence_item.get("source_id")
            if not isinstance(sid, str) or sid not in sources:
                check(f"evidence_source_exists:{cid}:{eidx}", False, f"unknown source_id {sid!r}")
                authority_ok = False
                continue
            source = sources[sid]
            if ctype == "FACT_PROJECT_EVIDENCE" and source.get("authority") != "project_evidence": authority_ok = False
            if ctype == "FACT_AUTHORITATIVE_REFERENCE" and source.get("authority") != "authoritative_reference": authority_ok = False
            if "excerpt_sha256" in evidence_item:
                excerpt, digest = evidence_item.get("excerpt"), evidence_item.get("excerpt_sha256")
                check(f"excerpt_digest:{cid}:{eidx}", isinstance(excerpt, str) and isinstance(digest, str) and _digest(excerpt.encode("utf-8")) == digest, "excerpt digest matches")
        if ctype.startswith("FACT_"):
            check(f"fact_authority:{cid}", authority_ok, "fact evidence authority matches claim type")
        claims[cid] = claim
    for cid, claim in claims.items():
        for basis_id in claim.get("basis_claim_ids", []):
            check(f"basis_exists:{cid}:{basis_id}", basis_id in claims, "basis claim exists")

    contradictions = bundle.get("contradictions", [])
    if not isinstance(contradictions, list):
        raise AssuranceError("contradictions must be an array")
    material = []
    for index, raw in enumerate(contradictions):
        item = _object(raw, CONTRADICTION_KEYS, f"contradictions[{index}]")
        if item.get("severity") == "material" and item.get("status") == "unresolved": material.append(item)
    check("material_contradictions", not material or output_intent != "customer_final", f"{len(material)} unresolved material contradiction(s)" if material else "no unresolved material contradiction", "error" if output_intent == "customer_final" else "warning")

    evaluations_raw = bundle.get("external_evaluations", [])
    if not isinstance(evaluations_raw, list):
        raise AssuranceError("external_evaluations must be an array")
    evaluations = [_validate_evaluation(item, subject_digest, generated_at, index) for index, item in enumerate(evaluations_raw)]
    by_dimension: dict[str, list[dict[str, Any]]] = {}
    for item in evaluations:
        by_dimension.setdefault(item["dimension"], []).append(item)
        check(f"external_evaluation:{item['dimension']}", item["result"] == "PASS", f"{item['evaluator_id']}@{item['evaluator_version']} result={item['result']}")
    required = bundle.get("required_evaluations")
    if required is None:
        required_set = set(DEFAULT_FINAL_EVALUATIONS if output_intent == "customer_final" else [])
    elif not isinstance(required, list) or not all(isinstance(x, str) and x.strip() for x in required):
        raise AssuranceError("required_evaluations must be an array of strings")
    else:
        required_set = {x.strip() for x in required}
    for dimension in sorted(required_set):
        check(f"required_evaluation:{dimension}", any(item["result"] == "PASS" for item in by_dimension.get(dimension, [])), "required digest-bound evaluator evidence is present and passing")
    if not claims:
        warnings.append("no claims supplied; receipt only establishes empty-bundle structural validity")
    semantic_present = sorted(dimension for dimension in DEFAULT_FINAL_EVALUATIONS if dimension in by_dimension)
    if not semantic_present:
        warnings.append("semantic groundedness/completeness was NOT_EVALUATED by this deterministic tool")
    verdict = "BLOCK" if errors else "PASS_WITH_CONDITIONS" if warnings else "PASS"
    binding_digest = subject_binding_sha256(subject_binding)
    receipt = {
        "trust_receipt_schema_version": 3, "evaluated_at": _utc_now(), "artifact_id": artifact_id,
        "project_id": project_id, "skillfoundry_version": skillfoundry_version, "output_intent": output_intent,
        "verdict": verdict, "evaluation_subject_sha256": subject_digest, "subject_binding": subject_binding,
        "subject_binding_sha256": binding_digest, "evaluator_records": evaluations,
        "counts": {"sources": len(sources), "claims": len(claims), "factual_claims": sum(1 for c in claims.values() if str(c.get("type", "")).startswith("FACT_")), "errors": len(errors), "warnings": len(warnings)},
        "checks": checks, "errors": errors, "warnings": warnings, "semantic_evaluation_dimensions_present": semantic_present,
        "limitations": ["Deterministic validation proves structural evidence integrity, not semantic truth.", "Customer-final evaluator records are digest-bound but remain subject to the governing evaluator policy and domain review.", "Source systems remain authoritative for original evidence."],
    }
    receipt["receipt_binding_sha256"] = receipt_binding_sha256(
        project_id=project_id, artifact_id=artifact_id, evaluation_digest=subject_digest,
        binding_digest=binding_digest, evaluator_records=evaluations,
    )
    return receipt


def render_receipt_md(receipt: dict[str, Any]) -> str:
    lines = ["# SkillFoundry Trust Receipt", "", f"- Artifact: `{receipt['artifact_id']}`", f"- Project: `{receipt['project_id']}`", f"- Evaluated input digest: `{receipt['evaluation_subject_sha256']}`", f"- Verdict: **{receipt['verdict']}**", "", "## Evaluator records", ""]
    lines += [f"- `{item['dimension']}` — {item['result']} by `{item['evaluator_id']}@{item['evaluator_version']}`; rule `{item['threshold_rule_version']}`; input `{item['evaluated_input_sha256']}`" for item in receipt["evaluator_records"]]
    lines += ["", "## Checks", ""] + [f"- {item['status']}: `{item['check']}` — {item['detail']}" for item in receipt["checks"]]
    if receipt["errors"]: lines += ["", "## Blocking issues", ""] + [f"- {item}" for item in receipt["errors"]]
    if receipt["warnings"]: lines += ["", "## Conditions / warnings", ""] + [f"- {item}" for item in receipt["warnings"]]
    lines += ["", "## Limitations", ""] + [f"- {item}" for item in receipt["limitations"]]
    return "\n".join(lines) + "\n"


def _safe_component(value: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,199}", value):
        raise AssuranceError("artifact_id is unsafe for a receipt path")
    return value


def write_project_receipt(receipt: dict[str, Any], project_root: Path) -> tuple[Path, Path]:
    root = project_root.expanduser().resolve()
    try:
        identity = read_project_identity(root)
    except ProjectIdentityError as exc:
        raise AssuranceError(str(exc)) from exc
    if identity is None or identity["project_id"] != receipt["project_id"]:
        raise AssuranceError("receipt project_id does not match the target project identity")
    context = context_directory(root)
    if not context.is_dir():
        raise AssuranceError("target project Context directory is required for Trust Receipt retention")
    if not context.resolve().is_relative_to(root):
        raise AssuranceError("target project Context directory must not resolve outside the project boundary")
    artifact = _safe_component(receipt["artifact_id"])
    receipt_id = _digest(_canonical(receipt))[:20]
    target = context / "assurance-receipts" / artifact / receipt["evaluation_subject_sha256"]
    target.mkdir(parents=True, exist_ok=True)
    json_path, md_path = target / f"receipt-{receipt_id}.json", target / f"receipt-{receipt_id}.md"
    json_path.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    md_path.write_text(render_receipt_md(receipt), encoding="utf-8")
    return json_path, md_path


def _load(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AssuranceError(f"cannot read valid JSON from {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise AssuranceError("assurance bundle must be a JSON object")
    return data


def check_package(root: Path) -> None:
    """Check the canonical runtime and its governed contracts, not candidate artefacts."""
    required = [root / "sf_assurance.py", root.parent / "skill-foundry-central/contracts/assurance-bundle.schema.json", root.parent / "skill-foundry-central/contracts/trust-receipt.schema.json"]
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise AssuranceError("package missing required files: " + ", ".join(missing))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    pcheck = sub.add_parser("check-package"); pcheck.add_argument("root", nargs="?", default=".")
    peval = sub.add_parser("evaluate"); peval.add_argument("bundle"); peval.add_argument("--project-root", required=True)
    args = parser.parse_args(argv)
    try:
        if args.cmd == "check-package":
            check_package(Path(args.root).resolve()); print("PASS: assurance canonical runtime structure"); return 0
        receipt = evaluate_bundle(_load(Path(args.bundle)))
        if receipt["verdict"] == "BLOCK":
            print("BLOCK: Trust Receipt was not written", file=sys.stderr); return 2
        json_path, _ = write_project_receipt(receipt, Path(args.project_root))
        print(f"{receipt['verdict']}: {json_path}")
        return 0
    except AssuranceError as exc:
        print(f"BLOCK: {exc}", file=sys.stderr); return 2


if __name__ == "__main__":
    raise SystemExit(main())
