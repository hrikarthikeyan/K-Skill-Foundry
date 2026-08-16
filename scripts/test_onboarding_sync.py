#!/usr/bin/env python3
"""Onboarding synchronization tests (stdlib only).

Run: python3 scripts/test_onboarding_sync.py
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SYNC_SCRIPT = ROOT / "scripts/onboarding_sync.py"
START_HERE = ROOT / "START_HERE.md"
CAPABILITIES = ROOT / "docs/CAPABILITIES.md"
SYNC_STATE = ROOT / "skill-foundry-central/onboarding/sync-state.json"


def load_sync_module():
    spec = importlib.util.spec_from_file_location("onboarding_sync", SYNC_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_every_advertised_capability_maps_to_skill():
    mod = load_sync_module()
    records = mod.scan_skills()
    impl_index = mod.parse_catalogue_implementation_ids()
    errors = mod.validate_skills(records, impl_index)
    assert not errors, "validation errors: %s" % "; ".join(errors)


def test_removed_skills_cannot_remain_advertised():
    mod = load_sync_module()
    records = mod.scan_skills()
    live_skill_ids = {r.skill_id for r in records}
    for record in records:
        if record.visibility != "user-facing" or not record.include_in_capability_discovery:
            continue
        for impl_id in record.catalogue_implementation_ids:
            impl = mod.parse_catalogue_implementation_ids()[impl_id]
            source = str(impl.get("source", ""))
            if source.startswith(".cursor/skills/"):
                skill_name = source.split("/")[2]
                assert skill_name in live_skill_ids, "stale advertisement for %s" % skill_name


def test_user_facing_skill_triggers_onboarding_review():
    mod = load_sync_module()
    records = mod.scan_skills()
    previous = {"skills": {}}
    messages = mod.detect_skill_changes(records, previous)
    assert any("user-facing" in msg.lower() for msg in messages), messages


def test_internal_skill_does_not_rewrite_onboarding():
    mod = load_sync_module()
    with tempfile.TemporaryDirectory() as tmp:
        skills_dir = Path(tmp) / "skills"
        skill_dir = skills_dir / "internal-helper"
        skill_dir.mkdir(parents=True)
        (skill_dir / "onboarding.yaml").write_text(
            "\n".join(
                [
                    "schema_version: 1",
                    "visibility: internal",
                    "friendly_name: Internal helper",
                    "outcome: Maintainer-only utilities.",
                    "include_in_onboarding: false",
                    "include_in_capability_discovery: false",
                ]
            )
            + "\n",
            encoding="utf-8",
        )
        (skill_dir / "SKILL.md").write_text("# Internal\n", encoding="utf-8")
        original_skills = mod.SKILLS_DIR
        mod.SKILLS_DIR = skills_dir
        try:
            records = mod.scan_skills()
            internal = next(r for r in records if r.skill_id == "internal-helper")
            examples = mod.render_examples_block(records)
            assert internal.visibility == "internal"
            assert "Internal helper" not in examples
            messages = mod.detect_skill_changes(records, {"skills": {}})
            assert any("onboarding impact: none" in msg.lower() for msg in messages)
        finally:
            mod.SKILLS_DIR = original_skills


def test_repeated_sync_is_idempotent():
    mod = load_sync_module()
    state_backup = SYNC_STATE.read_text(encoding="utf-8") if SYNC_STATE.is_file() else None
    start_backup = START_HERE.read_text(encoding="utf-8")
    cap_backup = CAPABILITIES.read_text(encoding="utf-8")
    try:
        assert mod.run_sync(apply=True, check_only=False) == 0
        first_start = START_HERE.read_text(encoding="utf-8")
        first_cap = CAPABILITIES.read_text(encoding="utf-8")
        assert mod.run_sync(apply=True, check_only=False) == 0
        assert START_HERE.read_text(encoding="utf-8") == first_start
        assert CAPABILITIES.read_text(encoding="utf-8") == first_cap
        assert mod.run_sync(apply=True, check_only=True) == 0
    finally:
        START_HERE.write_text(start_backup, encoding="utf-8")
        CAPABILITIES.write_text(cap_backup, encoding="utf-8")
        if state_backup is None:
            if SYNC_STATE.is_file():
                SYNC_STATE.unlink()
        else:
            SYNC_STATE.write_text(state_backup, encoding="utf-8")


def test_start_here_is_canonical_entry_point():
    text = START_HERE.read_text(encoding="utf-8")
    assert "skillfoundry-onboarding-sync:start:examples" in text
    assert "canonical consultant onboarding entry point" in text.lower()
    before_maintainers = text.split("## For maintainers", 1)[0].lower()
    assert "primary consultant onboarding" not in before_maintainers
    assert "start here:" not in before_maintainers or "start here —" in before_maintainers
    getting_started = (ROOT / "docs/GETTING_STARTED.md").read_text(encoding="utf-8")
    assert "START_HERE.md" in getting_started


def test_start_here_examples_use_capability_categories():
    text = START_HERE.read_text(encoding="utf-8")
    start = text.split("<!-- skillfoundry-onboarding-sync:start:examples -->", 1)[1]
    end = start.split("<!-- skillfoundry-onboarding-sync:end:examples -->", 1)[0]
    assert "Research & Discovery" in end
    assert "Deliverable Creation" in end
    assert "Lead Consultant advisory work" not in end
    assert "Autodesk-branded presentations" not in end or "Deliverable Creation" in end


def test_capability_slide_items_map_to_usable_capabilities():
    mod = load_sync_module()
    items = mod.resolve_capability_slide_items()
    assert len(items) >= 14
    for item in items:
        assert item.get("outcome")
        assert item.get("example")
        assert item.get("availability") in mod.USABLE_AVAILABILITY
        cap = mod.capability_index()[item["capability_id"]]
        assert cap["id"] == item["capability_id"]


def test_every_advertised_slide_capability_is_real():
    mod = load_sync_module()
    items = mod.resolve_capability_slide_items()
    index = mod.capability_index()
    for item in items:
        assert item["capability_id"] in index
        assert index[item["capability_id"]].get("availability") in mod.USABLE_AVAILABILITY


def test_removed_capability_fails_slide_validation():
    mod = load_sync_module()
    manifest = mod.parse_capability_slide_manifest()
    bad = list(manifest) + [
        {
            "capability_id": "pdf-creation",
            "outcome": "Create PDF",
            "example": "Export this as PDF.",
            "group": "Deliverables",
        }
    ]
    try:
        mod.resolve_capability_slide_items(bad)
        raise AssertionError("expected validation failure for planned capability")
    except mod.OnboardingSyncError as exc:
        assert "pdf-creation" in str(exc) or "unavailable" in str(exc).lower()


def test_user_facing_capability_change_triggers_slide_review_message():
    mod = load_sync_module()
    items = mod.resolve_capability_slide_items()
    previous = {"capability_slide": {"items_hash": "stale", "slide_keys": []}}
    status, messages = mod.compare_capability_slide_state(items, previous)
    assert status == "update required"
    assert messages


def test_internal_skill_change_does_not_change_capability_slide_hash():
    mod = load_sync_module()
    before = mod.hash_capability_slide_items(mod.resolve_capability_slide_items())
    with tempfile.TemporaryDirectory() as tmp:
        skills_dir = Path(tmp) / "skills"
        skill_dir = skills_dir / "internal-helper"
        skill_dir.mkdir(parents=True)
        (skill_dir / "onboarding.yaml").write_text(
            "\n".join(
                [
                    "schema_version: 1",
                    "visibility: internal",
                    "friendly_name: Internal helper",
                    "outcome: Maintainer-only utilities.",
                    "include_in_onboarding: false",
                    "include_in_capability_discovery: false",
                ]
            )
            + "\n",
            encoding="utf-8",
        )
        (skill_dir / "SKILL.md").write_text("# Internal\n", encoding="utf-8")
        original_skills = mod.SKILLS_DIR
        mod.SKILLS_DIR = skills_dir
        try:
            records = mod.scan_skills()
            messages = mod.detect_skill_changes(records, {"skills": {}})
            after = mod.hash_capability_slide_items(mod.resolve_capability_slide_items())
        finally:
            mod.SKILLS_DIR = original_skills
    assert before == after
    assert any("onboarding impact: none" in msg.lower() for msg in messages)


def test_repeated_sync_does_not_regenerate_capability_slide_unnecessarily():
    mod = load_sync_module()
    deck_path = mod.DECK_ONBOARDING
    deck_backup = deck_path.read_text(encoding="utf-8")
    state_backup = SYNC_STATE.read_text(encoding="utf-8") if SYNC_STATE.is_file() else None
    items_backup = (
        mod.CAPABILITY_SLIDE_ITEMS.read_text(encoding="utf-8")
        if mod.CAPABILITY_SLIDE_ITEMS.is_file()
        else None
    )
    try:
        assert mod.run_sync(apply=True, check_only=False) == 0
        first_deck = deck_path.read_text(encoding="utf-8")
        assert mod.run_sync(apply=True, check_only=False) == 0
        second_deck = deck_path.read_text(encoding="utf-8")
        assert first_deck == second_deck
        assert mod.run_sync(apply=True, check_only=True) == 0
    finally:
        deck_path.write_text(deck_backup, encoding="utf-8")
        if state_backup is None:
            if SYNC_STATE.is_file():
                SYNC_STATE.unlink()
        else:
            SYNC_STATE.write_text(state_backup, encoding="utf-8")
        if items_backup is None:
            if mod.CAPABILITY_SLIDE_ITEMS.is_file():
                mod.CAPABILITY_SLIDE_ITEMS.unlink()
        else:
            mod.CAPABILITY_SLIDE_ITEMS.write_text(items_backup, encoding="utf-8")


def test_capability_slide_status_report():
    mod = load_sync_module()
    items = mod.resolve_capability_slide_items()
    status, _ = mod.compare_capability_slide_state(items, {"capability_slide": {}})
    assert status == "update required"
    status_current, _ = mod.compare_capability_slide_state(
        items,
        {
            "capability_slide": {
                "items_hash": mod.hash_capability_slide_items(items),
                "slide_keys": [i["slide_key"] for i in items],
            }
        },
    )
    assert status_current == "current"


def test_deck_chrome_spec_is_present():
    mod = load_sync_module()
    spec = mod.load_deck_chrome_spec()
    assert spec["chrome"]["footer"]["x"] == 0.18
    assert spec["chrome"]["footer"]["y"] == 7.13
    assert spec["chrome"]["page_number"]["x"] == 12.0
    assert spec["chrome"]["page_number"]["y"] == 7.13
    assert spec["title_slide_layout"]["main_title"]["y"] == 1.782
    assert spec["title_slide_layout"]["main_title"]["h"] == 0.547
    assert spec["title_slide_layout"]["subtitle"]["y"] == 2.507
    assert spec["title_slide_layout"]["author_line"]["y"] == 3.522
    lock = spec["title_slide_lock"]
    assert lock["pictures"][1]["y"] == 3.353
    assert lock["pictures"][1]["h"] == 4.147
    assert spec["layout_rules"]["prefer_multiple_slides_over_crowding"] is True
    assert spec["layout_rules"]["max_capability_table_rows_per_slide"] == 5
    assert "Never use light colors" in spec["contrast"]["rule"]
    assert "No text may overlap" in spec["layout_rules"]["no_text_overlap_rule"]


def test_deck_overlap_audit_detects_colliding_text():
    mod = load_sync_module()
    deck = {
        "slides": [
            {
                "_id": "overlap-test",
                "bg": "$black",
                "elements": [
                    {
                        "type": "text",
                        "x": 0.6,
                        "y": 1.0,
                        "w": 12.0,
                        "h": 1.0,
                        "paras": [{"runs": [{"t": "Line one"}]}],
                    },
                    {
                        "type": "text",
                        "x": 0.6,
                        "y": 1.5,
                        "w": 12.0,
                        "h": 1.0,
                        "paras": [{"runs": [{"t": "Line two"}]}],
                    },
                    mod._deck_footer_element("footer", dark=True),
                    mod._deck_page_element(1, dark=True),
                ],
            }
        ]
    }
    issues = mod.audit_deck_text_overlap(deck)
    assert any("text overlaps text" in issue for issue in issues)


def test_capability_table_cells_use_vertical_center_anchor():
    mod = load_sync_module()
    slides = mod.build_capability_slide_objects(mod.resolve_capability_slide_items())
    required = mod.load_deck_chrome_spec()["table_layout"]["cell_text_anchor"]
    for slide in slides:
        for element in slide.get("elements", []):
            if element.get("type") != "text":
                continue
            if element.get("y", 0) < mod.CAPABILITY_TABLE_TOP - 0.01:
                continue
            assert element.get("anchor") == required


def test_consulting_capability_group_splits_across_slides():
    mod = load_sync_module()
    items = [i for i in mod.resolve_capability_slide_items() if i["group"] == "Consulting & analysis"]
    slides = mod.build_capability_slide_objects(items)
    assert len(slides) == 2
    first_title = slides[0]["elements"][0]["paras"][0]["runs"][0]["t"]
    second_title = slides[1]["elements"][0]["paras"][0]["runs"][0]["t"]
    assert "(1 of 2)" in first_title
    assert "(2 of 2)" in second_title


def test_capability_table_respects_footer_clearance():
    mod = load_sync_module()
    items = mod.resolve_capability_slide_items()
    consulting = next(i for i in items if i["group"] == "Consulting & analysis")
    group_items = [i for i in items if i["group"] == consulting["group"]]
    slides = mod.build_capability_slide_objects(group_items)
    spec = mod.load_deck_chrome_spec()
    content_max = mod._content_bottom_limit(spec)
    for slide in slides:
        for element in slide.get("elements", []):
            bounds = mod._element_bounds(element)
            if bounds is None or mod._is_chrome_element(element):
                continue
            _, y_pos, _, height = bounds
            assert y_pos + height <= content_max + 0.001


def test_capability_slides_avoid_low_contrast_fills():
    mod = load_sync_module()
    forbidden = frozenset(mod.load_deck_chrome_spec()["contrast"]["forbidden_row_fills_on_bone"])
    slides = mod.build_capability_slide_objects(mod.resolve_capability_slide_items())
    for slide in slides:
        for element in slide.get("elements", []):
            assert element.get("fill") not in forbidden


def test_deck_quality_script_passes_onboarding_deck():
    mod = load_sync_module()
    import subprocess

    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts/deck_quality.py"), "--require"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr or result.stdout


def test_dark_panel_text_is_readable_on_my_work_slide():
    mod = load_sync_module()
    deck = json.loads(mod.read_text(mod.DECK_ONBOARDING))
    mod.apply_deck_visual_standards(deck)
    mod.update_deck_footers(deck)
    mod.require_deck_contrast_audit(deck)
    slide = next(s for s in deck["slides"] if s.get("_id") == "s05 my work")
    panel = next(
        e for e in slide["elements"] if e.get("fill") == "$black" and e.get("type") == "roundrect"
    )
    assert panel["paras"][1]["color"] == "$white"


def test_catalogue_capabilities_include_descriptions():
    mod = load_sync_module()
    caps = mod.parse_catalogue_capabilities()
    assert len(caps) >= 40
    described = [cap for cap in caps if cap.get("description")]
    assert len(described) == len(caps)


def test_backup_capability_slides_cover_full_catalogue():
    mod = load_sync_module()
    caps = mod.parse_catalogue_capabilities()
    slides = mod.build_backup_capability_slide_objects(caps)
    assert slides[0]["_id"] == mod.BACKUP_INTRO_SLIDE_ID
    detail_slides = [slide for slide in slides if slide["_id"] != mod.BACKUP_INTRO_SLIDE_ID]
    listed_ids: set[str] = set()
    for slide in detail_slides:
        for element in slide.get("elements", []):
            if element.get("type") != "text":
                continue
            y_pos = element.get("y")
            if y_pos is None or float(y_pos) < mod.BACKUP_TABLE_TOP - 0.01:
                continue
            text = ""
            for para in element.get("paras", []):
                for run in para.get("runs", []):
                    text += run.get("t", "")
            for cap in caps:
                label = mod._backup_capability_display_name(cap)
                if text == label:
                    listed_ids.add(cap["id"])
    assert listed_ids == {cap["id"] for cap in caps}


def test_backup_slides_are_appended_after_close_slide():
    mod = load_sync_module()
    deck = json.loads(mod.read_text(mod.DECK_ONBOARDING))
    mod.apply_deck_visual_standards(deck)
    slide_ids = [slide.get("_id") for slide in deck["slides"]]
    close_index = slide_ids.index(mod.CLOSE_SLIDE_ID)
    backup_indexes = [
        index
        for index, slide_id in enumerate(slide_ids)
        if mod._is_backup_appendix_slide(str(slide_id))
    ]
    assert backup_indexes
    assert min(backup_indexes) == close_index + 1
    assert slide_ids[close_index + 1] == mod.BACKUP_SECTION_DIVIDER_SLIDE_ID


def test_backup_section_spec_documents_owner_layout():
    spec = json.loads(
        (ROOT / "skill-foundry-central/onboarding/ppt/deck-chrome-spec.json").read_text(encoding="utf-8")
    )
    backup = spec["backup_section"]
    assert backup["divider_slide_no"] == 20
    assert backup["hide_appendix_in_slideshow"] is True
    assert "20" in spec["author_approved_slides"]


def test_title_slide_lock_validates_approved_deck():
    enhancer = ROOT / "scripts/enhance_onboarding_pptx.py"
    spec = importlib.util.spec_from_file_location("enhance_onboarding_pptx", enhancer)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    approved = ROOT / "SkillFoundry-Onboarding-v1.21.pptx"
    assert approved.is_file(), "Approved onboarding deck missing: %s" % approved
    issues = module.validate_title_slide_lock(approved)
    assert not issues, "title slide lock issues: %s" % "; ".join(issues)


def main() -> int:
    tests = [
        test_every_advertised_capability_maps_to_skill,
        test_removed_skills_cannot_remain_advertised,
        test_user_facing_skill_triggers_onboarding_review,
        test_internal_skill_does_not_rewrite_onboarding,
        test_repeated_sync_is_idempotent,
        test_start_here_is_canonical_entry_point,
        test_start_here_examples_use_capability_categories,
        test_capability_slide_items_map_to_usable_capabilities,
        test_every_advertised_slide_capability_is_real,
        test_removed_capability_fails_slide_validation,
        test_user_facing_capability_change_triggers_slide_review_message,
        test_internal_skill_change_does_not_change_capability_slide_hash,
        test_repeated_sync_does_not_regenerate_capability_slide_unnecessarily,
        test_capability_slide_status_report,
        test_deck_chrome_spec_is_present,
        test_deck_overlap_audit_detects_colliding_text,
        test_consulting_capability_group_splits_across_slides,
        test_capability_table_cells_use_vertical_center_anchor,
        test_capability_table_respects_footer_clearance,
        test_capability_slides_avoid_low_contrast_fills,
        test_deck_quality_script_passes_onboarding_deck,
        test_dark_panel_text_is_readable_on_my_work_slide,
        test_catalogue_capabilities_include_descriptions,
        test_backup_capability_slides_cover_full_catalogue,
        test_backup_slides_are_appended_after_close_slide,
        test_backup_section_spec_documents_owner_layout,
        test_title_slide_lock_validates_approved_deck,
    ]
    failed = 0
    for test in tests:
        name = test.__name__
        try:
            test()
            print("PASS %s" % name)
        except Exception as exc:
            failed += 1
            print("FAIL %s: %s" % (name, exc))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
