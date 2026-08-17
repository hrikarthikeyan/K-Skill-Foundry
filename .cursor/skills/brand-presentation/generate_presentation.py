#!/usr/bin/env python3
"""brand-presentation skill -- thin generation wrapper.

Invokes the existing, unmodified upstream BrandPresentationAgent_01
assembly step (scripts/render_deck.py) and its existing portable QA render
path (soffice + pdftoppm). Never reimplements narrative, design, rendering,
branding, or QA logic. If the managed environment is not ready, prints
RUNTIME SETUP REQUIRED and the exact commands to run -- it never installs
or executes anything on its own.
"""

import argparse
import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
REPO_ROOT = SKILL_DIR.parents[2]  # .cursor/skills/brand-presentation -> repo root

SOURCE_CHECKOUT = Path.home() / ".ai-native-lc" / "managed-sources" / "brand-presentation-agent"
ENV_DIR = Path.home() / ".ai-native-lc" / "managed-envs" / "brand-presentation-agent-5ed17a3b"

DIRECT_DEPENDENCIES = [
    ("python-pptx", "1.0.2"),
    ("matplotlib", "3.11.0"),
    ("numpy", "2.5.0"),
    ("Pillow", "12.2.0"),
    ("svglib", "2.0.2"),
    ("reportlab", "5.0.0"),
    ("pymupdf", "1.28.0"),
]


def env_python():
    subdir = "Scripts" if platform.system() == "Windows" else "bin"
    exe = "python.exe" if platform.system() == "Windows" else "python3"
    return ENV_DIR / subdir / exe


def _run_readiness_subprocess(cmd, **kwargs):
    """Run a read-only checker subprocess. Returns (ok, combined_output)."""
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, **kwargs)
    except OSError as exc:
        return False, str(exc)
    return result.returncode == 0, (result.stdout or "") + (result.stderr or "")


def check_readiness():
    """The real readiness gate for generation: the shared Project Start Gate
    (read-only --verify against this skill's own prerequisites.json) AND the
    source preflight (read-only, verifies the managed checkout against
    source-lock.json) must both pass. An existing Python executable at
    ENV_DIR proves nothing on its own -- the environment can exist and still
    be quarantined (see ADR-0008) or have a stale/incomplete install.

    Reuses both checkers as subprocesses rather than duplicating their
    validation logic here. Installs, fetches, or repairs nothing."""
    project_start_ok, project_start_output = _run_readiness_subprocess(
        [
            sys.executable,
            str(REPO_ROOT / "scripts" / "project_start.py"),
            "--verify",
            "--manifest",
            str(SKILL_DIR / "prerequisites.json"),
        ]
    )
    preflight_ok, preflight_output = _run_readiness_subprocess(
        [sys.executable, str(SKILL_DIR / "preflight.py")]
    )
    return project_start_ok and preflight_ok, project_start_output, preflight_output


def _governed_source_commit():
    """Read the pinned commit from the governed source-lock file -- the same
    authority preflight.py checks against -- rather than trusting a constant
    embedded in this wrapper as proof of integrity."""
    try:
        lock = json.loads((SKILL_DIR / "source-lock.json").read_text(encoding="utf-8"))
        return lock.get("source_commit", "unknown")
    except (OSError, json.JSONDecodeError):
        return "unknown"


def print_readiness_detail(project_start_output, preflight_output):
    print("Project Start Gate (--verify):")
    print(project_start_output.strip() or "(no output)")
    print()
    print("Source preflight:")
    print(preflight_output.strip() or "(no output)")
    print()


def print_setup_required():
    print("RUNTIME SETUP REQUIRED")
    print()
    print("Run the setup checker, then (only once the approval blocker below")
    print("is actually resolved) the installer:")
    print("  sh %s" % (SKILL_DIR / "setup.sh"))
    print("  sh %s --install --approve-install" % (SKILL_DIR / "setup.sh"))
    print()
    print("Requirements:")
    print("  Python: >=3.13,<3.15 (use 3.13 for the full pinned stack on Windows/macOS until pymupdf cp314 wheels exist)")
    print("  Isolated environment: %s" % ENV_DIR)
    print("  Requirements file (upstream, unmodified): %s" % (SOURCE_CHECKOUT / "requirements.txt"))
    print("  Exact direct dependencies:")
    for name, version in DIRECT_DEPENDENCIES:
        print("    %s==%s" % (name, version))
    print()
    print("Verification commands (once installed):")
    print("  %s -m pip list" % env_python())
    print("  %s -c \"import pptx, matplotlib, numpy, PIL, svglib, reportlab, fitz\"" % env_python())
    print()
    print("Remaining approval blocker:")
    print("  pymupdf (AGPL-3.0/commercial) and svglib (LGPL-3.0-or-later) require")
    print("  a documented Autodesk Legal/licensing disposition before installation.")
    print("  A verbal internal-use statement exists (an all-hands mention that")
    print("  teams could use this internally) but is recorded only as informal")
    print("  context here, not a formal Autodesk Legal disposition. See")
    print("  .cursor/skills/brand-presentation/LICENSE_AND_PYTHON_DECISION.md")


def cmd_check():
    ready, project_start_output, preflight_output = check_readiness()
    if ready:
        print("READY: %s" % env_python())
        return 0
    print("NOT READY")
    print()
    print_readiness_detail(project_start_output, preflight_output)
    print_setup_required()
    return 2


