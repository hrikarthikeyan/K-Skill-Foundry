#!/usr/bin/env python3
"""Strict structural integrity validator for the SkillFoundry capability catalogue.

Run: python3 scripts/validate_capability_catalogue.py

Validates skill-foundry-central/catalog/capabilities.yaml and its links to
skill onboarding.yaml manifests. This checks catalogue STRUCTURE only -- it
does not judge which capabilities should be advertised to consultants, and
it does not change capability routing or onboarding content.

Parsing: this reuses onboarding_sync.py's existing catalogue-parsing
functions (parse_catalogue_capabilities, parse_catalogue_implementations,
parse_catalogue_schema_version, scan_skills, validate_skills) -- the same
functions the real onboarding pipeline uses. No second/competing YAML
parser is introduced. See parse_catalogue_implementations() in
onboarding_sync.py for why a list-based (duplicate-preserving) view was
added there instead of a new ad-hoc parser.

Exit code 0 = no structural problems found (concise summary printed).
Exit code 1 = one or more problems found (each line names the
capability/implementation/file and line number involved where available).
"""

from __future__ import annotations

import datetime as dt
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import onboarding_sync as osync  # noqa: E402  (path insert must come first)
import sf_version as sfv  # noqa: E402

SUPPORTED_SCHEMA_VERSIONS = {"2"}
# Reuse the production availability filter (onboarding_sync.USABLE_AVAILABILITY)
# rather than maintaining a second copy -- see validate_catalogue_structure().
KNOWN_AVAILABILITY_VALUES = {"available", "limited", "experimental", "planned"}

# Capability-level required fields per the capabilities.yaml schema header.
# Split by how "presence" is judged:
#   - scalar fields must have a non-empty value;
#   - structure fields (example_requests/input_types/output_types) only need
#     to exist in the file -- an empty list is valid (task instruction: do not
#     impose new semantic rules on these beyond detecting the field exists);
#   - "implementations" is checked separately, against the parsed
#     implementation list for that capability (same signal R7 already uses).
REQUIRED_CAPABILITY_SCALAR_FIELDS = (
    "id",
    "display_name",
    "category",
    "description",
    "availability",
    "project_context",
)
REQUIRED_CAPABILITY_STRUCTURE_FIELDS = ("example_requests", "input_types", "output_types")

# Additive governance metadata introduced without changing catalogue schema 2,
# so existing readers remain compatible while the central validator makes the
# fields mandatory for the governed SkillFoundry catalogue.
REQUIRED_CAPABILITY_GOVERNANCE_FIELDS = (
    "version",
    "owner",
    "last_modified",
    "modified_by",
    "minimum_platform_version",
)
REQUIRED_SKILL_GOVERNANCE_FIELDS = (
    "component_version",
    "owner",
    "component_status",
    "last_modified",
    "modified_by",
    "minimum_platform_version",
)
KNOWN_SKILL_COMPONENT_STATUS = {"approved", "approved-connection", "experimental", "planned", "retired", "operational"}

# Implementation-level required fields. "recommended" and "default" are
# booleans where `false` is a valid present value -- checked via key
# presence, not truthiness. The rest are strings, checked non-empty.
REQUIRED_IMPLEMENTATION_STRING_FIELDS = ("id", "type", "name", "source", "owner", "governance_status")
REQUIRED_IMPLEMENTATION_BOOLEAN_FIELDS = ("recommended", "default")


class Finding:
    def __init__(self, rule: str, message: str):
        self.rule = rule
        self.message = message

    def __str__(self) -> str:
        return "[%s] %s" % (self.rule, self.message)


def _cap_label(cap: dict) -> str:
    cid = cap.get("id") or "<empty id>"
    line = cap.get("line")
    return "%s (capabilities.yaml:%s)" % (cid, line) if line else str(cid)


def _impl_label(impl: dict) -> str:
    iid = impl.get("id") or "<empty id>"
    line = impl.get("line")
    return "%s (capabilities.yaml:%s)" % (iid, line) if line else str(iid)


def _valid_iso_date(value: str) -> bool:
    try:
        dt.date.fromisoformat(str(value))
    except (TypeError, ValueError):
        return False
    return True


def _normalized_impl_status(value: str) -> str:
    value = str(value or "").strip()
    return "approved" if value == "operational" else value


