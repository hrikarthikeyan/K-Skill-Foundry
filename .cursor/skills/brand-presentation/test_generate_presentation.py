#!/usr/bin/env python3
"""Focused tests for generate_presentation.py's readiness gate (stdlib only).

Run: python3 .cursor/skills/brand-presentation/test_generate_presentation.py

These test generate_presentation.py's OWN control flow -- does it correctly
refuse to invoke the renderer when readiness fails, and does it correctly
proceed when readiness passes -- not whether project_start.py or
preflight.py's own checks are individually correct (each has its own
self-test for that). check_readiness() is monkeypatched to canned results so
these tests never depend on this machine's actual Brand Presentation state
(currently quarantined, see ADR-0008) and never invoke a real subprocess.
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
MODULE_PATH = SKILL_DIR / "generate_presentation.py"


def load_module():
    spec = importlib.util.spec_from_file_location("generate_presentation", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _fake_readiness(ok):
    def _inner():
        return ok, "fake project-start output", "fake preflight output"
    return _inner


def _spy_subprocess_run(calls, returncode=0):
    def _run(cmd, *args, **kwargs):
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, returncode)
    return _run


def test_project_start_blocked_renderer_not_called():
    gp = load_module()
    gp.check_readiness = _fake_readiness(False)
    calls = []
    gp.subprocess.run = _spy_subprocess_run(calls)
    with tempfile.TemporaryDirectory() as tmp:
        deck_json = Path(tmp) / "deck.json"
        deck_json.write_text("{}", encoding="utf-8")
        rc = gp.cmd_generate(str(deck_json), str(Path(tmp) / "out" / "deck.pptx"), None, None, False, False)
    assert rc != 0, "expected non-zero exit when readiness is blocked"
    assert not calls, "renderer must not be invoked when readiness is blocked"


def test_preflight_fails_renderer_not_called():
    """Same as above via the other half of the AND: project_start passes,
    preflight fails -- check_readiness() itself already ANDs both, so from
    cmd_generate's perspective this is identical to test 1 (ready=False);
    this test documents that case explicitly rather than assuming it."""
    gp = load_module()
    gp.check_readiness = lambda: (False, "fake project-start PASS output", "fake preflight FAIL output")
    calls = []
    gp.subprocess.run = _spy_subprocess_run(calls)
    with tempfile.TemporaryDirectory() as tmp:
        deck_json = Path(tmp) / "deck.json"
        deck_json.write_text("{}", encoding="utf-8")
        rc = gp.cmd_generate(str(deck_json), str(Path(tmp) / "out" / "deck.pptx"), None, None, False, False)
    assert rc != 0, "expected non-zero exit when preflight half of readiness fails"
    assert not calls, "renderer must not be invoked when preflight fails"


def test_both_gates_pass_renderer_can_run():
    gp = load_module()
    gp.check_readiness = _fake_readiness(True)
    calls = []
    gp.subprocess.run = _spy_subprocess_run(calls, returncode=0)
    with tempfile.TemporaryDirectory() as tmp:
        deck_json = Path(tmp) / "deck.json"
        deck_json.write_text("{}", encoding="utf-8")
        out_pptx = Path(tmp) / "out" / "deck.pptx"
        rc = gp.cmd_generate(str(deck_json), str(out_pptx), None, None, False, False)
    assert rc == 0, "expected success when both readiness gates pass and the renderer succeeds"
    assert calls, "renderer should have been invoked when readiness passes"
    assert any("render_deck.py" in str(part) for part in calls[0]), calls


def test_blocked_generation_creates_no_output_directory():
    gp = load_module()
    gp.check_readiness = _fake_readiness(False)
    calls = []
    gp.subprocess.run = _spy_subprocess_run(calls)
    with tempfile.TemporaryDirectory() as tmp:
        deck_json = Path(tmp) / "deck.json"
        deck_json.write_text("{}", encoding="utf-8")
        out_dir = Path(tmp) / "not-yet-created"
        gp.cmd_generate(str(deck_json), str(out_dir / "deck.pptx"), None, None, False, False)
        assert not out_dir.exists(), "blocked generation must not create the output directory"


def test_explicit_qa_with_unavailable_tooling_is_non_zero():
    gp = load_module()
    gp.shutil.which = lambda name: None  # simulate soffice/pdftoppm both unavailable
    with tempfile.TemporaryDirectory() as tmp:
        pptx_path = Path(tmp) / "deck.pptx"
        pptx_path.write_text("not a real pptx", encoding="utf-8")
        rc = gp.cmd_qa(str(pptx_path))
    assert rc != 0, "explicit QA must fail closed (non-zero), not silently return success, when tooling is missing"


def test_successful_mocked_readiness_path_still_works():
    """Same scenario as 'both gates pass', re-asserted with --qa requested
    end to end, confirming the mocked renderer path and QA wiring both still
    return success without any real installation/execution."""
    gp = load_module()
    gp.check_readiness = _fake_readiness(True)
    render_calls = []
    gp.subprocess.run = _spy_subprocess_run(render_calls, returncode=0)
    gp.shutil.which = lambda name: None  # QA tooling unavailable -> cmd_qa should still be reached and fail closed
    with tempfile.TemporaryDirectory() as tmp:
        deck_json = Path(tmp) / "deck.json"
        deck_json.write_text("{}", encoding="utf-8")
        out_pptx = Path(tmp) / "out" / "deck.pptx"
        rc = gp.cmd_generate(str(deck_json), str(out_pptx), None, None, True, False)
    assert render_calls, "renderer should have run before QA was attempted"
    assert rc != 0, "requested QA with unavailable tooling must not report overall success"


def main() -> int:
    tests = [
        test_project_start_blocked_renderer_not_called,
        test_preflight_fails_renderer_not_called,
        test_both_gates_pass_renderer_can_run,
        test_blocked_generation_creates_no_output_directory,
        test_explicit_qa_with_unavailable_tooling_is_non_zero,
        test_successful_mocked_readiness_path_still_works,
    ]
    failed = 0
    for test in tests:
        name = test.__name__
        try:
            test()
            print("PASS %s" % name)
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print("FAIL %s: %s" % (name, exc))
    print("\nOverall: %s" % ("PASS" if not failed else "FAIL"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