def cmd_generate(deck_json, out_pptx, project_output, brand_json, run_qa, deck_quality_audit):
    ready, project_start_output, preflight_output = check_readiness()
    if not ready:
        print("NOT READY -- generation blocked")
        print()
        print_readiness_detail(project_start_output, preflight_output)
        print_setup_required()
        return 2

    deck_path = Path(deck_json).expanduser().resolve()
    if deck_quality_audit:
        scripts_dir = REPO_ROOT / "scripts"
        if str(scripts_dir) not in sys.path:
            sys.path.insert(0, str(scripts_dir))
        try:
            from deck_quality import deck_requires_skillfoundry_audit, require_deck_quality

            import json

            deck = json.loads(deck_path.read_text(encoding="utf-8"))
            if deck_requires_skillfoundry_audit(deck, deck_path):
                require_deck_quality(deck_path)
                print("[PASS] SkillFoundry deck quality audit")
        except Exception as exc:
            print("[FAIL] Deck quality audit: %s" % exc, file=sys.stderr)
            return 1

    if project_output:
        scripts_dir = REPO_ROOT / "scripts"
        if str(scripts_dir) not in sys.path:
            sys.path.insert(0, str(scripts_dir))
        try:
            from artifact_output import ArtifactOutputError, resolve_artifact_path

            out_path = resolve_artifact_path("presentation", project_output)
        except ArtifactOutputError as exc:
            print("Error: %s" % exc, file=sys.stderr)
            return 2
    else:
        out_path = Path(out_pptx).expanduser().resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
    render_script = SOURCE_CHECKOUT / "scripts" / "render_deck.py"

    cmd = [str(env_python()), str(render_script), str(Path(deck_json).resolve()), "-o", str(out_path)]
    if brand_json:
        cmd += ["--brand", str(Path(brand_json).resolve())]

    print("Running: %s" % " ".join(cmd))
    result = subprocess.run(cmd, cwd=str(SOURCE_CHECKOUT))
    if result.returncode != 0:
        print("[FAIL] render_deck.py exited with %s" % result.returncode)
        return 1

    print("[DONE] Generated %s" % out_path)
    print("Pinned source commit: %s" % _governed_source_commit())
    if run_qa:
        return cmd_qa(str(out_path))
    return 0


def cmd_qa(pptx_path):
    pptx_path = Path(pptx_path).expanduser().resolve()
    soffice = shutil.which("soffice")
    pdftoppm = shutil.which("pdftoppm")
    if not soffice or not pdftoppm:
        print("[BLOCKED] QA requires soffice (LibreOffice) and pdftoppm (Poppler) on PATH; not found.")
        return 2

    out_dir = pptx_path.parent
    try:
        subprocess.run(
            [soffice, "--headless", "--convert-to", "pdf", "--outdir", str(out_dir), str(pptx_path)],
            check=True,
        )
        pdf_path = out_dir / (pptx_path.stem + ".pdf")
        prefix = out_dir / (pptx_path.stem + "-qa-slide")
        subprocess.run([pdftoppm, "-jpeg", "-r", "150", str(pdf_path), str(prefix)], check=True)
    except subprocess.CalledProcessError as exc:
        print("[BLOCKED] QA render failed: %s" % exc)
        return 1
    print("[DONE] QA render written next to %s" % pptx_path)
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Thin wrapper: invokes the existing upstream BrandPresentationAgent_01 "
        "render_deck.py and its existing portable QA render path. Never reimplements "
        "narrative, design, rendering, branding, or QA logic."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("check", help="Print whether the managed environment is ready.")

    gen = sub.add_parser("generate", help="Render an existing deck.json to .pptx via the upstream renderer.")
    gen.add_argument("deck_json", help="path to a design-contract deck.json (produced by the upstream Narrative+Design passes)")
    out_group = gen.add_mutually_exclusive_group(required=True)
    out_group.add_argument("-o", "--out", help="explicit output .pptx path")
    out_group.add_argument(
        "--project-output",
        metavar="FILENAME",
        help="write to active project's Deliverables/Presentations/ (see skill-foundry-central/contracts/ARTIFACT_OUTPUT.md)",
    )
    gen.add_argument("--brand", help="path to brand.json (defaults to upstream's own)")
    gen.add_argument(
        "--deck-quality-audit",
        action="store_true",
        default=True,
        help="run SkillFoundry deck quality audit before render (default: on; "
        "applies to onboarding decks and decks with quality_profile=skillfoundry)",
    )
    gen.add_argument(
        "--no-deck-quality-audit",
        action="store_false",
        dest="deck_quality_audit",
        help="skip the pre-render deck quality audit",
    )
    gen.add_argument("--qa", action="store_true", help="also run the upstream portable QA render path")

    qa = sub.add_parser("qa", help="Run the upstream portable QA render path on an existing .pptx.")
    qa.add_argument("pptx", help="path to a rendered .pptx")

    args = parser.parse_args(argv)

    if args.command == "check":
        return cmd_check()
    if args.command == "qa":
        return cmd_qa(args.pptx)
    return cmd_generate(
        args.deck_json,
        args.out,
        args.project_output,
        args.brand,
        args.qa,
        args.deck_quality_audit,
    )


if __name__ == "__main__":
    sys.exit(main())