def validate_catalogue_structure() -> tuple[list[Finding], dict]:
    """Core structural checks: rules 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, and 2.

    Returns (findings, stats); stats feeds the CLI summary.
    """
    findings: list[Finding] = []
    stats = {
        "canonical_capability_records": 0,
        "unique_canonical_capability_ids": 0,
        "onboarding_capability_count": 0,
        "governed_capability_count": 0,
        "governed_skill_count": 0,
    }

    if not osync.CATALOGUE.is_file():
        findings.append(Finding("R11-malformed", "Catalogue file not found: %s" % osync.CATALOGUE))
        return findings, stats

    # Rule 10: schema version.
    schema_version = osync.parse_catalogue_schema_version()
    if schema_version is None:
        findings.append(Finding("R10-schema-version", "Catalogue has no top-level schema_version field"))
    elif schema_version not in SUPPORTED_SCHEMA_VERSIONS:
        findings.append(
            Finding(
                "R10-schema-version",
                "Unsupported schema_version %r (supported: %s)"
                % (schema_version, sorted(SUPPORTED_SCHEMA_VERSIONS)),
            )
        )

    try:
        caps = osync.parse_catalogue_capabilities()
        impl_entries = osync.parse_catalogue_implementations()
    except Exception as exc:  # noqa: BLE001 -- any parse failure is "malformed" (rule 11)
        findings.append(Finding("R11-malformed", "Catalogue could not be parsed: %s" % exc))
        return findings, stats

    stats["canonical_capability_records"] = len(caps)

    if not caps:
        findings.append(Finding("R11-malformed", "No capabilities found -- catalogue structure not recognized"))
        return findings, stats

    # Rule 1: duplicate top-level capability ids.
    cap_ids = [c.get("id", "") for c in caps]
    cap_id_counts = Counter(cid for cid in cap_ids if cid)
    stats["unique_canonical_capability_ids"] = len(cap_id_counts)
    for cid, count in cap_id_counts.items():
        if count > 1:
            lines = [str(c.get("line")) for c in caps if c.get("id") == cid]
            findings.append(
                Finding(
                    "R1-duplicate-capability-id",
                    "Capability id %r appears %d times (lines %s)" % (cid, count, ", ".join(lines)),
                )
            )

    # Rule 3: missing/empty capability ids.
    for cap in caps:
        if not str(cap.get("id", "")).strip():
            findings.append(
                Finding("R3-empty-capability-id", "Capability at line %s has a missing/empty id" % cap.get("line"))
            )

    impls_by_capability: dict[str, list[dict]] = {}
    for impl in impl_entries:
        impls_by_capability.setdefault(impl.get("capability_id") or "", []).append(impl)

    # Rule 9: required capability fields + known availability values.
    for cap in caps:
        label = _cap_label(cap)
        seen = cap.get("_seen", set())
        availability = str(cap.get("availability", "")).strip().lower()
        default_impl_id = cap.get("default_implementation", "")
        for field in REQUIRED_CAPABILITY_SCALAR_FIELDS:
            if not str(cap.get(field, "")).strip():
                findings.append(Finding("R9-missing-field", "Capability %s missing required field %r" % (label, field)))
        if availability not in {"planned", "experimental"} and not str(default_impl_id).strip():
            findings.append(
                Finding(
                    "R9-missing-field",
                    "Capability %s missing required field %r" % (label, "default_implementation"),
                )
            )
        for field in REQUIRED_CAPABILITY_STRUCTURE_FIELDS:
            if field not in seen:
                findings.append(
                    Finding("R9-missing-field", "Capability %s missing required field %r" % (label, field))
                )
        governance_ok = True
        for field in REQUIRED_CAPABILITY_GOVERNANCE_FIELDS:
            if not str(cap.get(field, "")).strip():
                governance_ok = False
                findings.append(
                    Finding("R15-capability-governance", "Capability %s missing governed field %r" % (label, field))
                )
        version = str(cap.get("version", "")).strip()
        if version and not sfv.SEMVER.fullmatch(version):
            governance_ok = False
            findings.append(Finding("R15-capability-governance", "Capability %s has invalid SemVer version %r" % (label, version)))
        minimum_platform = str(cap.get("minimum_platform_version", "")).strip()
        if minimum_platform and not sfv.SEMVER.fullmatch(minimum_platform):
            governance_ok = False
            findings.append(Finding("R15-capability-governance", "Capability %s has invalid minimum_platform_version %r" % (label, minimum_platform)))
        last_modified = str(cap.get("last_modified", "")).strip()
        if last_modified and not _valid_iso_date(last_modified):
            governance_ok = False
            findings.append(Finding("R15-capability-governance", "Capability %s has invalid last_modified date %r" % (label, last_modified)))
        if governance_ok:
            stats["governed_capability_count"] += 1

        if not impls_by_capability.get(cap.get("id", "")):
            findings.append(
                Finding("R9-missing-field", "Capability %s missing required field 'implementations'" % label)
            )
        availability = cap.get("availability", "")
        if availability and availability not in KNOWN_AVAILABILITY_VALUES:
            findings.append(
                Finding(
                    "R9-invalid-field-value",
                    "Capability %s has unrecognized availability %r (expected one of %s)"
                    % (label, availability, sorted(KNOWN_AVAILABILITY_VALUES)),
                )
            )

    # Rule 4: missing/empty implementation ids.
    for impl in impl_entries:
        if not str(impl.get("id", "")).strip():
            findings.append(
                Finding(
                    "R4-empty-implementation-id",
                    "Implementation under capability %r at line %s has a missing/empty id"
                    % (impl.get("capability_id"), impl.get("line")),
                )
            )

    # Rule 9: required implementation fields.
    for impl in impl_entries:
        label = _impl_label(impl)
        for field in REQUIRED_IMPLEMENTATION_STRING_FIELDS:
            if not str(impl.get(field, "")).strip():
                findings.append(
                    Finding(
                        "R9-missing-field",
                        "Implementation %s (capability %r) missing required field %r"
                        % (label, impl.get("capability_id"), field),
                    )
                )
        for field in REQUIRED_IMPLEMENTATION_BOOLEAN_FIELDS:
            if field not in impl:
                findings.append(
                    Finding(
                        "R9-missing-field",
                        "Implementation %s (capability %r) missing required field %r"
                        % (label, impl.get("capability_id"), field),
                    )
                )

    # Rule 2: duplicate implementation ids that describe DIFFERENT implementations.
    #
    # Implementation ids are intentionally reused across many capabilities when
    # one skill/workflow provides several capabilities -- the catalogue's own
    # header says so ("a skill may provide many capabilities"). For example
    # cci-skill is a valid implementation for 14 different capabilities in the
    # current catalogue; alc-skill appears with governance_status "approved" in
    # some listings and "operational" in others, which the schema header
    # documents as a legacy alias for the same thing. None of that is a
    # duplicate-id bug. It IS a bug if the same id resolves to a different
    # (type, source) pair depending on which capability lists it -- that would
    # silently hide which implementation is authoritative for that id.
    by_id: dict[str, list[dict]] = {}
    for impl in impl_entries:
        if impl.get("id"):
            by_id.setdefault(impl["id"], []).append(impl)
    for impl_id, rows in by_id.items():
        variants = {(r.get("type"), r.get("source")) for r in rows}
        if len(variants) > 1:
            lines = [str(r.get("line")) for r in rows]
            findings.append(
                Finding(
                    "R2-duplicate-implementation-id",
                    "Implementation id %r resolves to %d different (type, source) pairs across lines %s: %s"
                    % (impl_id, len(variants), ", ".join(lines), sorted(variants)),
                )
            )

    # Rules 5, 6, 7, 8: default_implementation integrity.
    for cap in caps:
        label = _cap_label(cap)
        cap_id = cap.get("id", "")
        default_impl_id = cap.get("default_implementation", "")
        cap_impls = impls_by_capability.get(cap_id, [])
        availability = str(cap.get("availability", "")).strip().lower()
        defaults_marked = [i for i in cap_impls if i.get("default")]

        if not cap_impls:
            findings.append(Finding("R7-default-count", "Capability %s has zero implementations" % label))
        elif availability not in {"planned", "experimental"}:
            if len(defaults_marked) == 0:
                findings.append(
                    Finding("R7-default-count", "Capability %s has no implementation marked default: true" % label)
                )
            elif len(defaults_marked) > 1:
                ids = [i.get("id") for i in defaults_marked]
                findings.append(
                    Finding(
                        "R7-default-count",
                        "Capability %s has %d implementations marked default: true: %s" % (label, len(defaults_marked), ids),
                    )
                )
        elif len(defaults_marked) > 0:
            ids = [i.get("id") for i in defaults_marked]
            findings.append(
                Finding(
                    "R7-default-count",
                    "Non-default capability %s has default-marked implementations %s; planned and experimental entries must not be defaults" % (label, ids),
                )
            )

        if availability not in {"planned", "experimental"} and not str(default_impl_id).strip():
            findings.append(Finding("R9-missing-field", "Capability %s has no default_implementation value" % label))
            continue
        if availability in {"planned", "experimental"} and not str(default_impl_id).strip():
            continue

        global_match = by_id.get(default_impl_id)
        if not global_match:
            findings.append(
                Finding(
                    "R5-default-not-found",
                    "Capability %s default_implementation %r does not match any implementation id in the catalogue"
                    % (label, default_impl_id),
                )
            )
        elif not any(i.get("id") == default_impl_id for i in cap_impls):
            findings.append(
                Finding(
                    "R6-default-wrong-capability",
                    "Capability %s default_implementation %r exists in the catalogue but not among this "
                    "capability's own implementations" % (label, default_impl_id),
                )
            )

        if len(defaults_marked) == 1 and defaults_marked[0].get("id") != default_impl_id:
            findings.append(
                Finding(
                    "R8-default-contradiction",
                    "Capability %s: default_implementation is %r but the implementation marked default: true is %r"
                    % (label, default_impl_id, defaults_marked[0].get("id")),
                )
            )

    # Onboarding count -- reuse the EXACT filter production code uses
    # (render_capabilities_footer / sync_start_here_examples in
    # onboarding_sync.py) so this number can never drift from what actually
    # gets published in START_HERE.md / docs/CAPABILITIES.md.
    usable = [c for c in caps if c.get("availability") in osync.USABLE_AVAILABILITY]
    stats["onboarding_capability_count"] = len(usable)

    return findings, stats


