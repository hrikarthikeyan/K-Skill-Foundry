#!/usr/bin/env python3
"""Synchronize consultant onboarding from skill metadata and the capability catalogue.

Stdlib only. Safe to run repeatedly — updates marked regions only when content
would change.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / ".cursor/skills"
CATALOGUE = ROOT / "skill-foundry-central/catalog/capabilities.yaml"
START_HERE = ROOT / "START_HERE.md"
CAPABILITIES_DOC = ROOT / "docs/CAPABILITIES.md"
PLATFORM_MANIFEST = ROOT / "skill-foundry-central/releases/skillfoundry.manifest.json"
SYNC_STATE = ROOT / "skill-foundry-central/onboarding/sync-state.json"
CAPABILITY_SLIDE_MANIFEST = ROOT / "skill-foundry-central/onboarding/ppt/capability-slide-manifest.yaml"
CAPABILITY_SLIDE_ITEMS = ROOT / "skill-foundry-central/onboarding/ppt/capability-slide-items.json"
DECK_ONBOARDING = ROOT / "skill-foundry-central/onboarding/ppt/deck-onboarding.json"
ONBOARDING_PPT_MD = ROOT / "ONBOARDING_PPT.md"
CAPABILITY_SLIDE_ID = "s04c what can i ask today"
DECK_CHROME_SPEC = ROOT / "skill-foundry-central/onboarding/ppt/deck-chrome-spec.json"
ONBOARDING_DECK_VERSION = "1.21"
ONBOARDING_DECK_DATE = "9 August 2026"
WORKSPACE_FILENAME = "SkillFoundry.code-workspace"
WORKSPACE_LEGACY_FILENAME = "AI_NATIVE_LC.code-workspace"
PLATFORM_CONTACT_EMAIL = "karthikeyan.thirumaran@autodesk.com"
RUNTIME_SURFACE_LABELS = {
    "cursor": "Cursor",
    "claude-code": "Claude Code",
    "chatgpt": "ChatGPT",
    "m365-copilot": "Microsoft 365 Copilot",
    "github-copilot": "GitHub Copilot",
}
APPROVED_ONBOARDING_PPTX = ROOT / "SkillFoundry-Onboarding-v1.21.pptx"
TITLE_SLIDE_REFERENCE_PPTX = APPROVED_ONBOARDING_PPTX
BACKUP_SECTION_DIVIDER_SLIDE_ID = "s99 backup section divider"
CLOSE_SLIDE_ID = "s07 close"
USABLE_AVAILABILITY = frozenset({"available", "limited"})
CAPABILITY_TABLE_X = 0.6
CAPABILITY_TABLE_W = 12.13
CAPABILITY_TABLE_TOP = 1.68
CAPABILITY_TABLE_HEADER_H = 0.5
CAPABILITY_TABLE_COLUMNS = (
    {"x": 0.9, "w": 4.55, "header": "WHAT YOU CAN ASK"},
    {"x": 5.55, "w": 7.05, "header": "EXAMPLE PHRASE"},
)
BACKUP_SLIDE_ID = "s99 backup"
BACKUP_INTRO_SLIDE_ID = "s99 backup catalogue intro"
BACKUP_TABLE_TOP = 1.68
BACKUP_TABLE_HEADER_H = 0.5
BACKUP_TABLE_COLUMNS = (
    {"x": 0.9, "w": 2.35, "header": "CAPABILITY"},
    {"x": 3.35, "w": 5.55, "header": "WHAT IT DOES"},
    {"x": 9.0, "w": 3.55, "header": "EXAMPLE PHRASE"},
)
CATALOGUE_CATEGORY_ORDER = [
    "Research & Discovery",
    "Meetings & Workshops",
    "Analysis & Synthesis",
    "Strategy & Value",
    "Architecture & Roadmaps",
    "Customer / Engagement Management",
    "Communication",
    "Deliverable Creation",
    "Project Workspace",
    "Platform & Onboarding",
]

MARKER_PREFIX = "skillfoundry-onboarding-sync"
GOV_USABLE = frozenset({"approved", "approved-connection", "operational"})

ONBOARDING_CATEGORIES = [
    "Research & Discovery",
    "Meetings & Workshops",
    "Analysis & Synthesis",
    "Strategy & Value",
    "Architecture & Roadmaps",
    "Deliverable Creation",
]

CATEGORY_SUMMARIES = {
    "Research & Discovery": "Customer research, progressive research, discovery preparation",
    "Meetings & Workshops": "Meeting briefs, workshops, transcripts, minutes",
    "Analysis & Synthesis": "Evidence governance, synthesis, stakeholders, current state",
    "Strategy & Value": "Transformation shaping, value, opportunity reframing, narratives",
    "Architecture & Roadmaps": "Solution strategy, architecture, roadmaps",
    "Deliverable Creation": "Documents, proposals, presentations, diagrams",
}

PREFERRED_EXAMPLE_CAPABILITY = {
    "Research & Discovery": "progressive-research",
    "Analysis & Synthesis": "evidence-governance",
    "Strategy & Value": "opportunity-reframing",
}

CAPABILITY_SLIDE_GROUP_ORDER = [
    "Consulting & analysis",
    "Deliverables",
    "Project memory",
    "Work continuity",
]
CAPABILITY_SLIDE_LEFT_GROUPS = frozenset({"Consulting & analysis", "Deliverables"})


class OnboardingSyncError(Exception):
    """Expected validation or sync problem."""


@dataclass
class SkillRecord:
    skill_id: str
    path: Path
    visibility: str
    friendly_name: str
    outcome: str
    example_requests: list[str]
    include_in_onboarding: bool
    include_in_capability_discovery: bool
    catalogue_implementation_ids: list[str]
    fingerprint: str


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def load_platform_runtime_surfaces() -> list[str]:
    """Read supported AI runtimes from the canonical platform manifest."""
    if not PLATFORM_MANIFEST.is_file():
        raise OnboardingSyncError("Canonical platform manifest is missing: %s" % PLATFORM_MANIFEST)
    try:
        data = json.loads(read_text(PLATFORM_MANIFEST))
    except json.JSONDecodeError as exc:
        raise OnboardingSyncError("Canonical platform manifest is invalid JSON: %s" % exc) from exc
    surfaces = data.get("documented_runtime_surfaces")
    if not isinstance(surfaces, list) or not surfaces:
        raise OnboardingSyncError("Canonical platform manifest has no documented_runtime_surfaces")
    unknown = [str(x) for x in surfaces if x not in RUNTIME_SURFACE_LABELS]
    if unknown:
        raise OnboardingSyncError(
            "Onboarding has no presentation mapping for runtime surface(s): %s"
            % ", ".join(unknown)
        )
    return [str(x) for x in surfaces]


def runtime_surface_sentence(surfaces: list[str] | None = None) -> str:
    selected = surfaces if surfaces is not None else load_platform_runtime_surfaces()
    labels = [RUNTIME_SURFACE_LABELS[item] for item in selected]
    if len(labels) == 1:
        return labels[0]
    if len(labels) == 2:
        return "%s and %s" % (labels[0], labels[1])
    return "%s, and %s" % (", ".join(labels[:-1]), labels[-1])


def parse_simple_yaml(path: Path) -> dict:
    """Parse a small flat YAML subset used by onboarding.yaml."""
    data: dict = {
        "example_requests": [],
        "catalogue_implementation_ids": [],
    }
    current_list: str | None = None
    folded_key: str | None = None
    lines = read_text(path).splitlines()
    index = 0
    while index < len(lines):
        raw = lines[index]
        line = raw.rstrip()
        index += 1
        if not line.strip() or line.strip().startswith("#"):
            continue
        if folded_key is not None:
            if line.startswith("  ") and ":" not in line.strip().split(" ", 1)[0]:
                chunk = line.strip()
                data[folded_key] = ("%s %s" % (data[folded_key], chunk)).strip()
                continue
            folded_key = None
        if line.strip().startswith("- "):
            if current_list is None:
                raise OnboardingSyncError("%s: list item outside a list key" % path)
            data[current_list].append(line.strip()[2:].strip().strip('"').strip("'"))
            continue
        current_list = None
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if value == "":
            current_list = key
            if key not in data:
                data[key] = []
            continue
        if value == ">":
            data[key] = ""
            folded_key = key
            continue
        if value in {'""', "''"}:
            data[key] = ""
        else:
            data[key] = value.strip('"').strip("'")
    return data


def fingerprint_skill(skill_dir: Path) -> str:
    parts = []
    for name in ("onboarding.yaml", "SKILL.md"):
        path = skill_dir / name
        if path.is_file():
            parts.append(read_text(path))
    return hashlib.sha256("\n---\n".join(parts).encode("utf-8")).hexdigest()


def scan_skills() -> list[SkillRecord]:
    records: list[SkillRecord] = []
    if not SKILLS_DIR.is_dir():
        return records
    for skill_dir in sorted(SKILLS_DIR.iterdir()):
        if not skill_dir.is_dir() or skill_dir.name.startswith("."):
            continue
        onboarding_path = skill_dir / "onboarding.yaml"
        if not onboarding_path.is_file():
            raise OnboardingSyncError(
                "Missing onboarding.yaml for skill %s — add metadata or mark internal." % skill_dir.name
            )
        meta = parse_simple_yaml(onboarding_path)
        visibility = str(meta.get("visibility", "")).strip()
        if visibility not in {"user-facing", "internal"}:
            raise OnboardingSyncError(
                "%s: visibility must be user-facing or internal" % onboarding_path
            )
        records.append(
            SkillRecord(
                skill_id=skill_dir.name,
                path=skill_dir,
                visibility=visibility,
                friendly_name=str(meta.get("friendly_name", skill_dir.name)).strip(),
                outcome=str(meta.get("outcome", "")).strip(),
                example_requests=list(meta.get("example_requests", [])),
                include_in_onboarding=_as_bool(meta.get("include_in_onboarding"), default=False),
                include_in_capability_discovery=_as_bool(
                    meta.get("include_in_capability_discovery"), default=False
                ),
                catalogue_implementation_ids=list(meta.get("catalogue_implementation_ids", [])),
                fingerprint=fingerprint_skill(skill_dir),
            )
        )
    return records


def _as_bool(value: object, *, default: bool) -> bool:
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"true", "yes", "1"}


def parse_catalogue_implementations() -> list[dict]:
    """Ordered list of every implementation entry in the catalogue.

    Unlike parse_catalogue_implementation_ids() (a dict keyed by implementation
    id, which silently collapses duplicate ids to their last occurrence), this
    preserves every entry — including duplicates — and records which
    capability each implementation belongs to plus its source line number.
    Structural validation (duplicate-id detection, default-implementation
    membership checks) needs that; the deduped dict view below does not carry
    enough information to support it.
    """
    entries: list[dict] = []
    current: dict | None = None
    current_capability_id: str | None = None
    for lineno, line in enumerate(read_text(CATALOGUE).splitlines(), start=1):
        if line.startswith("  - id: ") and not line.startswith("      - id:"):
            current_capability_id = line.split(":", 1)[1].strip()
            continue
        if line.startswith("      - id: "):
            if current is not None:
                entries.append(current)
            current = {
                "id": line.split(":", 1)[1].strip(),
                "capability_id": current_capability_id,
                "line": lineno,
            }
            continue
        if current is not None:
            stripped = line.strip()
            if stripped.startswith("governance_status:"):
                current["governance_status"] = stripped.split(":", 1)[1].strip()
            elif stripped.startswith("source:"):
                current["source"] = stripped.split(":", 1)[1].strip()
            elif stripped.startswith("type:"):
                current["type"] = stripped.split(":", 1)[1].strip()
            elif stripped.startswith("name:"):
                current["name"] = stripped.split(":", 1)[1].strip()
            elif stripped.startswith("owner:"):
                current["owner"] = stripped.split(":", 1)[1].strip()
            elif stripped.startswith("recommended:"):
                # Record explicit presence + value (true or false) so
                # "recommended: false" is distinguishable from the field
                # being absent entirely -- required for R9 field-presence
                # validation, which must accept false as a valid present value.
                current["recommended"] = stripped.split(":", 1)[1].strip() == "true"
            elif stripped.startswith("default:"):
                # Same reasoning as "recommended:" above -- "default: false"
                # must count as present, not missing.
                current["default"] = stripped.split(":", 1)[1].strip() == "true"
    if current is not None:
        entries.append(current)
    return entries


def parse_catalogue_implementation_ids() -> dict[str, dict]:
    """Deduped-by-id view of parse_catalogue_implementations() (last write
    wins) — kept for existing callers. Same fields as before (id, type,
    source, governance_status, default), plus the new capability_id and line
    keys, which existing callers do not read and are unaffected by."""
    impls: dict[str, dict] = {}
    for entry in parse_catalogue_implementations():
        impls[entry["id"]] = entry
    return impls


def validate_skills(records: list[SkillRecord], impl_index: dict[str, dict]) -> list[str]:
    errors: list[str] = []
    live_skill_ids = {r.skill_id for r in records}
    for record in records:
        if record.visibility != "user-facing":
            continue
        if record.include_in_capability_discovery and not record.catalogue_implementation_ids:
            errors.append(
                "%s: user-facing skill with capability discovery enabled needs catalogue_implementation_ids"
                % record.skill_id
            )
        linked_to_skill = False
        for impl_id in record.catalogue_implementation_ids:
            impl = impl_index.get(impl_id)
            if impl is None:
                errors.append("%s: unknown catalogue implementation id %s" % (record.skill_id, impl_id))
                continue
            if impl.get("governance_status") not in GOV_USABLE:
                errors.append(
                    "%s: implementation %s is not approved for advertisement"
                    % (record.skill_id, impl_id)
                )
            source = str(impl.get("source", ""))
            expected_prefix = ".cursor/skills/%s/" % record.skill_id
            if source.startswith(expected_prefix):
                linked_to_skill = True
            elif source == expected_prefix.rstrip("/"):
                linked_to_skill = True
        if record.include_in_capability_discovery and record.catalogue_implementation_ids and not linked_to_skill:
            errors.append(
                "%s: catalogue_implementation_ids must include at least one implementation sourced from this skill package"
                % record.skill_id
            )
    for impl_id, impl in impl_index.items():
        if impl.get("governance_status") not in GOV_USABLE:
            continue
        source = str(impl.get("source", ""))
        if not source.startswith(".cursor/skills/"):
            continue
        parts = source.split("/")
        if len(parts) < 3:
            continue
        skill_name = parts[2]
        if skill_name not in live_skill_ids:
            errors.append(
                "Catalogue implementation %s references missing skill package %s"
                % (impl_id, skill_name)
            )
    return errors


def _normalize_capability_description(text: str, *, max_chars: int | None = None) -> str:
    normalized = re.sub(r"\s+", " ", str(text or "")).strip()
    if max_chars is not None and len(normalized) > max_chars:
        return normalized[: max_chars - 1].rstrip() + "…"
    return normalized


def parse_catalogue_capabilities() -> list[dict]:
    """Parse capability-level fields, including which fields were literally
    present in the file (current["_seen"]) — needed to validate required-field
    presence for structural fields (example_requests/input_types/output_types)
    where an empty list is valid but the key being entirely absent is not.
    Existing callers only read the previously-existing keys (id, display_name,
    category, availability, description, example_requests) plus
    default_implementation added for validation — all unaffected by this."""
    caps: list[dict] = []
    current: dict | None = None
    in_description = False
    current_list_field: str | None = None
    for lineno, line in enumerate(read_text(CATALOGUE).splitlines(), start=1):
        if line.startswith("  - id: ") and not line.startswith("      - id:"):
            if current:
                caps.append(current)
            current = {
                "id": line.split(":", 1)[1].strip(),
                "example_requests": [],
                "input_types": [],
                "output_types": [],
                "description": "",
                "line": lineno,
                "_seen": set(),
            }
            in_description = False
            current_list_field = None
            continue
        if current is None:
            continue
        if line.startswith("    display_name: "):
            in_description = False
            current_list_field = None
            current["display_name"] = line.split(":", 1)[1].strip()
            current["_seen"].add("display_name")
        elif line.startswith("    category: "):
            in_description = False
            current_list_field = None
            current["category"] = line.split(":", 1)[1].strip()
            current["_seen"].add("category")
        elif line.startswith("    availability: "):
            in_description = False
            current_list_field = None
            current["availability"] = line.split(":", 1)[1].strip()
            current["_seen"].add("availability")
        elif line.startswith("    version: "):
            in_description = False
            current_list_field = None
            current["version"] = line.split(":", 1)[1].strip().strip('"').strip("'")
            current["_seen"].add("version")
        elif line.startswith("    owner: "):
            in_description = False
            current_list_field = None
            current["owner"] = line.split(":", 1)[1].strip().strip('"').strip("'")
            current["_seen"].add("owner")
        elif line.startswith("    last_modified: "):
            in_description = False
            current_list_field = None
            current["last_modified"] = line.split(":", 1)[1].strip().strip('"').strip("'")
            current["_seen"].add("last_modified")
        elif line.startswith("    modified_by: "):
            in_description = False
            current_list_field = None
            current["modified_by"] = line.split(":", 1)[1].strip().strip('"').strip("'")
            current["_seen"].add("modified_by")
        elif line.startswith("    minimum_platform_version: "):
            in_description = False
            current_list_field = None
            current["minimum_platform_version"] = line.split(":", 1)[1].strip().strip('"').strip("'")
            current["_seen"].add("minimum_platform_version")
        elif line.startswith("    default_implementation: "):
            in_description = False
            current_list_field = None
            current["default_implementation"] = line.split(":", 1)[1].strip()
            current["_seen"].add("default_implementation")
        elif line.startswith("    project_context: "):
            in_description = False
            current_list_field = None
            current["project_context"] = line.split(":", 1)[1].strip()
            current["_seen"].add("project_context")
        elif line.startswith("    description: >"):
            in_description = True
            current_list_field = None
            current["description"] = ""
            current["_seen"].add("description")
        elif line.startswith("    description: "):
            in_description = False
            current_list_field = None
            current["description"] = line.split(":", 1)[1].strip()
            current["_seen"].add("description")
        elif in_description and line.startswith("      "):
            part = line.strip()
            if current["description"]:
                current["description"] += " " + part
            else:
                current["description"] = part
        elif line.startswith("    example_requests:"):
            in_description = False
            current_list_field = "example_requests"
            current["_seen"].add("example_requests")
        elif line.startswith("    input_types:"):
            in_description = False
            current_list_field = "input_types"
            current["_seen"].add("input_types")
        elif line.startswith("    output_types:"):
            in_description = False
            current_list_field = "output_types"
            current["_seen"].add("output_types")
        elif line.startswith("    implementations:"):
            in_description = False
            current_list_field = None
            current["_seen"].add("implementations")
        elif current_list_field == "example_requests" and line.startswith('      - "'):
            current["example_requests"].append(line.strip()[2:].strip('"'))
        elif current_list_field in ("input_types", "output_types") and line.startswith("      - "):
            current[current_list_field].append(line.strip()[2:].strip().strip('"').strip("'"))
        elif line.startswith("    ") and not line.startswith("      ") and ":" in line.strip():
            # A new capability-level (4-space) field we don't explicitly
            # capture — stop collecting into the previous list/description.
            in_description = False
            current_list_field = None
        elif in_description and line and not line.startswith(" "):
            in_description = False
    if current:
        caps.append(current)
    return caps


def parse_catalogue_schema_version() -> str | None:
    """Read the top-level schema_version scalar, or None if absent."""
    for line in read_text(CATALOGUE).splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("schema_version:"):
            return stripped.split(":", 1)[1].strip()
        if stripped == "capabilities:":
            break
    return None


def parse_capability_slide_manifest() -> list[dict]:
    """Parse the ordered capability-slide manifest (flat list items only)."""
    if not CAPABILITY_SLIDE_MANIFEST.is_file():
        raise OnboardingSyncError("Missing capability slide manifest: %s" % CAPABILITY_SLIDE_MANIFEST)
    items: list[dict] = []
    current: dict | None = None
    in_items = False
    for line in read_text(CAPABILITY_SLIDE_MANIFEST).splitlines():
        stripped = line.strip()
        if stripped == "items:":
            in_items = True
            continue
        if not in_items:
            continue
        if stripped.startswith("- capability_id:"):
            if current:
                items.append(current)
            current = {"capability_id": stripped.split(":", 1)[1].strip()}
            continue
        if current is not None and line.startswith("    ") and ":" in stripped:
            key, value = stripped.split(":", 1)
            current[key.strip()] = value.strip()
    if current:
        items.append(current)
    if not items:
        raise OnboardingSyncError("Capability slide manifest has no items")
    return items



def capability_stats(caps: list[dict] | None = None) -> tuple[int, int]:
    records = caps if caps is not None else parse_catalogue_capabilities()
    usable = [c for c in records if c.get("availability") in USABLE_AVAILABILITY]
    categories = {c.get("category") for c in usable if c.get("category")}
    return len(usable), len(categories)

def capability_index(caps: list[dict] | None = None) -> dict[str, dict]:
    index = {c["id"]: c for c in (caps if caps is not None else parse_catalogue_capabilities())}
    return index


def resolve_capability_slide_items(
    manifest_items: list[dict] | None = None,
    caps: list[dict] | None = None,
) -> list[dict]:
    manifest = manifest_items if manifest_items is not None else parse_capability_slide_manifest()
    index = capability_index(caps)
    resolved: list[dict] = []
    for entry in manifest:
        cap_id = entry.get("capability_id", "").strip()
        if not cap_id:
            raise OnboardingSyncError("Capability slide manifest entry missing capability_id")
        cap = index.get(cap_id)
        if cap is None:
            raise OnboardingSyncError("Capability slide references unknown capability: %s" % cap_id)
        availability = cap.get("availability", "")
        if availability not in USABLE_AVAILABILITY:
            raise OnboardingSyncError(
                "Capability slide references unavailable capability %s (availability: %s)"
                % (cap_id, availability)
            )
        outcome = str(entry.get("outcome", "")).strip()
        example = str(entry.get("example", "")).strip()
        if not outcome or not example:
            raise OnboardingSyncError(
                "Capability slide entry for %s must include outcome and example" % cap_id
            )
        slide_key = str(entry.get("slide_key", cap_id)).strip() or cap_id
        resolved.append(
            {
                "slide_key": slide_key,
                "capability_id": cap_id,
                "display_name": cap.get("display_name", cap_id),
                "availability": availability,
                "group": str(entry.get("group", "Other")).strip() or "Other",
                "outcome": outcome,
                "example": example,
            }
        )
    return resolved


def hash_capability_slide_items(items: list[dict]) -> str:
    payload = {
        "layout": "table-v2-segment-slides",
        "group_order": CAPABILITY_SLIDE_GROUP_ORDER,
        "items": items,
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def platform_onboarding_facts() -> dict:
    """Return only platform-manifest facts that are rendered into onboarding.

    A SemVer/release-id change alone is not onboarding content drift. Runtime
    surfaces are rendered into the deck, so those remain governed inputs.
    """
    return {"documented_runtime_surfaces": load_platform_runtime_surfaces()}


def fingerprint_capability_sources() -> str:
    # Bind sync-state metadata only to inputs that can change rendered
    # onboarding content. This avoids false drift on a platform version-only
    # release while still detecting capability/runtime-surface changes.
    parts = [
        read_text(CAPABILITY_SLIDE_MANIFEST),
        read_text(CATALOGUE),
        json.dumps(platform_onboarding_facts(), sort_keys=True, separators=(",", ":")),
    ]
    return hashlib.sha256("\n---\n".join(parts).encode("utf-8")).hexdigest()


def onboarding_generated_outputs_current(items: list[dict]) -> tuple[bool, list[str]]:
    """Verify generated onboarding source artifacts against current canonical facts.

    This deliberately checks the rendered source artifacts rather than trusting
    the previous sync-state fingerprint. The check remains binary-PPT independent:
    deck-onboarding.json, capability-slide-items.json, and ONBOARDING_PPT.md are
    authoritative generated source/metadata; workstation presentation rendering
    remains an environment-dependent operation.
    """
    issues: list[str] = []
    try:
        items_doc = json.loads(read_text(CAPABILITY_SLIDE_ITEMS))
    except (OSError, json.JSONDecodeError) as exc:
        issues.append("capability-slide-items.json is unreadable: %s" % exc)
        items_doc = {}
    if items_doc.get("items") != items:
        issues.append("capability-slide-items.json does not match current capability sources")

    try:
        current_deck = json.loads(read_text(DECK_ONBOARDING))
        expected_deck = copy.deepcopy(current_deck)
        expected_deck = upsert_capability_slides_in_deck(
            expected_deck, build_capability_slide_objects(items)
        )
        apply_deck_visual_standards(expected_deck)
        update_deck_footers(expected_deck)
        if expected_deck != current_deck:
            issues.append("deck-onboarding.json does not match current capability/runtime facts")
        if sync_onboarding_ppt_md(len(expected_deck.get("slides", [])), apply=False):
            issues.append("ONBOARDING_PPT.md metadata does not match generated deck source")
    except (OSError, json.JSONDecodeError, OnboardingSyncError) as exc:
        issues.append("onboarding deck source validation failed: %s" % exc)

    return not issues, issues


def compare_capability_slide_state(
    items: list[dict],
    previous: dict,
) -> tuple[str, list[str]]:
    """Return status ('current' | 'update required') and human-readable deltas."""
    current_hash = hash_capability_slide_items(items)
    prev_slide = previous.get("capability_slide", {})
    prev_hash = prev_slide.get("items_hash")
    prev_keys = prev_slide.get("slide_keys", [])
    current_keys = [i["slide_key"] for i in items]
    messages: list[str] = []

    if prev_hash == current_hash and prev_keys == current_keys:
        return "current", messages

    prev_set = set(prev_keys)
    current_set = set(current_keys)
    for key in sorted(current_set - prev_set):
        item = next(i for i in items if i["slide_key"] == key)
        messages.append(
            "Added capability slide item: %s (%s)" % (item["outcome"], item["capability_id"])
        )
    for key in sorted(prev_set - current_set):
        messages.append("Removed capability slide item: %s" % key)
    if not messages and prev_hash != current_hash:
        for item in items:
            messages.append(
                "Changed capability slide item: %s (%s)" % (item["outcome"], item["capability_id"])
            )
    return "update required", messages


def _slide_text_element(
    x: float,
    y: float,
    w: float,
    h: float,
    paras: list[dict],
    *,
    anchor: str | None = None,
) -> dict:
    element: dict = {"type": "text", "x": x, "y": y, "w": w, "h": h, "paras": paras}
    if anchor:
        element["anchor"] = anchor
    return element


def _table_cell_text_element(
    x: float,
    y: float,
    w: float,
    h: float,
    paras: list[dict],
    *,
    spec: dict | None = None,
) -> dict:
    """Text box for tabular layouts — vertically centered within the cell height."""
    spec = spec or load_deck_chrome_spec()
    anchor = spec.get("table_layout", {}).get("cell_text_anchor", "middle")
    return _slide_text_element(x, y, w, h, paras, anchor=anchor)


def _slide_outcome_para(outcome: str, example: str) -> list[dict]:
    return [
        {
            "style": "body_sm",
            "color": "$slate_700",
            "space_after_pt": 6,
            "runs": [
                {"t": "%s — " % outcome, "emph": True},
                {"t": "\"%s\"" % example},
            ],
        }
    ]


def _group_slug(group: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", group.lower()).strip("-")
    return slug or "capabilities"


def _capability_slide_id(group: str, *, page: int = 1) -> str:
    slug = _group_slug(group)
    if page > 1:
        slug = "%s-%d" % (slug, page)
    return "%s — %s" % (CAPABILITY_SLIDE_ID, slug)


def _max_capability_rows_per_slide(spec: dict | None = None) -> int:
    spec = spec or load_deck_chrome_spec()
    return int(spec.get("layout_rules", {}).get("max_capability_table_rows_per_slide", 5))


CCI_SLIDE_IDS = frozenset(
    {
        "s04a evidence-led context",
        "s04a2 evidence-led examples",
    }
)

ONBOARDING_SLIDE_ORDER_BEFORE_CAPABILITY = [
    "s01 title",
    "s02 what is skillfoundry",
    "s03 how to begin",
    "s03b prerequisites check",
    "s04 capabilities",
    "s04a evidence-led context",
    "s04a2 evidence-led examples",
]

ONBOARDING_SLIDE_ORDER_AFTER_CAPABILITY = [
    "s04b chatgpt copilot",
    "s05 my work",
    "s06 useful phrases",
    "s06b architecture guide",
    "s07b go deeper",
    "s07c start with your tool",
    "s07 close",
]

CAPABILITY_GROUP_SLUG_ORDER = [
    "consulting-analysis",
    "deliverables",
    "project-memory",
    "work-continuity",
]


def _is_capability_slide(slide_id: str) -> bool:
    return slide_id == CAPABILITY_SLIDE_ID or slide_id.startswith("s04c what can i ask today")


def _group_capability_items(items: list[dict]) -> list[tuple[str, list[dict]]]:
    grouped: dict[str, list[dict]] = {}
    for item in items:
        group = str(item.get("group", "Other")).strip() or "Other"
        grouped.setdefault(group, []).append(item)
    ordered: list[tuple[str, list[dict]]] = []
    seen: set[str] = set()
    for group in CAPABILITY_SLIDE_GROUP_ORDER:
        if group in grouped:
            ordered.append((group, grouped[group]))
            seen.add(group)
    for group, chunk in grouped.items():
        if group not in seen:
            ordered.append((group, chunk))
    return ordered


def _capability_table_bottom(spec: dict | None = None) -> float:
    spec = spec or load_deck_chrome_spec()
    layout = spec.get("layout_rules", {})
    footer_y = spec["chrome"]["footer"]["y"]
    clearance = layout.get("footer_clearance_in", 0.15)
    return float(layout.get("content_bottom_max_in", round(footer_y - clearance, 2)))


def _capability_row_height(item_count: int, *, spec: dict | None = None) -> float:
    table_bottom = _capability_table_bottom(spec)
    available = table_bottom - CAPABILITY_TABLE_TOP - CAPABILITY_TABLE_HEADER_H - 0.08
    if item_count <= 0:
        return 0.58
    row_gap = 0.02 if item_count > 7 else 0.04
    row_gap_total = max(0, item_count - 1) * row_gap
    return round(min(0.78, max(0.52, (available - row_gap_total) / item_count)), 2)


def _capability_row_gap(item_count: int) -> float:
    return 0.02 if item_count > 7 else 0.04


def _table_header_row(y: float) -> list[dict]:
    spec = load_deck_chrome_spec()
    elements: list[dict] = [
        {
            "type": "roundrect",
            "x": CAPABILITY_TABLE_X,
            "y": y,
            "w": CAPABILITY_TABLE_W,
            "h": 0.5,
            "fill": "$black",
            "line": "none",
            "radius": 0.08,
        }
    ]
    for col in CAPABILITY_TABLE_COLUMNS:
        elements.append(
            _table_cell_text_element(
                col["x"],
                y,
                col["w"],
                0.5,
                [
                    {
                        "style": "body_sm",
                        "color": "$yellow",
                        "runs": [{"t": col["header"]}],
                    }
                ],
                spec=spec,
            )
        )
    return elements


def load_deck_chrome_spec() -> dict:
    if not DECK_CHROME_SPEC.is_file():
        raise OnboardingSyncError("Missing deck chrome spec: %s" % DECK_CHROME_SPEC)
    return json.loads(read_text(DECK_CHROME_SPEC))


def _table_data_row(y: float, item: dict, *, row_h: float) -> list[dict]:
    spec = load_deck_chrome_spec()
    fill = spec["contrast"]["table_row_fill"]
    elements: list[dict] = [
        {
            "type": "roundrect",
            "x": CAPABILITY_TABLE_X,
            "y": y,
            "w": CAPABILITY_TABLE_W,
            "h": row_h,
            "fill": fill,
            "line": "none",
            "radius": 0.06,
        }
    ]
    row_cells = [
        (CAPABILITY_TABLE_COLUMNS[0], item["outcome"], "body_sm", "$black"),
        (CAPABILITY_TABLE_COLUMNS[1], '"%s"' % item["example"], "body_sm", "$slate_700"),
    ]
    for col, text, style, color in row_cells:
        elements.append(
            _table_cell_text_element(
                col["x"],
                y,
                col["w"],
                row_h,
                [
                    {
                        "style": style,
                        "color": color,
                        "runs": [{"t": text}],
                    }
                ],
                spec=spec,
            )
        )
    return elements


def build_capability_slide_objects(items: list[dict]) -> list[dict]:
    """Build table-layout slides per capability segment (group), splitting when crowded."""
    if not items:
        raise OnboardingSyncError("Capability slide requires at least one item")

    spec = load_deck_chrome_spec()
    max_rows = _max_capability_rows_per_slide(spec)
    slides: list[dict] = []
    for group, chunk in _group_capability_items(items):
        pages = [chunk[offset : offset + max_rows] for offset in range(0, len(chunk), max_rows)]
        total_pages = len(pages)
        for page_num, subchunk in enumerate(pages, start=1):
            row_h = _capability_row_height(len(subchunk))
            if total_pages > 1:
                title = "What can I ask — %s (%d of %d)" % (group, page_num, total_pages)
            else:
                title = "What can I ask — %s" % group
            subtitle = "Describe the outcome — SkillFoundry routes the request."

            elements: list[dict] = [
                _slide_text_element(
                    0.6,
                    0.5,
                    12.1,
                    1.05,
                    [
                        {
                            "style": "title",
                            "color": "$black",
                            "runs": [{"t": title}],
                        },
                        {
                            "style": "subhead",
                            "color": "$slate_700",
                            "space_before_pt": 4,
                            "runs": [{"t": subtitle}],
                        },
                    ],
                )
            ]

            row_y = CAPABILITY_TABLE_TOP
            elements.extend(_table_header_row(row_y))
            row_y += CAPABILITY_TABLE_HEADER_H + 0.08
            row_gap = _capability_row_gap(len(subchunk))
            for item in subchunk:
                elements.extend(_table_data_row(row_y, item, row_h=row_h))
                row_y += row_h + row_gap

            slides.append(
                {
                    "_id": _capability_slide_id(group, page=page_num),
                    "bg": "$bone",
                    "elements": elements,
                }
            )
    return slides


def build_capability_slide_object(items: list[dict]) -> dict:
    """Backward-compatible single-slide accessor (first page only)."""
    return build_capability_slide_objects(items)[0]


def _is_backup_capability_slide(slide_id: str) -> bool:
    if slide_id == BACKUP_SECTION_DIVIDER_SLIDE_ID:
        return False
    return slide_id.startswith(BACKUP_SLIDE_ID)


def _is_backup_appendix_slide(slide_id: str) -> bool:
    return slide_id == BACKUP_SECTION_DIVIDER_SLIDE_ID or _is_backup_capability_slide(slide_id)


def _is_detail_table_slide(slide_id: str) -> bool:
    if _is_capability_slide(slide_id):
        return True
    return _is_backup_capability_slide(slide_id) and slide_id != BACKUP_INTRO_SLIDE_ID


def _max_backup_rows_per_slide(spec: dict | None = None) -> int:
    spec = spec or load_deck_chrome_spec()
    return int(spec.get("backup_capability_table", {}).get("max_rows_per_slide", 3))


def _backup_description_max_chars(spec: dict | None = None) -> int:
    spec = spec or load_deck_chrome_spec()
    return int(spec.get("backup_capability_table", {}).get("description_max_chars", 125))


def _backup_slide_id(category: str, *, page: int = 1) -> str:
    slug = _group_slug(category)
    if page > 1:
        slug = "%s-%d" % (slug, page)
    return "%s — %s" % (BACKUP_SLIDE_ID, slug)


def _backup_capability_display_name(cap: dict) -> str:
    name = str(cap.get("display_name", cap.get("id", ""))).strip()
    availability = str(cap.get("availability", "available")).strip()
    if availability and availability != "available":
        return "%s (%s)" % (name, availability)
    return name


def _backup_capability_example(cap: dict) -> str:
    examples = cap.get("example_requests") or []
    if examples:
        return str(examples[0]).strip()
    return "What can you help me with for %s?" % cap.get("display_name", "this")


def _group_catalogue_capabilities(caps: list[dict]) -> list[tuple[str, list[dict]]]:
    grouped: dict[str, list[dict]] = {}
    for cap in caps:
        category = str(cap.get("category", "Other")).strip() or "Other"
        grouped.setdefault(category, []).append(cap)
    ordered: list[tuple[str, list[dict]]] = []
    seen: set[str] = set()
    for category in CATALOGUE_CATEGORY_ORDER:
        if category in grouped:
            chunk = sorted(grouped[category], key=lambda item: str(item.get("display_name", "")).lower())
            ordered.append((category, chunk))
            seen.add(category)
    for category, chunk in grouped.items():
        if category not in seen:
            ordered.append(
                (
                    category,
                    sorted(chunk, key=lambda item: str(item.get("display_name", "")).lower()),
                )
            )
    return ordered


def _backup_table_header_row(y: float) -> list[dict]:
    spec = load_deck_chrome_spec()
    elements: list[dict] = [
        {
            "type": "roundrect",
            "x": CAPABILITY_TABLE_X,
            "y": y,
            "w": CAPABILITY_TABLE_W,
            "h": BACKUP_TABLE_HEADER_H,
            "fill": "$black",
            "line": "none",
            "radius": 0.08,
        }
    ]
    for col in BACKUP_TABLE_COLUMNS:
        elements.append(
            _table_cell_text_element(
                col["x"],
                y,
                col["w"],
                BACKUP_TABLE_HEADER_H,
                [
                    {
                        "style": "body_sm",
                        "color": "$yellow",
                        "runs": [{"t": col["header"]}],
                    }
                ],
                spec=spec,
            )
        )
    return elements


def _backup_row_height(item_count: int, *, spec: dict | None = None) -> float:
    spec = spec or load_deck_chrome_spec()
    table_bottom = _capability_table_bottom(spec)
    available = table_bottom - BACKUP_TABLE_TOP - BACKUP_TABLE_HEADER_H - 0.08
    if item_count <= 0:
        return 1.1
    row_gap = 0.04
    row_gap_total = max(0, item_count - 1) * row_gap
    return round(min(1.35, max(0.95, (available - row_gap_total) / item_count)), 2)


def _backup_table_data_row(y: float, cap: dict, *, row_h: float) -> list[dict]:
    spec = load_deck_chrome_spec()
    fill = spec["contrast"]["table_row_fill"]
    description = _normalize_capability_description(
        cap.get("description", ""),
        max_chars=_backup_description_max_chars(spec),
    )
    elements: list[dict] = [
        {
            "type": "roundrect",
            "x": CAPABILITY_TABLE_X,
            "y": y,
            "w": CAPABILITY_TABLE_W,
            "h": row_h,
            "fill": fill,
            "line": "none",
            "radius": 0.06,
        }
    ]
    row_cells = [
        (BACKUP_TABLE_COLUMNS[0], _backup_capability_display_name(cap), "body_sm", "$black"),
        (BACKUP_TABLE_COLUMNS[1], description, "body_sm", "$slate_700"),
        (
            BACKUP_TABLE_COLUMNS[2],
            '"%s"' % _backup_capability_example(cap),
            "body_sm",
            "$slate_700",
        ),
    ]
    for col, text, style, color in row_cells:
        elements.append(
            _table_cell_text_element(
                col["x"],
                y,
                col["w"],
                row_h,
                [
                    {
                        "style": style,
                        "color": color,
                        "runs": [{"t": text}],
                    }
                ],
                spec=spec,
            )
        )
    return elements


def build_backup_section_divider_slide() -> dict:
    return {
        "_id": BACKUP_SECTION_DIVIDER_SLIDE_ID,
        "bg": "$bone",
        "elements": [
            _slide_text_element(
                0.6,
                2.85,
                12.1,
                1.0,
                [
                    {
                        "style": "title",
                        "color": "$black",
                        "align": "center",
                        "runs": [{"t": "Backup"}],
                    }
                ],
            )
        ],
    }


def build_backup_intro_slide(cap_count: int, category_count: int) -> dict:
    return {
        "_id": BACKUP_INTRO_SLIDE_ID,
        "bg": "$bone",
        "elements": [
            _slide_text_element(
                0.6,
                0.5,
                12.1,
                2.2,
                [
                    {
                        "style": "title",
                        "color": "$black",
                        "runs": [{"t": "Backup — full capability catalogue"}],
                    },
                    {
                        "style": "subhead",
                        "color": "$slate_700",
                        "space_before_pt": 6,
                        "runs": [
                            {
                                "t": (
                                    "%s capabilities across %s outcome areas · internal reference only"
                                )
                                % (cap_count, category_count)
                            }
                        ],
                    },
                    {
                        "style": "body_sm",
                        "color": "$slate_700",
                        "space_before_pt": 10,
                        "runs": [
                            {
                                "t": (
                                    "Use the main deck for onboarding. These appendix slides list every "
                                    "catalogue capability with a short description and example phrase. "
                                    "See docs/CAPABILITIES.md for the canonical source."
                                )
                            }
                        ],
                    },
                ],
            )
        ],
    }


def build_backup_capability_slide_objects(caps: list[dict]) -> list[dict]:
    if not caps:
        raise OnboardingSyncError("Backup capability slides require at least one capability")

    spec = load_deck_chrome_spec()
    max_rows = _max_backup_rows_per_slide(spec)
    grouped = _group_catalogue_capabilities(caps)
    slides: list[dict] = [build_backup_intro_slide(len(caps), len(grouped))]

    for category, chunk in grouped:
        pages = [chunk[offset : offset + max_rows] for offset in range(0, len(chunk), max_rows)]
        total_pages = len(pages)
        for page_num, subchunk in enumerate(pages, start=1):
            if total_pages > 1:
                title = "Backup — %s (%d of %d)" % (category, page_num, total_pages)
            else:
                title = "Backup — %s" % category
            subtitle = "%s capabilities in this outcome area" % len(chunk)

            elements: list[dict] = [
                _slide_text_element(
                    0.6,
                    0.5,
                    12.1,
                    1.05,
                    [
                        {
                            "style": "title",
                            "color": "$black",
                            "runs": [{"t": title}],
                        },
                        {
                            "style": "subhead",
                            "color": "$slate_700",
                            "space_before_pt": 4,
                            "runs": [{"t": subtitle}],
                        },
                    ],
                )
            ]

            row_y = BACKUP_TABLE_TOP
            elements.extend(_backup_table_header_row(row_y))
            row_y += BACKUP_TABLE_HEADER_H + 0.08
            row_h = _backup_row_height(len(subchunk))
            for cap in subchunk:
                elements.extend(_backup_table_data_row(row_y, cap, row_h=row_h))
                row_y += row_h + 0.04

            slides.append(
                {
                    "_id": _backup_slide_id(category, page=page_num),
                    "bg": "$bone",
                    "elements": elements,
                }
            )
    return slides


def hash_backup_catalogue_payload(caps: list[dict]) -> str:
    rows: list[dict] = []
    for cap in sorted(caps, key=lambda item: (item.get("category", ""), item.get("id", ""))):
        rows.append(
            {
                "id": cap.get("id", ""),
                "display_name": cap.get("display_name", ""),
                "category": cap.get("category", ""),
                "availability": cap.get("availability", ""),
                "description": _normalize_capability_description(cap.get("description", "")),
                "example": _backup_capability_example(cap),
            }
        )
    payload = json.dumps(rows, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def upsert_backup_capability_slides(deck: dict, caps: list[dict] | None = None) -> list[dict]:
    caps = caps if caps is not None else parse_catalogue_capabilities()
    backup_slides = [build_backup_section_divider_slide()] + build_backup_capability_slide_objects(caps)
    slides = [
        slide
        for slide in deck.get("slides", [])
        if not _is_backup_appendix_slide(str(slide.get("_id", "")))
    ]
    close_index = 0
    for index, slide in enumerate(slides):
        if slide.get("_id") == CLOSE_SLIDE_ID:
            close_index = index + 1
            break
    for offset, slide in enumerate(backup_slides):
        slides.insert(close_index + offset, slide)
    deck["slides"] = slides
    return backup_slides


def sync_backup_capability_slides(*, apply: bool) -> tuple[list[str], bool, str, bool]:
    caps = parse_catalogue_capabilities()
    payload_hash = hash_backup_catalogue_payload(caps)
    previous = load_sync_state()
    prev_hash = previous.get("backup_capability_slide", {}).get("payload_hash")
    messages: list[str] = []

    # apply_deck_visual_standards deterministically upserts the appendix from the
    # current catalogue. Compare the resulting deck in memory with the checked-in
    # deck; do not let an old sync-state hash create a false release failure.
    deck = json.loads(read_text(DECK_ONBOARDING))
    expected = copy.deepcopy(deck)
    apply_deck_visual_standards(expected)
    update_deck_footers(expected)
    outputs_current = expected == deck
    state_refresh_needed = payload_hash != prev_hash

    if outputs_current:
        messages.append("Backup capability slides: current")
        if state_refresh_needed:
            messages.append(
                "Backup capability sync-state metadata is stale, but rendered source artifacts are current"
            )
        return messages, False, payload_hash, state_refresh_needed

    messages.append("Backup capability slides: update required")
    messages.append(
        "Regenerated appendix slides for %s catalogue capabilities" % len(caps)
    )
    if not apply:
        messages.append("Would update backup capability slides in deck-onboarding.json")
        return messages, True, payload_hash, True

    require_deck_contrast_audit(expected)
    DECK_ONBOARDING.write_text(json.dumps(expected, indent=2) + "\n", encoding="utf-8")
    sync_onboarding_ppt_md(len(expected.get("slides", [])), apply=True)
    try:
        regenerate_onboarding_ppt()
        messages.append(
            "Regenerated SkillFoundry-Onboarding-v%s.pptx (%s slides)"
            % (ONBOARDING_DECK_VERSION, len(expected.get("slides", [])))
        )
    except (subprocess.CalledProcessError, OnboardingSyncError) as exc:
        messages.append("Deck JSON updated; PPT regeneration skipped or failed: %s" % exc)
    return messages, True, payload_hash, True


def _capability_slide_sort_key(slide_id: str) -> tuple[int, int]:
    if not _is_capability_slide(slide_id):
        return (9999, 0)
    slug = slide_id.split(" — ", 1)[-1] if " — " in slide_id else slide_id
    match = re.match(r"^(.+?)(?:-(\d+))?$", slug)
    base = match.group(1) if match else slug
    page = int(match.group(2)) if match and match.group(2) else 1
    try:
        group_idx = CAPABILITY_GROUP_SLUG_ORDER.index(base)
    except ValueError:
        group_idx = 999
    return (group_idx, page)


def reorder_onboarding_slides(slides: list[dict]) -> list[dict]:
    """Place CCI and capability slides in consultant narrative order."""
    by_id = {slide.get("_id"): slide for slide in slides}
    capability_slides = sorted(
        [slide for slide in slides if _is_capability_slide(str(slide.get("_id", "")))],
        key=lambda slide: _capability_slide_sort_key(str(slide.get("_id", ""))),
    )
    ordered: list[dict] = []
    for slide_id in ONBOARDING_SLIDE_ORDER_BEFORE_CAPABILITY:
        slide = by_id.get(slide_id)
        if slide is not None:
            ordered.append(slide)
    ordered.extend(capability_slides)
    for slide_id in ONBOARDING_SLIDE_ORDER_AFTER_CAPABILITY:
        slide = by_id.get(slide_id)
        if slide is not None:
            ordered.append(slide)
    seen = {slide.get("_id") for slide in ordered}
    for slide in slides:
        if slide.get("_id") not in seen:
            ordered.append(slide)
    return ordered


def upsert_capability_slides_in_deck(deck: dict, capability_slides: list[dict]) -> dict:
    slides = [s for s in deck.get("slides", []) if not _is_capability_slide(str(s.get("_id", "")))]
    insert_at = 0
    for index, existing in enumerate(slides):
        if existing.get("_id") == "s04 capabilities":
            insert_at = index + 1
            break
    for offset, slide in enumerate(capability_slides):
        slides.insert(insert_at + offset, slide)
    deck["slides"] = reorder_onboarding_slides(slides)
    return deck


def upsert_capability_slide_in_deck(deck: dict, slide: dict) -> dict:
    return upsert_capability_slides_in_deck(deck, [slide])


def _slide_uses_dark_footer(slide: dict) -> bool:
    if slide.get("bg") == "$black":
        return True
    for element in slide.get("elements", []):
        if element.get("type") == "title_slide" and element.get("ground") == "dark":
            return True
    return False


def _deck_footer_element(footer: str, *, dark: bool, spec: dict | None = None) -> dict:
    chrome = (spec or load_deck_chrome_spec())["chrome"]["footer"]
    return {
        "_deck_footer": True,
        "type": "text",
        "x": chrome["x"],
        "y": chrome["y"],
        "w": chrome["w"],
        "h": chrome["h"],
        "paras": [
            {
                "style": chrome["style"],
                "color": chrome["color_on_dark"] if dark else chrome["color_on_light"],
                "align": chrome["align"],
                "runs": [{"t": footer}],
            }
        ],
    }


def _deck_page_element(page_no: int, *, dark: bool, spec: dict | None = None) -> dict:
    chrome = (spec or load_deck_chrome_spec())["chrome"]["page_number"]
    return {
        "_deck_page": True,
        "type": "text",
        "x": chrome["x"],
        "y": chrome["y"],
        "w": chrome["w"],
        "h": chrome["h"],
        "paras": [
            {
                "style": chrome["style"],
                "color": chrome["color_on_dark"] if dark else chrome["color_on_light"],
                "align": chrome["align"],
                "runs": [{"t": str(page_no)}],
            }
        ],
    }


def _strip_deck_footer_elements(slide: dict) -> None:
    slide["elements"] = [e for e in slide.get("elements", []) if not e.get("_deck_footer")]


def _strip_deck_page_elements(slide: dict) -> None:
    slide["elements"] = [e for e in slide.get("elements", []) if not e.get("_deck_page")]


def _normalize_para_colors(para: dict, body_color: str) -> None:
    if para.get("color") in ("$slate", "$twilight_700"):
        para["color"] = body_color


def _slide_is_dark(slide: dict) -> bool:
    if slide.get("bg") == "$black":
        return True
    for element in slide.get("elements", []):
        if element.get("type") == "title_slide" and element.get("ground") == "dark":
            return True
    return False


def _normalize_element_text_contrast(element: dict, contrast: dict) -> None:
    dark_fills = frozenset(contrast.get("dark_panel_fills", ("$black",)))
    fill = element.get("fill")
    if fill not in dark_fills or not element.get("paras"):
        return
    forbidden_on_dark = frozenset(contrast.get("forbidden_text_on_dark", ()))
    heading = contrast.get("dark_panel_heading_text", "$yellow")
    body = contrast.get("dark_panel_body_text", "$white")
    for para in element.get("paras", []):
        color = para.get("color")
        if color == heading:
            continue
        if color in forbidden_on_dark or color in ("$slate_700", "$slate"):
            para["color"] = body
        for run in para.get("runs", []):
            run_color = run.get("color")
            if run_color == heading:
                continue
            if run_color in forbidden_on_dark or run_color in ("$slate_700", "$slate"):
                run["color"] = body


def _normalize_text_contrast_on_slide(slide: dict, contrast: dict) -> None:
    slide_dark = _slide_is_dark(slide)
    forbidden_on_light = frozenset(contrast.get("forbidden_text_on_bone", ()))
    forbidden_on_dark = frozenset(contrast.get("forbidden_text_on_dark", ()))
    dark_fills = frozenset(contrast.get("dark_panel_fills", ("$black",)))
    for element in slide.get("elements", []):
        paras = element.get("paras", [])
        if not paras:
            continue
        element_dark = slide_dark or element.get("fill") in dark_fills
        for para in paras:
            color = para.get("color")
            if element_dark and color in forbidden_on_dark:
                para["color"] = contrast.get("muted_text_on_dark", "$warm_slate")
            elif not element_dark and color in forbidden_on_light:
                para["color"] = contrast["body_text_on_bone"]
            for run in para.get("runs", []):
                run_color = run.get("color")
                if element_dark and run_color in forbidden_on_dark:
                    run["color"] = contrast.get("muted_text_on_dark", "$warm_slate")
                elif not element_dark and run_color in forbidden_on_light:
                    run["color"] = contrast.get("heading_on_bone", "$black")


def _is_callout_bar(element: dict) -> bool:
    if element.get("type") != "roundrect" or not element.get("paras"):
        return False
    width = float(element.get("w", 0))
    height = float(element.get("h", 0))
    y_pos = float(element.get("y", 0))
    return width >= 10.0 and height <= 0.8 and y_pos >= 5.0


def _normalize_element_contrast(element: dict, contrast: dict) -> None:
    forbidden = frozenset(contrast["forbidden_row_fills_on_bone"])
    fill = element.get("fill")
    if fill in forbidden or fill == "$morning_100":
        if _is_callout_bar(element):
            callout = contrast["callout_bar"]
            element["fill"] = callout["fill"]
            for para in element.get("paras", []):
                para["color"] = callout["text"]
        else:
            element["fill"] = contrast["content_card_fill_on_bone"]
    for para in element.get("paras", []):
        _normalize_para_colors(para, contrast["body_text_on_bone"])
    if element.get("type") != "text":
        return
    for para in element.get("paras", []):
        _normalize_para_colors(para, contrast["body_text_on_bone"])


def _apply_title_slide_layout(slide: dict, spec: dict) -> None:
    if slide.get("_id") != "s01 title":
        return
    layout = spec["title_slide_layout"]
    background = dict(layout["background"])
    background.pop("internal_only_assets", None)
    main = layout["main_title"]
    subtitle = layout["subtitle"]
    author = layout["author_line"]
    author_para = {
        "style": author["style"],
        "color": author["color"],
        "align": "left",
        "runs": [{"t": author["text"]}],
    }
    if author.get("size_pt"):
        author_para["size_pt"] = author["size_pt"]
    slide["elements"] = [
        background,
        {
            "_title_main": True,
            "type": "text",
            "x": main["x"],
            "y": main["y"],
            "w": main["w"],
            "h": main["h"],
            "paras": [
                {
                    "style": main["style"],
                    "align": "left",
                    "runs": list(main["runs"]),
                }
            ],
        },
        {
            "_title_subtitle": True,
            "type": "text",
            "x": subtitle["x"],
            "y": subtitle["y"],
            "w": subtitle["w"],
            "h": subtitle["h"],
            "paras": [
                {
                    "style": subtitle["style"],
                    "color": subtitle["color"],
                    "align": "left",
                    "runs": [{"t": subtitle["text"]}],
                }
            ],
        },
        {
            "_title_author": True,
            "type": "text",
            "x": author["x"],
            "y": author["y"],
            "w": author["w"],
            "h": author["h"],
            "paras": [author_para],
        },
    ]


def _element_bounds(element: dict) -> tuple[float, float, float, float] | None:
    if element.get("type") not in ("text", "roundrect"):
        return None
    x = element.get("x")
    y = element.get("y")
    w = element.get("w")
    h = element.get("h")
    if x is None or y is None or w is None or h is None:
        return None
    return (float(x), float(y), float(w), float(h))


def _boxes_overlap(
    first: tuple[float, float, float, float],
    second: tuple[float, float, float, float],
    *,
    margin: float = 0.0,
) -> bool:
    ax, ay, aw, ah = first
    bx, by, bw, bh = second
    return not (
        ax + aw + margin <= bx
        or bx + bw + margin <= ax
        or ay + ah + margin <= by
        or by + bh + margin <= ay
    )


def _is_chrome_element(element: dict) -> bool:
    return bool(element.get("_deck_footer") or element.get("_deck_page"))


def _is_text_carrier(element: dict) -> bool:
    if element.get("type") == "text" and element.get("paras"):
        return True
    return element.get("type") == "roundrect" and bool(element.get("paras"))


def _element_overlap_label(element: dict, index: int) -> str:
    if element.get("_deck_footer"):
        return "footer"
    if element.get("_deck_page"):
        return "page number"
    if element.get("_title_main"):
        return "title"
    if element.get("_title_subtitle"):
        return "subtitle"
    if element.get("_title_author"):
        return "author"
    for para in element.get("paras", []):
        for run in para.get("runs", []):
            text = run.get("t", "").strip()
            if text:
                return text[:48]
    return "element %d" % index


def _content_bottom_limit(spec: dict) -> float:
    layout = spec.get("layout_rules", {})
    footer_y = spec["chrome"]["footer"]["y"]
    clearance = layout.get("footer_clearance_in", 0.15)
    return float(layout.get("content_bottom_max_in", round(footer_y - clearance, 2)))


def audit_capability_table_cell_anchors(deck: dict, spec: dict | None = None) -> list[str]:
    """Ensure tabular cell text uses element-level vertical centering (renderer requirement)."""
    spec = spec or load_deck_chrome_spec()
    required_anchor = spec.get("table_layout", {}).get("cell_text_anchor", "middle")
    issues: list[str] = []

    for index, slide in enumerate(deck.get("slides", []), start=1):
        slide_id = str(slide.get("_id", ""))
        if not _is_detail_table_slide(slide_id):
            continue
        for element_index, element in enumerate(slide.get("elements", [])):
            if element.get("type") != "text":
                continue
            if _is_chrome_element(element):
                continue
            y_pos = element.get("y")
            table_top = BACKUP_TABLE_TOP if _is_backup_capability_slide(slide_id) else CAPABILITY_TABLE_TOP
            if y_pos is None or float(y_pos) < table_top - 0.01:
                continue
            if element.get("anchor") != required_anchor:
                label = _element_overlap_label(element, element_index)
                issues.append(
                    "Slide %d (%s): table cell %s must use anchor=%s (found %s)"
                    % (
                        index,
                        slide_id,
                        label,
                        required_anchor,
                        element.get("anchor", "none"),
                    )
                )
    return issues


def audit_deck_text_overlap(deck: dict, spec: dict | None = None) -> list[str]:
    """Detect text-on-text collisions and content intruding into the footer zone."""
    spec = spec or load_deck_chrome_spec()
    layout = spec.get("layout_rules", {})
    separation = float(layout.get("min_text_separation_in", 0.02))
    content_bottom_max = _content_bottom_limit(spec)
    issues: list[str] = []

    for index, slide in enumerate(deck.get("slides", []), start=1):
        slide_id = slide.get("_id", "slide-%d" % index)
        text_boxes: list[tuple[tuple[float, float, float, float], dict, int, str]] = []

        for element_index, element in enumerate(slide.get("elements", [])):
            bounds = _element_bounds(element)
            if bounds is None:
                continue

            if not _is_chrome_element(element):
                _, y_pos, _, height = bounds
                bottom = y_pos + height
                if bottom > content_bottom_max + 0.001:
                    label = _element_overlap_label(element, element_index)
                    issues.append(
                        "Slide %d (%s): %s extends to y=%.2f (max %.2f before footer)"
                        % (index, slide_id, label, bottom, content_bottom_max)
                    )

            if not _is_text_carrier(element):
                continue
            text_boxes.append(
                (
                    bounds,
                    element,
                    element_index,
                    _element_overlap_label(element, element_index),
                )
            )

        for left in range(len(text_boxes)):
            for right in range(left + 1, len(text_boxes)):
                left_bounds, left_element, _, left_label = text_boxes[left]
                right_bounds, right_element, _, right_label = text_boxes[right]
                if not _boxes_overlap(left_bounds, right_bounds, margin=separation):
                    continue
                if _is_chrome_element(left_element) and _is_chrome_element(right_element):
                    continue
                if _is_chrome_element(left_element) or _is_chrome_element(right_element):
                    content_label = right_label if _is_chrome_element(left_element) else left_label
                    chrome_label = left_label if _is_chrome_element(left_element) else right_label
                    issues.append(
                        "Slide %d (%s): %s overlaps %s"
                        % (index, slide_id, content_label, chrome_label)
                    )
                    continue
                issues.append(
                    "Slide %d (%s): text overlaps text (%s / %s)"
                    % (index, slide_id, left_label, right_label)
                )
    return issues


def audit_deck_visual_issues(deck: dict) -> list[str]:
    spec = load_deck_chrome_spec()
    contrast = spec["contrast"]
    forbidden = frozenset(contrast["forbidden_row_fills_on_bone"])
    forbidden_on_dark = frozenset(contrast.get("forbidden_text_on_dark", ()))
    forbidden_on_light = frozenset(contrast.get("forbidden_text_on_bone", ()))
    dark_fills = frozenset(contrast.get("dark_panel_fills", ("$black",)))
    issues: list[str] = []
    for index, slide in enumerate(deck.get("slides", []), start=1):
        slide_id = slide.get("_id", "slide-%d" % index)
        slide_dark = _slide_is_dark(slide)
        for element in slide.get("elements", []):
            fill = element.get("fill")
            if fill in forbidden:
                issues.append("Slide %d (%s): forbidden fill %s" % (index, slide_id, fill))
            element_dark = slide_dark or fill in dark_fills
            for para in element.get("paras", []):
                color = para.get("color")
                if element_dark and color in forbidden_on_dark:
                    issues.append(
                        "Slide %d (%s): dark-on-dark text %s on fill %s"
                        % (index, slide_id, color, fill or slide.get("bg"))
                    )
                elif not element_dark and color in forbidden_on_light:
                    issues.append(
                        "Slide %d (%s): light-on-light text %s"
                        % (index, slide_id, color)
                    )
        has_footer = any(e.get("_deck_footer") for e in slide.get("elements", []))
        has_page = any(e.get("_deck_page") for e in slide.get("elements", []))
        if not has_footer:
            issues.append("Slide %d (%s): missing custom footer" % (index, slide_id))
        if not has_page:
            issues.append("Slide %d (%s): missing custom page number" % (index, slide_id))
    issues.extend(audit_deck_text_overlap(deck, spec))
    issues.extend(audit_capability_table_cell_anchors(deck, spec))
    return issues


def _cci_callout_bar(y: float, text: str) -> dict:
    return {
        "type": "roundrect",
        "x": 0.6,
        "y": y,
        "w": 12.133,
        "h": 0.55,
        "fill": "$black",
        "line": "none",
        "radius": 0.1,
        "paras": [
            {
                "style": "body_sm",
                "color": "$yellow",
                "align": "center",
                "anchor": "middle",
                "runs": [{"t": text}],
            }
        ],
        "anchor": "middle",
    }


def _build_evidence_led_context_slide() -> dict:
    return {
        "_id": "s04a evidence-led context",
        "bg": "$bone",
        "elements": [
            _slide_text_element(
                0.6,
                0.55,
                12.1,
                1.1,
                [
                    {
                        "style": "title",
                        "color": "$black",
                        "runs": [{"t": "Understand before you design."}],
                    },
                    {
                        "style": "subhead",
                        "color": "$slate_700",
                        "space_before_pt": 6,
                        "runs": [
                            {
                                "t": "Customer Context Intelligence — evidence-led discovery inside one SkillFoundry."
                            }
                        ],
                    },
                ],
            ),
            _slide_text_element(
                0.6,
                2.0,
                12.0,
                3.2,
                [
                    {
                        "style": "body",
                        "color": "$slate_700",
                        "space_after_pt": 14,
                        "runs": [
                            {
                                "t": "Separate facts, claims, assumptions, unknowns, and contradictions in your source material."
                            }
                        ],
                    },
                    {
                        "style": "body",
                        "color": "$slate_700",
                        "space_after_pt": 14,
                        "runs": [
                            {
                                "t": "Research in decision-led waves — not generic reports."
                            }
                        ],
                    },
                    {
                        "style": "body",
                        "color": "$slate_700",
                        "runs": [
                            {
                                "t": "Validate and reframe the opportunity before solution design."
                            }
                        ],
                    },
                ],
            ),
        ],
    }


def _build_evidence_led_examples_slide() -> dict:
    examples = [
        "Help me understand what this customer really needs before we scope the work.",
        "Separate facts, assumptions, unknowns, and contradictions in these files.",
        "Research this industry so I can ask better discovery questions.",
    ]
    elements = [
        _slide_text_element(
            0.6,
            0.55,
            12.1,
            1.1,
            [
                {
                    "style": "title",
                    "color": "$black",
                    "runs": [{"t": "Say it naturally — evidence-led discovery."}],
                },
                {
                    "style": "subhead",
                    "color": "$slate_700",
                    "space_before_pt": 6,
                    "runs": [
                        {
                            "t": "Customer Context Intelligence activates from plain language — no special commands."
                        }
                    ],
                },
            ],
        )
    ]
    callout_y = 2.05
    for example in examples:
        elements.append(_cci_callout_bar(callout_y, example))
        callout_y += 0.72
    elements.append(
        _slide_text_element(
            0.6,
            callout_y + 0.15,
            12.0,
            0.55,
            [
                {
                    "style": "body_sm",
                    "color": "$slate_700",
                    "runs": [
                        {
                            "t": "More examples: docs/CUSTOMER_CONTEXT_INTELLIGENCE_ONBOARDING.md"
                        }
                    ],
                }
            ],
        )
    )
    return {
        "_id": "s04a2 evidence-led examples",
        "bg": "$bone",
        "elements": elements,
    }


def _build_go_deeper_slide() -> dict:
    guides = [
        ("What SkillFoundry can do", "docs/CAPABILITIES.md"),
        ("Your first week, step by step", "docs/GETTING_STARTED.md"),
        ("Evidence-led customer research", "docs/CUSTOMER_CONTEXT_INTELLIGENCE_ONBOARDING.md"),
    ]
    guide_paras: list[dict] = []
    for label, path in guides:
        guide_paras.append(
            {
                "style": "body",
                "color": "$slate_700",
                "space_after_pt": 14,
                "runs": [
                    {"t": "• %s — " % label},
                    {"t": path, "color": "$black"},
                ],
            }
        )
    return {
        "_id": "s07b go deeper",
        "bg": "$bone",
        "elements": [
            _slide_text_element(
                0.6,
                0.55,
                12.1,
                1.1,
                [
                    {
                        "style": "title",
                        "color": "$black",
                        "runs": [{"t": "When you want more detail."}],
                    },
                    {
                        "style": "subhead",
                        "color": "$slate_700",
                        "space_before_pt": 6,
                        "runs": [
                            {
                                "t": "Open these guides in the SkillFoundry folder — only when you need them."
                            }
                        ],
                    },
                ],
            ),
            _slide_text_element(0.6, 2.05, 12.0, 3.5, guide_paras),
        ],
    }


def _build_start_tool_slide() -> dict:
    surfaces = load_platform_runtime_surfaces()
    enabled = set(surfaces)
    tools: list[tuple[str, str]] = []
    if "cursor" in enabled or "claude-code" in enabled:
        if {"cursor", "claude-code"}.issubset(enabled):
            label = "Cursor or Claude Code"
        elif "cursor" in enabled:
            label = "Cursor"
        else:
            label = "Claude Code"
        tools.append(
            (label, "Open %s — File → Open Workspace from File…" % WORKSPACE_FILENAME)
        )
    if "chatgpt" in enabled:
        tools.append(
            (
                "ChatGPT",
                "Follow slide 13 — copy project instructions; connect via SharePoint or OneDrive",
            )
        )
    if "m365-copilot" in enabled:
        tools.append(
            (
                "Microsoft 365 Copilot",
                "Follow slide 13 — paste Copilot instructions; open your project folder",
            )
        )
    if "github-copilot" in enabled:
        tools.append(
            (
                "GitHub Copilot",
                "Open this repository in VS Code with GitHub Copilot enabled",
            )
        )

    tool_paras: list[dict] = []
    for label, detail in tools:
        tool_paras.append(
            {
                "style": "body",
                "color": "$slate_700",
                "space_after_pt": 14,
                "runs": [
                    {"t": "• %s — " % label, "color": "$black"},
                    {"t": detail},
                ],
            }
        )
    return {
        "_id": "s07c start with your tool",
        "bg": "$bone",
        "elements": [
            _slide_text_element(
                0.6,
                0.55,
                12.1,
                1.15,
                [
                    {
                        "style": "title",
                        "color": "$black",
                        "runs": [{"t": "Start with your AI tool."}],
                    },
                    {
                        "style": "subhead",
                        "color": "$slate_700",
                        "space_before_pt": 6,
                        "runs": [
                            {
                                "t": "SkillFoundry works in %s."
                                % runtime_surface_sentence(surfaces)
                            }
                        ],
                    },
                ],
            ),
            _slide_text_element(0.6, 2.0, 12.0, 4.2, tool_paras),
        ],
    }


def _build_close_slide() -> dict:
    return {
        "_id": "s07 close",
        "bg": "$black",
        "elements": [
            _slide_text_element(
                0.6,
                0.85,
                12.0,
                1.0,
                [
                    {
                        "style": "title",
                        "color": "$white",
                        "runs": [
                            {"t": "Your next steps — "},
                            {"t": "start now", "color": "$yellow"},
                        ],
                    }
                ],
            ),
            _slide_text_element(
                0.6,
                2.05,
                12.0,
                3.35,
                [
                    {
                        "style": "body",
                        "color": "$white",
                        "space_after_pt": 12,
                        "runs": [
                            {
                                "t": "1. Open SkillFoundry using the tool you chose on the previous slide."
                            }
                        ],
                    },
                    {
                        "style": "body",
                        "color": "$white",
                        "space_after_pt": 12,
                        "runs": [
                            {
                                "t": '2. In chat, say: "I\'m new. Help me get started."'
                            }
                        ],
                    },
                    {
                        "style": "body",
                        "color": "$white",
                        "space_after_pt": 12,
                        "runs": [
                            {
                                "t": "3. Read START_HERE.md in the SkillFoundry folder — about two minutes."
                            }
                        ],
                    },
                    {
                        "style": "body",
                        "color": "$white",
                        "runs": [
                            {
                                "t": '4. When you finish a session, say Continue, Do handoff, or I\'m done.'
                            }
                        ],
                    },
                ],
            ),
            _slide_text_element(
                0.6,
                5.55,
                12.0,
                0.7,
                [
                    {
                        "style": "body",
                        "color": "$white",
                        "runs": [
                            {"t": "Need help with SkillFoundry? "},
                            {
                                "t": PLATFORM_CONTACT_EMAIL,
                                "color": "$white",
                                "bold": True,
                            },
                        ],
                    }
                ],
            ),
        ],
    }


def _set_run_text(element: dict, text: str) -> None:
    for para in element.get("paras", []):
        for run in para.get("runs", []):
            if "t" in run:
                run["t"] = text
                return


GO_DEEPER_SLIDE_ID = "s07b go deeper"
START_TOOL_SLIDE_ID = "s07c start with your tool"


def _replace_workspace_filename(text: str) -> str:
    return text.replace(WORKSPACE_LEGACY_FILENAME, WORKSPACE_FILENAME)


def update_onboarding_deck_content(deck: dict) -> None:
    """Keep consultant-facing onboarding deck copy aligned with current capabilities."""
    slides = deck.setdefault("slides", [])
    cci_slides = [_build_evidence_led_context_slide(), _build_evidence_led_examples_slide()]
    slides = [slide for slide in slides if slide.get("_id") not in CCI_SLIDE_IDS]
    slides = [slide for slide in slides if slide.get("_id") not in {GO_DEEPER_SLIDE_ID, START_TOOL_SLIDE_ID}]
    insert_at = 0
    for index, slide in enumerate(slides):
        if slide.get("_id") == "s04 capabilities":
            insert_at = index + 1
            break
    for offset, cci_slide in enumerate(cci_slides):
        slides.insert(insert_at + offset, cci_slide)

    for index, slide in enumerate(slides):
        if slide.get("_id") == "s07 close":
            slides[index] = _build_close_slide()
            slides.insert(index, _build_start_tool_slide())
            slides.insert(index, _build_go_deeper_slide())
            break
    else:
        slides.append(_build_go_deeper_slide())
        slides.append(_build_start_tool_slide())
        slides.append(_build_close_slide())

    deck["slides"] = reorder_onboarding_slides(slides)

    for slide in deck["slides"]:
        slide_id = slide.get("_id", "")
        for element in slide.get("elements", []):
            for para in element.get("paras", []):
                for run in para.get("runs", []):
                    if "t" in run:
                        run["t"] = _replace_workspace_filename(str(run["t"]))
        if slide_id == "s03 how to begin":
            for element in slide.get("elements", []):
                for para in element.get("paras", []):
                    for run in para.get("runs", []):
                        if run.get("t") == "%s in Cursor" % WORKSPACE_FILENAME:
                            run["t"] = "%s in Cursor or Claude Code" % WORKSPACE_FILENAME
        elif slide_id == "s04 capabilities":
            for element in slide.get("elements", []):
                for para in element.get("paras", []):
                    for run in para.get("runs", []):
                        text = run.get("t", "")
                        if text == "Customer research, discovery preparation":
                            run["t"] = "Customer research, progressive research, discovery"
                        elif text == "Evidence, stakeholders, requirements":
                            run["t"] = "Evidence governance, synthesis, current state"
                        elif text.startswith("35+ capabilities") or "capabilities across" in text:
                            capability_count, category_count = capability_stats()
                            run["t"] = (
                                "%s+ capabilities across %s outcome areas · docs/CAPABILITIES.md"
                                % (capability_count, category_count)
                            )
        elif slide_id == "s02 what is skillfoundry":
            for element in slide.get("elements", []):
                for para in element.get("paras", []):
                    for run in para.get("runs", []):
                        if run.get("t") == "Research customers, prepare for meetings, and develop strategy and roadmaps.":
                            run["t"] = (
                                "Research customers, govern evidence, prepare for meetings, "
                                "and develop strategy and roadmaps."
                            )


def apply_deck_visual_standards(deck: dict) -> None:
    update_onboarding_deck_content(deck)
    upsert_backup_capability_slides(deck)
    deck["slides"] = reorder_onboarding_slides(deck.get("slides", []))
    spec = load_deck_chrome_spec()
    contrast = spec["contrast"]
    for slide in deck.get("slides", []):
        _apply_title_slide_layout(slide, spec)
    for slide in deck.get("slides", []):
        if slide.get("bg") == "$bone" or slide.get("_id") == "s01 title":
            for element in slide.get("elements", []):
                _normalize_element_contrast(element, contrast)
        for element in slide.get("elements", []):
            _normalize_element_text_contrast(element, contrast)
        _normalize_text_contrast_on_slide(slide, contrast)


def update_deck_footers(deck: dict) -> None:
    spec = load_deck_chrome_spec()
    footer = "SkillFoundry Onboarding v%s · %s" % (ONBOARDING_DECK_VERSION, ONBOARDING_DECK_DATE)
    for page_no, slide in enumerate(deck.get("slides", []), start=1):
        chrome = slide.get("chrome")
        if isinstance(chrome, dict):
            chrome.pop("footer", None)
            chrome["page_number"] = False
        elif chrome is None:
            slide["chrome"] = {"page_number": False}
        dark = _slide_uses_dark_footer(slide)
        _strip_deck_footer_elements(slide)
        _strip_deck_page_elements(slide)
        slide.setdefault("elements", []).append(_deck_footer_element(footer, dark=dark, spec=spec))
        slide["elements"].append(_deck_page_element(page_no, dark=dark, spec=spec))
        close = slide.get("_id") == "s07 close"
        if close:
            for element in slide.get("elements", []):
                if element.get("type") != "text":
                    continue
                for para in element.get("paras", []):
                    for run in para.get("runs", []):
                        if run.get("t", "").startswith("Onboarding deck version"):
                            run["t"] = (
                                "Onboarding deck version %s · Created %s · SkillFoundry"
                                % (ONBOARDING_DECK_VERSION, ONBOARDING_DECK_DATE)
                            )


def sync_onboarding_ppt_md(slide_count: int, *, apply: bool) -> bool:
    text = read_text(ONBOARDING_PPT_MD)
    updated = text
    updated = re.sub(
        r"\| \*\*File\*\* \| `SkillFoundry-Onboarding-v[\d.]+\.pptx`",
        "| **File** | `SkillFoundry-Onboarding-v%s.pptx`" % ONBOARDING_DECK_VERSION,
        updated,
        count=1,
    )
    updated = re.sub(
        r"\| \*\*Version\*\* \| [\d.]+",
        "| **Version** | %s" % ONBOARDING_DECK_VERSION,
        updated,
        count=1,
    )
    updated = re.sub(
        r"\| \*\*Slides\*\* \| \d+",
        "| **Slides** | %s" % slide_count,
        updated,
        count=1,
    )
    updated = re.sub(
        r"-o SkillFoundry-Onboarding-v[\d.]+\.pptx",
        "-o SkillFoundry-Onboarding-v%s.pptx" % ONBOARDING_DECK_VERSION,
        updated,
        count=1,
    )
    history_row = (
        "| %s | %s | Larger white email hyperlink on close slide |"
        % (ONBOARDING_DECK_VERSION, ONBOARDING_DECK_DATE)
    )
    if history_row not in updated:
        updated = updated.replace(
            "| Version | Date | Notes |\n|---------|------|-------|",
            "| Version | Date | Notes |\n|---------|------|-------|\n" + history_row,
            1,
        )
    changed = updated != text
    if changed and apply:
        ONBOARDING_PPT_MD.write_text(updated, encoding="utf-8")
    return changed


def require_deck_contrast_audit(deck: dict) -> None:
    issues = audit_deck_visual_issues(deck)
    if issues:
        raise OnboardingSyncError(
            "Deck quality audit failed (contrast, layout, overlap):\n"
            + "\n".join("- " + i for i in issues)
        )


def regenerate_onboarding_ppt() -> None:
    deck = json.loads(read_text(DECK_ONBOARDING))
    require_deck_contrast_audit(deck)
    output = ROOT / ("SkillFoundry-Onboarding-v%s.pptx" % ONBOARDING_DECK_VERSION)
    generator = ROOT / ".cursor/skills/brand-presentation/generate_presentation.py"
    if not generator.is_file():
        raise OnboardingSyncError("Presentation generator not found: %s" % generator)
    subprocess.run(
        [
            sys.executable,
            str(generator),
            "generate",
            str(DECK_ONBOARDING),
            "-o",
            str(output),
        ],
        check=True,
        cwd=str(ROOT),
    )
    footer = "SkillFoundry Onboarding v%s · %s" % (ONBOARDING_DECK_VERSION, ONBOARDING_DECK_DATE)
    enhancer = ROOT / "scripts/enhance_onboarding_pptx.py"
    if not enhancer.is_file():
        raise OnboardingSyncError("Onboarding PPT enhancer not found: %s" % enhancer)
    subprocess.run(
        [
            sys.executable,
            str(enhancer),
            str(output),
            footer,
            PLATFORM_CONTACT_EMAIL,
        ],
        check=True,
        cwd=str(ROOT),
    )


def sync_capability_slide(
    records: list[SkillRecord],
    previous: dict,
    *,
    apply: bool,
    skill_changes: list[str],
) -> tuple[list[str], bool, str, list[dict], bool]:
    """Synchronize capability/runtime onboarding sources and sync-state metadata.

    The previous sync-state fingerprint is advisory metadata. Release readiness
    is determined from the actual generated source artifacts so a SemVer-only
    platform release cannot create false onboarding drift.
    """
    messages: list[str] = []
    items = resolve_capability_slide_items()
    status, delta_messages = compare_capability_slide_state(items, previous)
    sources_fp = fingerprint_capability_sources()
    prev_sources_fp = previous.get("capability_slide", {}).get("sources_fingerprint")
    user_facing_skill_change = any(
        "user-facing" in msg.lower() and "onboarding impact: none" not in msg.lower()
        for msg in skill_changes
    )

    outputs_current, output_issues = onboarding_generated_outputs_current(items)
    if user_facing_skill_change and outputs_current:
        messages.append("Capability slide: review recommended (user-facing skill changed)")
    elif outputs_current:
        messages.append("Capability/runtime onboarding sources: current")
    else:
        messages.append("Capability/runtime onboarding sources: update required")
        messages.extend(output_issues)
        if status != "current":
            messages.extend(delta_messages)

    items_hash = hash_capability_slide_items(items)
    stored_hash = previous.get("capability_slide", {}).get("items_hash")
    state_refresh_needed = (
        items_hash != stored_hash or sources_fp != prev_sources_fp
    )
    if state_refresh_needed and outputs_current:
        messages.append(
            "Onboarding sync-state metadata is stale, but rendered source artifacts are current"
        )

    # Only actual generated output drift requires a write/release block. Sync-state
    # metadata can be refreshed by a normal apply without regenerating the deck.
    needs_write = not outputs_current
    if not needs_write:
        return messages, False, items_hash, items, state_refresh_needed

    slide = build_capability_slide_objects(items)
    deck = json.loads(read_text(DECK_ONBOARDING))
    deck = upsert_capability_slides_in_deck(deck, slide)
    apply_deck_visual_standards(deck)
    update_deck_footers(deck)
    slide_count = len(deck.get("slides", []))

    items_doc = {
        "schema_version": 1,
        "deck_version": ONBOARDING_DECK_VERSION,
        "generated_at": utc_now_iso(),
        "items": items,
    }

    if apply:
        DECK_ONBOARDING.write_text(json.dumps(deck, indent=2) + "\n", encoding="utf-8")
        CAPABILITY_SLIDE_ITEMS.write_text(json.dumps(items_doc, indent=2) + "\n", encoding="utf-8")
        sync_onboarding_ppt_md(slide_count, apply=True)
        try:
            regenerate_onboarding_ppt()
            messages.append(
                "Regenerated SkillFoundry-Onboarding-v%s.pptx (%s slides)"
                % (ONBOARDING_DECK_VERSION, slide_count)
            )
        except (subprocess.CalledProcessError, OnboardingSyncError) as exc:
            messages.append("Deck JSON updated; PPT regeneration skipped or failed: %s" % exc)
    else:
        messages.append("Would update generated onboarding source artifacts")

    return messages, True, items_hash, items, True


def render_examples_block(_records: list[SkillRecord]) -> str:
    """Outcome-oriented capability categories — not skill package names."""
    caps = parse_catalogue_capabilities()
    usable = [c for c in caps if c.get("availability") in {"available", "limited"}]
    by_category: dict[str, list[dict]] = {}
    for cap in usable:
        category = cap.get("category", "Other")
        by_category.setdefault(category, []).append(cap)

    lines = [
        "SkillFoundry supports **many capabilities** organised by outcome — not by "
        "technical packages. Examples by area:",
        "",
    ]
    for category in ONBOARDING_CATEGORIES:
        items = by_category.get(category, [])
        if not items:
            continue
        summary = CATEGORY_SUMMARIES.get(category, category)
        example = ""
        preferred_id = PREFERRED_EXAMPLE_CAPABILITY.get(category)
        if preferred_id:
            for item in items:
                if item.get("id") == preferred_id:
                    reqs = item.get("example_requests", [])
                    if reqs:
                        example = reqs[0]
                    break
        for item in items:
            for req in item.get("example_requests", []):
                if category == "Deliverable Creation" and "PowerPoint" in req:
                    example = req
                    break
                if not example:
                    example = req
            if example:
                break
        lines.append("- **%s** — %s" % (category, summary))
        if example:
            lines.append('  - *"%s"*' % example)
    lines.append("")
    lines.append("See **`docs/CAPABILITIES.md`** for the full catalogue (%s+ capabilities)." % len(usable))
    return "\n".join(lines)


def render_capabilities_footer(_records: list[SkillRecord]) -> str:
    caps = parse_catalogue_capabilities()
    capability_count, category_count = capability_stats(caps)
    return (
        "_Onboarding alignment note (maintained by `./scripts/onboarding-sync`): "
        "%s capabilities across %s outcome areas. Capabilities describe what you can "
        "accomplish — not skill folder counts._"
        % (capability_count, category_count)
    )


def replace_marked_region(text: str, region: str, new_body: str) -> tuple[str, bool]:
    start = "<!-- %s:start:%s -->" % (MARKER_PREFIX, region)
    end = "<!-- %s:end:%s -->" % (MARKER_PREFIX, region)
    pattern = re.compile(
        re.escape(start) + r"\n.*?\n" + re.escape(end),
        re.DOTALL,
    )
    replacement = "%s\n%s\n%s" % (start, new_body.rstrip(), end)
    if not pattern.search(text):
        raise OnboardingSyncError("Missing sync markers for region %s" % region)
    updated, count = pattern.subn(replacement, text, count=1)
    return updated, count == 1 and updated != text


def load_sync_state() -> dict:
    if not SYNC_STATE.is_file():
        return {"schema_version": 1, "last_sync_at": None, "skills": {}}
    return json.loads(read_text(SYNC_STATE))


def save_sync_state(
    records: list[SkillRecord],
    synced_at: str,
    *,
    capability_slide: dict | None = None,
    backup_capability_slide: dict | None = None,
) -> None:
    SYNC_STATE.parent.mkdir(parents=True, exist_ok=True)
    state = {
        "schema_version": 1,
        "last_sync_at": synced_at,
        "skills": {
            r.skill_id: {
                "fingerprint": r.fingerprint,
                "visibility": r.visibility,
                "include_in_onboarding": r.include_in_onboarding,
            }
            for r in records
        },
    }
    if capability_slide is not None:
        state["capability_slide"] = capability_slide
    elif SYNC_STATE.is_file():
        existing = json.loads(read_text(SYNC_STATE))
        if "capability_slide" in existing:
            state["capability_slide"] = existing["capability_slide"]
    if backup_capability_slide is not None:
        state["backup_capability_slide"] = backup_capability_slide
    elif SYNC_STATE.is_file():
        existing = json.loads(read_text(SYNC_STATE))
        if "backup_capability_slide" in existing:
            state["backup_capability_slide"] = existing["backup_capability_slide"]
    SYNC_STATE.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def detect_skill_changes(records: list[SkillRecord], previous: dict) -> list[str]:
    messages: list[str] = []
    prev_skills = previous.get("skills", {})
    current_ids = {r.skill_id for r in records}
    for record in records:
        prev = prev_skills.get(record.skill_id)
        if prev is None:
            if record.visibility == "user-facing":
                messages.append("Added user-facing skill: %s" % record.friendly_name)
            else:
                messages.append("Added internal skill: %s (onboarding impact: none)" % record.skill_id)
            continue
        if prev.get("fingerprint") != record.fingerprint:
            if record.visibility == "internal":
                messages.append("Changed internal skill: %s (onboarding impact: none)" % record.skill_id)
            else:
                messages.append("Changed user-facing skill: %s — review onboarding" % record.friendly_name)
    for skill_id in sorted(set(prev_skills) - current_ids):
        messages.append("Removed skill: %s — review onboarding and catalogue" % skill_id)
    return messages


def sync_documents(records: list[SkillRecord], synced_at: str, apply: bool) -> tuple[list[str], bool]:
    changes: list[str] = []
    changed_any = False

    examples = render_examples_block(records)
    start_text = read_text(START_HERE)
    new_start, changed = replace_marked_region(start_text, "examples", examples)
    if changed:
        changes.append("Updated START_HERE.md examples region")
        if apply:
            START_HERE.write_text(new_start, encoding="utf-8")
        changed_any = changed_any or changed

    footer = render_capabilities_footer(records)
    cap_text = read_text(CAPABILITIES_DOC)
    new_cap, changed = replace_marked_region(cap_text, "footer", footer)
    if changed:
        changes.append("Updated docs/CAPABILITIES.md onboarding footer")
        if apply:
            CAPABILITIES_DOC.write_text(new_cap, encoding="utf-8")
        changed_any = changed_any or changed

    return changes, changed_any


def ensure_start_here_is_canonical() -> None:
    text = read_text(START_HERE)
    if "docs/GETTING_STARTED.md" in text.split("## For maintainers", 1)[0]:
        if re.search(r"primary consultant onboarding.*GETTING_STARTED", text, re.I):
            raise OnboardingSyncError(
                "START_HERE.md must remain the canonical onboarding entry point"
            )
    if "<!-- %s:start:examples -->" % MARKER_PREFIX not in text:
        raise OnboardingSyncError("START_HERE.md is missing onboarding sync markers")


def run_sync(*, apply: bool, check_only: bool) -> int:
    records = scan_skills()
    impl_index = parse_catalogue_implementation_ids()
    errors = validate_skills(records, impl_index)
    if errors:
        for err in errors:
            print("Error: %s" % err, file=sys.stderr)
        return 1

    ensure_start_here_is_canonical()
    previous = load_sync_state()
    skill_changes = detect_skill_changes(records, previous)
    synced_at = utc_now_iso()
    doc_changes, docs_changed = sync_documents(records, synced_at, apply=apply and not check_only)
    slide_messages, slide_changed, items_hash, slide_items, slide_state_refresh = sync_capability_slide(
        records,
        previous,
        apply=apply and not check_only,
        skill_changes=skill_changes,
    )
    backup_messages, backup_changed, backup_hash, backup_state_refresh = sync_backup_capability_slides(
        apply=apply and not check_only
    )
    all_changes = skill_changes + doc_changes + slide_messages + backup_messages

    capability_slide_state = None
    if (slide_changed or slide_state_refresh) and apply and not check_only:
        capability_slide_state = {
            "items_hash": items_hash,
            "slide_keys": [i["slide_key"] for i in slide_items],
            "sources_fingerprint": fingerprint_capability_sources(),
            "deck_version": ONBOARDING_DECK_VERSION,
            "item_count": len(slide_items),
        }

    backup_capability_slide_state = None
    if (backup_changed or backup_state_refresh) and apply and not check_only:
        backup_capability_slide_state = {
            "payload_hash": backup_hash,
            "deck_version": ONBOARDING_DECK_VERSION,
            "capability_count": len(parse_catalogue_capabilities()),
        }

    if check_only:
        needs_update = bool(skill_changes or doc_changes or slide_changed or backup_changed)
        if needs_update:
            print("CHECK: changes needed")
            for msg in all_changes:
                print(" - %s" % msg)
            return 1
        print("CHECK: onboarding is up to date")
        if slide_messages:
            print(slide_messages[0])
        return 0

    if apply:
        output_changed = bool(skill_changes or doc_changes or slide_changed or backup_changed)
        metadata_refresh = bool(slide_state_refresh or backup_state_refresh)
        if not output_changed and not metadata_refresh:
            print("Onboarding sync: no changes needed")
            if slide_messages:
                print(slide_messages[0])
            if backup_messages:
                print(backup_messages[0])
            return 0
        save_sync_state(
            records,
            synced_at,
            capability_slide=capability_slide_state,
            backup_capability_slide=backup_capability_slide_state,
        )

    print("Onboarding sync report")
    if not all_changes:
        print("- No changes needed")
        return 0
    for msg in all_changes:
        print("- %s" % msg)
    if not apply:
        print("(dry run — no files written)")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Synchronize consultant onboarding from skill metadata.")
    parser.add_argument("--check", action="store_true", help="Exit non-zero if sync would change files.")
    parser.add_argument("--dry-run", action="store_true", help="Report changes without writing files.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return run_sync(apply=not args.dry_run, check_only=args.check)
    except OnboardingSyncError as exc:
        print("Error: %s" % exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