def validate_skill_linkage() -> list[Finding]:
    """Rules 12, 13, 14 and 16: catalogue <-> skill onboarding.yaml linkage.

    Rules 12 and 13 are exactly what onboarding_sync.validate_skills()
    already checks (an approved/operational skill implementation whose
    source package is missing, and a skill referencing an unknown catalogue
    implementation id) -- reused as-is, not reimplemented. Rule 14
    (duplicate catalogue_implementation_ids inside one skill's own
    onboarding.yaml) is not covered anywhere existing, so it is added here.
    """
    findings: list[Finding] = []
    try:
        records = osync.scan_skills()
    except osync.OnboardingSyncError as exc:
        findings.append(Finding("R11-malformed", "Could not scan skill onboarding.yaml files: %s" % exc))
        return findings

    impl_index = osync.parse_catalogue_implementation_ids()
    for message in osync.validate_skills(records, impl_index):
        if "unknown catalogue implementation id" in message:
            rule = "R13-unknown-implementation-id"
        elif "references missing skill package" in message:
            rule = "R12-missing-skill-package"
        else:
            rule = "R-skill-linkage-other"
        findings.append(Finding(rule, message))

    for record in records:
        counts = Counter(record.catalogue_implementation_ids)
        for impl_id, count in counts.items():
            if count > 1:
                findings.append(
                    Finding(
                        "R14-duplicate-onboarding-implementation-id",
                        "%s/onboarding.yaml lists catalogue_implementation_ids %r %d times"
                        % (record.skill_id, impl_id, count),
                    )
                )

    # Rule 16: every packaged skill has explicit package-governance metadata.
    # The catalogue remains the single implementation registry; this metadata
    # versions the skill package itself and is cross-checked against its
    # registered implementation owner/status rather than creating new routing.
    impl_entries = osync.parse_catalogue_implementations()
    impl_rows: dict[str, list[dict]] = {}
    for impl in impl_entries:
        impl_rows.setdefault(str(impl.get("id", "")), []).append(impl)

    for record in records:
        onboarding_path = record.path / "onboarding.yaml"
        try:
            meta = osync.parse_simple_yaml(onboarding_path)
        except Exception as exc:  # noqa: BLE001
            findings.append(Finding("R16-skill-governance", "%s could not parse governance metadata: %s" % (onboarding_path, exc)))
            continue
        skill_ok = True
        for field in REQUIRED_SKILL_GOVERNANCE_FIELDS:
            if not str(meta.get(field, "")).strip():
                skill_ok = False
                findings.append(Finding("R16-skill-governance", "%s missing governed field %r" % (onboarding_path, field)))
        component_version = str(meta.get("component_version", "")).strip()
        if component_version and not sfv.SEMVER.fullmatch(component_version):
            skill_ok = False
            findings.append(Finding("R16-skill-governance", "%s has invalid component_version %r" % (onboarding_path, component_version)))
        minimum_platform = str(meta.get("minimum_platform_version", "")).strip()
        if minimum_platform and not sfv.SEMVER.fullmatch(minimum_platform):
            skill_ok = False
            findings.append(Finding("R16-skill-governance", "%s has invalid minimum_platform_version %r" % (onboarding_path, minimum_platform)))
        last_modified = str(meta.get("last_modified", "")).strip()
        if last_modified and not _valid_iso_date(last_modified):
            skill_ok = False
            findings.append(Finding("R16-skill-governance", "%s has invalid last_modified date %r" % (onboarding_path, last_modified)))
        component_status = str(meta.get("component_status", "")).strip()
        if component_status and component_status not in KNOWN_SKILL_COMPONENT_STATUS:
            skill_ok = False
            findings.append(Finding("R16-skill-governance", "%s has unknown component_status %r" % (onboarding_path, component_status)))

        expected_statuses: set[str] = set()
        expected_owners: set[str] = set()
        for impl_id in record.catalogue_implementation_ids:
            for row in impl_rows.get(impl_id, []):
                expected_statuses.add(_normalized_impl_status(row.get("governance_status", "")))
                if row.get("owner"):
                    expected_owners.add(str(row["owner"]).strip())
        normalized_component = _normalized_impl_status(component_status)
        if expected_statuses and normalized_component not in expected_statuses:
            skill_ok = False
            findings.append(
                Finding(
                    "R16-skill-governance",
                    "%s component_status %r conflicts with catalogue implementation status(es) %s"
                    % (onboarding_path, component_status, sorted(expected_statuses)),
                )
            )
        owner = str(meta.get("owner", "")).strip()
        if expected_owners and owner not in expected_owners:
            skill_ok = False
            findings.append(
                Finding(
                    "R16-skill-governance",
                    "%s owner %r conflicts with catalogue implementation owner(s) %s"
                    % (onboarding_path, owner, sorted(expected_owners)),
                )
            )
        # Governed-skill totals are derived in main() from the absence of
        # R16 findings for each onboarding.yaml; no mutable cross-function
        # state is introduced here.
    return findings


def main(argv: list[str] | None = None) -> int:
    findings, stats = validate_catalogue_structure()
    findings.extend(validate_skill_linkage())
    try:
        skill_records = osync.scan_skills()
    except osync.OnboardingSyncError:
        skill_records = []
    stats["governed_skill_count"] = len(skill_records) - len(
        {
            f.message.split("/onboarding.yaml", 1)[0]
            for f in findings
            if f.rule == "R16-skill-governance" and "/onboarding.yaml" in f.message
        }
    )

    print("SkillFoundry capability catalogue integrity check")
    print("Catalogue: %s" % osync.CATALOGUE)
    print("Canonical capability records: %d" % stats["canonical_capability_records"])
    print("Unique canonical capability IDs: %d" % stats["unique_canonical_capability_ids"])
    delta = stats["unique_canonical_capability_ids"] - stats["onboarding_capability_count"]
    if delta == 0:
        note = ""
    else:
        note = (
            " (differs from the canonical count -- %d canonical capabilities have an availability "
            "outside {available, limited}, e.g. 'planned'; this is an existing, intentional "
            "distinction documented in capabilities.yaml, not an error)" % delta
        )
    print("User-facing/onboarding capability count: %d%s" % (stats["onboarding_capability_count"], note))
    print("Governed/versioned capabilities: %d/%d" % (stats["governed_capability_count"], stats["canonical_capability_records"]))
    print("Governed/versioned skill packages: %d/%d" % (stats["governed_skill_count"], len(skill_records)))
    print()

    if not findings:
        print("RESULT: PASS -- no structural integrity problems found")
        return 0

    print("RESULT: FAIL -- %d issue(s) found" % len(findings))
    for finding in findings:
        print("  - %s" % finding)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
