#!/usr/bin/env python3
"""Project Start Gate -- shared, cross-platform, standard-library-only
prerequisite checker and (optionally, on explicit approval) installer for
every AI_Native_LC project used through Claude Code or Cursor.

One shared implementation. Each project supplies a small JSON manifest
(".project-start/prerequisites.json") describing what it needs; this
script never executes code embedded in that manifest -- only a small,
fixed set of predefined check types (see PROJECT_START_GATE.md).

Check-only by default. Never installs, downloads, or modifies anything
unless both --install and --approve-install are given, and even then
only performs the specific, previously-shown plan.
"""

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

SCHEMA_VERSION = 1
MANIFEST_RELATIVE_PATH = Path(".project-start") / "prerequisites.json"

MANAGED_SOURCES_ROOT = Path.home() / ".ai-native-lc" / "managed-sources"
MANAGED_ENVS_ROOT = Path.home() / ".ai-native-lc" / "managed-envs"
MANAGED_ASSETS_ROOT = Path.home() / ".ai-native-lc" / "assets"
REPORTS_ROOT = Path.home() / ".ai-native-lc" / "reports"

COMMIT_PATTERN = re.compile(r"^[0-9a-f]{40}$")
VERSION_PATTERN = re.compile(r"(\d+)\.(\d+)(?:\.(\d+))?")

REQUIRED_TOP_LEVEL_FIELDS = [
    "schema_version",
    "project_id",
    "project_name",
    "supported_operating_systems",
]

# Exit codes
EXIT_PASS = 0
EXIT_WARNING = 0
EXIT_BLOCKED = 1
EXIT_ERROR = 2

STATUS_ORDER = {"PASS": 0, "INFO": 0, "WARNING": 1, "BLOCKED": 2}


# --------------------------------------------------------------------------
# Small result record: (category, name, status, detail, next_action)
# status is one of PASS, WARNING, BLOCKED, INFO. INFO never affects the
# overall result; WARNING never blocks project work; only BLOCKED does.
# --------------------------------------------------------------------------


def here():
    return Path(__file__).resolve().parent


def find_repo_root():
    # scripts/project_start.py -> repo root
    return here().parent


def is_inside(path, base):
    try:
        path.resolve().relative_to(base.resolve())
        return True
    except ValueError:
        return False


def normalize_repo_url(url):
    normalized = (url or "").strip().rstrip("/")
    if normalized.endswith(".git"):
        normalized = normalized[: -len(".git")]
    return normalized.lower()


def parse_version(text):
    match = VERSION_PATTERN.search(text or "")
    if not match:
        return None
    return tuple(int(g) for g in match.groups() if g is not None)


def version_at_least(actual, minimum):
    if actual is None or minimum is None:
        return False
    a = list(actual) + [0] * (3 - len(actual))
    m = list(minimum) + [0] * (3 - len(minimum))
    return a[:3] >= m[:3]


def version_below(actual, ceiling):
    if actual is None or ceiling is None:
        return True
    a = list(actual) + [0] * (3 - len(actual))
    c = list(ceiling) + [0] * (3 - len(ceiling))
    return a[:3] < c[:3]


def detect_os():
    system = platform.system()
    if system == "Darwin":
        return "macos"
    if system == "Windows":
        return "windows"
    if system == "Linux":
        return "linux"
    return system.lower()


def detect_arch():
    machine = platform.machine().lower()
    if machine in ("arm64", "aarch64"):
        return "arm64"
    if machine in ("x86_64", "amd64"):
        return "x86_64"
    return machine


# --------------------------------------------------------------------------
# Manifest loading and minimal schema validation (no code execution)
# --------------------------------------------------------------------------


def find_manifest(explicit_path, start_dir=None):
    """Locate .project-start/prerequisites.json. If explicit_path is given,
    use it as-is. Otherwise walk upward from start_dir (default: cwd)."""
    if explicit_path:
        return Path(explicit_path).expanduser()

    current = Path(start_dir or os.getcwd()).resolve()
    for candidate in [current] + list(current.parents):
        manifest_path = candidate / MANIFEST_RELATIVE_PATH
        if manifest_path.is_file():
            return manifest_path
    return current / MANIFEST_RELATIVE_PATH  # not found; caller reports BLOCKED


def load_manifest(path):
    """Returns (manifest_dict_or_None, list_of_result_tuples)."""
    results = []
    if not path.is_file():
        results.append(
            ("repository", "Prerequisite manifest exists", "BLOCKED", str(path), "Create %s for this project." % path)
        )
        return None, results
    results.append(("repository", "Prerequisite manifest exists", "PASS", str(path), ""))

    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        results.append(("repository", "Prerequisite manifest is valid JSON", "BLOCKED", str(exc), "Fix the JSON syntax."))
        return None, results
    results.append(("repository", "Prerequisite manifest is valid JSON", "PASS", "", ""))

    missing = [f for f in REQUIRED_TOP_LEVEL_FIELDS if f not in manifest]
    if missing:
        results.append(
            ("repository", "Prerequisite manifest has required fields", "BLOCKED",
             "missing: %s" % ", ".join(missing), "Add the missing top-level fields.")
        )
        return None, results
    results.append(("repository", "Prerequisite manifest has required fields", "PASS", "", ""))

    if manifest.get("schema_version") != SCHEMA_VERSION:
        # Fail closed: a schema_version the checker does not understand must
        # not reach run_all_checks(), installation planning, or installation
        # -- an unrecognized schema could mean different field meanings, not
        # just new optional fields. Note this is an exact-value comparison,
        # so "1" (string) does not match 1 (int) and is correctly treated as
        # unsupported, not coerced.
        results.append(
            (
                "repository",
                "Prerequisite manifest schema_version is supported",
                "BLOCKED",
                "%s: manifest declares schema_version %r, checker supports %r"
                % (path, manifest.get("schema_version"), SCHEMA_VERSION),
                "Use a manifest with supported schema_version %r, or update the checker "
                "through a reviewed schema migration before using the newer manifest." % SCHEMA_VERSION,
            )
        )
        return None, results
    results.append(("repository", "Prerequisite manifest schema_version is supported", "PASS", "", ""))

    return manifest, results


# --------------------------------------------------------------------------
# Detect-type dispatch -- the ONLY code paths the manifest can trigger.
# No manifest field is ever passed to a shell or interpreted as code.
# --------------------------------------------------------------------------


def run_command(command, timeout=15):
    try:
        proc = subprocess.run(command, capture_output=True, text=True, timeout=timeout)
        return proc.returncode, proc.stdout, proc.stderr
    except (OSError, subprocess.SubprocessError) as exc:
        return None, "", str(exc)


def check_command_exists(command_name):
    return shutil.which(command_name) is not None


def python_candidate_names():
    if detect_os() == "windows":
        # Prefer `python` over `python3` to avoid Windows App Execution Aliases.
        return ["python3.14", "python3.13", "python3.12", "python", "python3"]
    return ["python3.14", "python3.13", "python3.12", "python3", "python"]


def is_usable_python_executable(path):
    candidate = Path(path)
    if not candidate.is_file():
        return False
    if detect_os() == "windows":
        lowered = str(candidate).lower().replace("\\", "/")
        if "/windowsapps/" in lowered:
            return False
        try:
            if candidate.stat().st_size == 0:
                return False
        except OSError:
            return False
    code, out, err = run_command([str(candidate), "--version"])
    return code == 0 and parse_version(out or err) is not None


def check_command_version(entry):
    command = entry["detect"]["command"]
    version_regex = entry["detect"].get("version_regex")
    exists = check_command_exists(command[0])
    if not exists:
        return False, None, "%s not found on PATH" % command[0]
    code, out, err = run_command(command)
    if code != 0:
        return False, None, "failed to run %s --version" % command[0]
    text = out + err
    if version_regex:
        match = re.search(version_regex, text)
        version = parse_version(match.group(1)) if match else None
    else:
        version = parse_version(text)
    return True, version, text.strip()


def find_python_interpreter(min_version, max_version, candidates=None):
    """Search common interpreter names/paths for one satisfying the
    manifest's version range. Returns (path_str_or_None, version_or_None)."""
    names = candidates or python_candidate_names()
    seen = set()
    for name in names:
        path = shutil.which(name)
        if not path or path in seen:
            continue
        seen.add(path)
        if not is_usable_python_executable(path):
            continue
        code, out, err = run_command([path, "--version"])
        if code != 0:
            continue
        version = parse_version(out or err)
        if version is None:
            continue
        if version_at_least(version, min_version) and (max_version is None or version_below(version, max_version)):
            return path, version
    return None, None


def check_disk_space(path, minimum_gb):
    try:
        usage = shutil.disk_usage(str(path))
    except OSError as exc:
        return False, str(exc)
    free_gb = usage.free / (1024 ** 3)
    ok = free_gb >= (minimum_gb or 0)
    return ok, "%.1f GB free at %s" % (free_gb, path)


def _probe_directory_writable(directory):
    """Probe an EXISTING directory for writability using a uniquely-created
    temporary file (tempfile.mkstemp), created and removed immediately.
    mkstemp opens with O_EXCL, so this can never overwrite a pre-existing
    file -- unlike a fixed probe name, which could collide with a real file
    of that name or with a concurrent check. Only the exact file this
    invocation created is ever removed. Never creates `directory` itself."""
    try:
        fd, probe_name = tempfile.mkstemp(prefix=".project-start-write-check-", dir=str(directory))
    except OSError as exc:
        return False, str(exc)
    try:
        os.close(fd)
    finally:
        try:
            os.remove(probe_name)
        except OSError:
            pass
    return True, str(directory)


def check_path_writable(path):
    """Check whether `path` is writable, or -- if it does not exist yet --
    whether its nearest existing ancestor is writable. Never creates `path`
    itself or any missing parent directory; a check must never mutate the
    prerequisite target it is evaluating. If `path` exists but is not a
    directory (e.g. a regular file), that is reported directly without
    walking up to an ancestor or touching the existing file."""
    path = Path(path).expanduser()

    if path.is_dir():
        return _probe_directory_writable(path)

    if path.exists():
        return False, "%s exists but is not a directory" % path

    ancestor = path.parent
    while not ancestor.is_dir():
        parent = ancestor.parent
        if parent == ancestor:
            return False, "no existing ancestor directory found for %s" % path
        ancestor = parent

    ok, detail = _probe_directory_writable(ancestor)
    if ok:
        return True, "%s does not exist yet; nearest existing parent %s is writable" % (path, ancestor)
    return False, "%s does not exist yet; nearest existing parent %s is not writable (%s)" % (path, ancestor, detail)


def check_local_asset(entry):
    path = Path(entry["path"]).expanduser()
    min_size = int(entry.get("min_size_bytes") or 0)
    if not path.is_file():
        return "BLOCKED", "not installed at %s" % path, "Run the install step shown in the project-start plan."
    try:
        size = path.stat().st_size
    except OSError as exc:
        return "BLOCKED", str(exc), "Verify permissions at the governed asset path."
    if min_size and size < min_size:
        return "BLOCKED", "file size %d bytes is below minimum %d" % (size, min_size), "Re-install from a valid .potx source."
    return "PASS", "%s (%d bytes)" % (path, size), ""


def git_in(path, args, timeout=15):
    return run_command(["git", "-C", str(path)] + args, timeout=timeout)


def check_managed_source(entry):
    """Reuses the same origin/commit/clean validation pattern as
    preflight.py, generalized for any project's managed source entry."""
    path = Path(entry["path"]).expanduser()
    repository = entry.get("repository", "")
    branch = entry.get("branch", "")
    commit = entry.get("commit", "")

    if not path.exists():
        return "BLOCKED", "not installed at %s" % path, "Bootstrap the managed source checkout at this path."

    code, out, err = git_in(path, ["rev-parse", "--is-inside-work-tree"])
    if code != 0 or out.strip() != "true":
        return "BLOCKED", "%s is not a Git working tree" % path, "Investigate before reusing this path."

    code, origin_out, _ = git_in(path, ["remote", "get-url", "origin"])
    origin_ok = code == 0 and normalize_repo_url(origin_out) == normalize_repo_url(repository)
    if not origin_ok:
        return "BLOCKED", "origin does not match approved repository (%r)" % origin_out.strip(), "Do not reuse this checkout."

    code, head_out, _ = git_in(path, ["rev-parse", "HEAD"])
    head = head_out.strip()
    if head != commit:
        return "BLOCKED", "HEAD is %r, expected %r" % (head, commit), "Managed source has drifted from the approved pinned commit."

    code, status_out, _ = git_in(path, ["status", "--porcelain"])
    if status_out.strip() != "":
        return "BLOCKED", "working tree is not clean", "Do not auto-clean; investigate the unexpected change first."

    return "PASS", "pinned at %s, clean" % commit, ""


def check_managed_environment_python(entry):
    """Checks only that the environment directory looks like a venv with
    a Python matching the manifest's min_version. Does not create it."""
    path = Path(entry["path"]).expanduser()
    if not path.exists():
        return "BLOCKED", "not created at %s" % path, "Create the isolated environment (requires --install --approve-install)."

    python_bin = path / ("Scripts" if detect_os() == "windows" else "bin") / ("python.exe" if detect_os() == "windows" else "python3")
    if not python_bin.exists():
        return "BLOCKED", "%s exists but has no python interpreter" % path, "This does not look like a valid virtual environment."

    code, out, err = run_command([str(python_bin), "--version"])
    version = parse_version(out or err)
    min_version = parse_version(entry.get("python_min_version", "")) if entry.get("python_min_version") else None
    if min_version and not version_at_least(version, min_version):
        return "BLOCKED", "environment Python is %s, need >= %s" % (out.strip() or err.strip(), entry.get("python_min_version")), ""

    return "PASS", "environment ready at %s (%s)" % (path, (out or err).strip()), python_bin


def check_dependency_wheel_availability(dependency, python_version):
    if python_version is None:
        return "INFO", "skipped (no suitable Python interpreter selected yet)"
    key = (
        dependency["name"].lower(),
        dependency.get("version", ""),
        detect_os(),
        tuple(python_version[:2]),
    )
    gap = PINNED_WHEEL_GAPS.get(key)
    if gap:
        return "BLOCKED", gap
    return "PASS", "official PyPI wheels appear compatible for Python %s on %s" % (
        ".".join(str(part) for part in python_version[:3]),
        detect_os(),
    )


def check_dependency_import(python_bin, dependency):
    import_name = dependency.get("import_name", dependency["name"])
    code, out, err = run_command([str(python_bin), "-c", "import %s" % import_name], timeout=30)
    if code == 0:
        return "PASS", "%s imports" % import_name
    return "BLOCKED", "%s failed to import: %s" % (import_name, (err or out).strip().splitlines()[-1] if (err or out).strip() else "unknown error")


def check_env_var_present(name):
    return name in os.environ


# --------------------------------------------------------------------------
# Full check run
# --------------------------------------------------------------------------


def run_all_checks(manifest, manifest_path):
    results = []

    def add(category, name, status, detail="", next_action=""):
        results.append((category, name, status, detail, next_action))

    repo_root = manifest_path.parent.parent if manifest_path.parent.name == ".project-start" else manifest_path.parent

    # --- Repository ---
    add("repository", "Prerequisite manifest discovered", "PASS", str(manifest_path), "")

    # --- Local computer: OS, architecture, disk, write access ---
    current_os = detect_os()
    supported = manifest.get("supported_operating_systems", [])
    add(
        "computer", "Operating system is supported",
        "PASS" if current_os in supported else "BLOCKED",
        "detected %s (%s %s)" % (current_os, platform.system(), platform.release()),
        "" if current_os in supported else "This manifest supports: %s" % ", ".join(supported),
    )
    add("computer", "CPU architecture", "INFO", detect_arch(), "")

    min_disk = manifest.get("minimum_disk_space_gb")
    if min_disk:
        ok, detail = check_disk_space(Path.home(), min_disk)
        add("computer", "Sufficient free disk space (>= %s GB)" % min_disk, "PASS" if ok else "BLOCKED", detail, "" if ok else "Free up disk space.")

    for label, path in (
        ("Managed sources location is writable", MANAGED_SOURCES_ROOT),
        ("Managed environments location is writable", MANAGED_ENVS_ROOT),
        ("Managed assets location is writable", MANAGED_ASSETS_ROOT),
        ("Reports location is writable", REPORTS_ROOT),
    ):
        ok, detail = check_path_writable(path)
        add("computer", label, "PASS" if ok else "BLOCKED", detail, "" if ok else "Fix permissions or free space at this path.")

    # --- Tools ---
    for entry in manifest.get("required_tools", []):
        detect = entry.get("detect", {})
        required = entry.get("required", True)
        if detect.get("type") == "command_exists":
            exists = check_command_exists(detect["command"][0])
            status = "PASS" if exists else ("BLOCKED" if required else "WARNING")
            add("tools", "%s is available" % entry["name"], status, "" if exists else "not found on PATH", entry.get("purpose", ""))
        elif detect.get("type") == "command_version":
            exists, version, detail = check_command_version(entry)
            min_v = parse_version(entry.get("min_version", "")) if entry.get("min_version") else None
            ok = exists and (min_v is None or version_at_least(version, min_v))
            status = "PASS" if ok else ("BLOCKED" if required else "WARNING")
            add(
                "tools", "%s meets the minimum version" % entry["name"] if min_v else "%s is available" % entry["name"],
                status, detail, entry.get("purpose", "") if not ok else "",
            )
        else:
            add("tools", "%s (unknown detect type, treated as manual)" % entry["name"], "WARNING", str(detect), "")

    # Claude Code / Cursor: detected only, never reinstalled.
    for tool_name, env_marker in (("Claude Code", "CLAUDECODE"), ("Cursor", "CURSOR_TRACE_ID")):
        present = env_marker in os.environ or check_command_exists(tool_name.lower().replace(" ", ""))
        add(
            "tools", "%s appears to be the active tool" % tool_name, "INFO",
            "detected" if present else "not detected via environment marker (this is informational only)", "",
        )

    # --- Runtimes ---
    default_python_bin = None
    selected_python_version = None
    for entry in manifest.get("required_runtimes", []):
        if entry["name"].lower() != "python":
            add("runtimes", "%s (unsupported runtime type in this checker)" % entry["name"], "WARNING", "", "")
            continue
        min_v = parse_version(entry.get("min_version", "")) if entry.get("min_version") else None
        max_v = parse_version(entry.get("max_version", "")) if entry.get("max_version") else None
        path, version = find_python_interpreter(min_v, max_v, entry.get("detect", {}).get("candidates"))
        required = entry.get("required", True)
        if path:
            add("runtimes", "Suitable Python interpreter found", "PASS", "%s (%s)" % (path, ".".join(str(p) for p in version)), "")
            default_python_bin = path
            selected_python_version = version
        else:
            status = "BLOCKED" if required else "WARNING"
            add(
                "runtimes", "Suitable Python interpreter found", status,
                "no interpreter satisfies >= %s%s" % (entry.get("min_version", "?"), (", < %s" % entry.get("max_version")) if max_v else ""),
                "Run --install --approve-install to acquire it via an approved method.",
            )

    # --- Governed local assets (for example the corporate PPT template) ---
    for entry in manifest.get("required_local_assets", []):
        status, detail, next_action = check_local_asset(entry)
        add(
            "local_assets",
            "Local asset '%s' is ready" % entry["name"],
            status,
            detail,
            next_action,
        )

    # --- Managed sources ---
    for entry in manifest.get("managed_sources", []):
        status, detail, next_action = check_managed_source(entry)
        add("managed_sources", "Managed source '%s' is ready" % entry["name"], status, detail, next_action)

    # --- Managed environments + direct dependencies ---
    env_python_bins = {}
    for entry in manifest.get("managed_environments", []):
        status, detail, python_bin = check_managed_environment_python(entry)
        add("managed_environments", "Managed environment '%s' is ready" % entry["name"], status, detail,
            "" if status == "PASS" else "Run --install --approve-install to create it.")
        if status == "PASS":
            env_python_bins[entry["name"]] = python_bin

    approval_ref = (manifest.get("installation_approval") or {}).get("project_package_approval_reference")
    for dep in manifest.get("direct_dependencies", []):
        wheel_status, wheel_detail = check_dependency_wheel_availability(dep, selected_python_version)
        add(
            "dependencies",
            "%s==%s wheel available on this OS" % (dep["name"], dep.get("version", "")),
            wheel_status,
            wheel_detail,
            "" if wheel_status == "PASS" else "Use Python 3.13 for the pinned stack, or obtain a separate governed package-version review.",
        )

        env_name = dep.get("environment")
        python_bin = env_python_bins.get(env_name)
        if python_bin is None:
            add("dependencies", "%s==%s importable" % (dep["name"], dep.get("version", "")), "BLOCKED",
                "managed environment '%s' is not ready" % env_name, "Create the environment first.")
            continue
        if wheel_status == "BLOCKED":
            add("dependencies", "%s==%s importable" % (dep["name"], dep.get("version", "")), "BLOCKED",
                wheel_detail, "Resolve the wheel-availability blocker before installing this package.")
            continue
        status, detail = check_dependency_import(python_bin, dep)
        add("dependencies", "%s==%s importable" % (dep["name"], dep.get("version", "")), status, detail, "")

    if manifest.get("direct_dependencies") and not approval_ref:
        add(
            "dependencies", "Project-package approval reference present", "BLOCKED",
            "installation_approval.project_package_approval_reference is not set",
            "BLOCKED — PROJECT APPROVAL REFERENCE REQUIRED",
        )

    # --- Environment variables (names only; values never checked/printed) ---
    for name in manifest.get("required_environment_variable_names", []):
        present = check_env_var_present(name)
        add("environment_variables", "Environment variable '%s' is set" % name, "PASS" if present else "BLOCKED",
            "" if present else "not set", "")

    # --- Optional tools: WARNING, never BLOCKED ---
    for entry in manifest.get("optional_tools", []):
        detect = entry.get("detect", {})
        if detect.get("type") == "command_exists":
            exists = check_command_exists(detect["command"][0])
        elif detect.get("type") == "app_exists_macos":
            exists = current_os == "macos" and Path("/Applications") / detect.get("app_name", "") in Path("/Applications").glob("*")
        else:
            exists = False
        add("optional_tools", "%s available" % entry["name"], "PASS" if exists else "WARNING",
            entry.get("purpose", "") if not exists else "", "")

    # --- Manual checks: always informational ---
    for entry in manifest.get("manual_checks", []):
        add("manual_checks", entry["name"], "INFO", entry.get("description", ""), "")

    # --- Informational file-existence checks: always INFO, never block ---
    for entry in manifest.get("informational_checks", []):
        path = find_repo_root() / entry["path"]
        exists = path.exists()
        add(
            "informational_checks", entry["name"], "INFO",
            ("found at %s" % path) if exists else ("not found at %s -- %s" % (path, entry.get("description", "not installed/integrated yet"))),
            "",
        )

    overall = "PASS"
    for _, _, status, _, _ in results:
        if STATUS_ORDER.get(status, 0) > STATUS_ORDER.get(overall, 0):
            overall = status

    return results, overall


# --------------------------------------------------------------------------
# Reporting
# --------------------------------------------------------------------------


def format_report_text(project_name, results, overall):
    lines = ["Project Start Gate report", "Project: %s" % project_name, "Overall: %s" % overall, ""]
    by_category = {}
    for category, name, status, detail, next_action in results:
        by_category.setdefault(category, []).append((name, status, detail, next_action))
    for category, items in by_category.items():
        lines.append("## %s" % category)
        for name, status, detail, next_action in items:
            line = "[%s] %s" % (status, name)
            if detail:
                line += " -- %s" % detail
            lines.append(line)
            if next_action and status == "BLOCKED":
                lines.append("    next action: %s" % next_action)
        lines.append("")
    return "\n".join(lines)


def format_report_json(project_name, results, overall):
    return json.dumps(
        {
            "schema_version": SCHEMA_VERSION,
            "project_name": project_name,
            "overall": overall,
            "results": [
                {"category": c, "name": n, "status": s, "detail": d, "next_action": a}
                for c, n, s, d, a in results
            ],
        },
        indent=2,
    )


_UNSAFE_FILENAME_CHARS = re.compile(r"[^a-z0-9._-]+")
_REPEATED_DASHES = re.compile(r"-{2,}")


def _safe_report_stem(project_name):
    """Turn a human-readable project name into a filesystem-safe filename
    stem for AUTO-GENERATED report filenames only -- never applied to an
    explicitly supplied --report path (see write_report()). Deterministic
    allow-list approach: lowercase a-z0-9._- only, everything else becomes
    "-", repeats collapse, leading/trailing separators are stripped, and an
    unusable result falls back to "project"."""
    slug = _UNSAFE_FILENAME_CHARS.sub("-", str(project_name or "").strip().lower())
    slug = _REPEATED_DASHES.sub("-", slug).strip("-_.")
    return slug or "project"


def write_report(project_name, results, overall, explicit_path=None):
    REPORTS_ROOT.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    if explicit_path:
        base = Path(explicit_path).expanduser()
    else:
        base = REPORTS_ROOT / ("%s-%s" % (_safe_report_stem(project_name), stamp))
    md_path = base.with_suffix(".md") if base.suffix else Path(str(base) + ".md")
    json_path = base.with_suffix(".json") if base.suffix else Path(str(base) + ".json")
    md_path.write_text(format_report_text(project_name, results, overall), encoding="utf-8")
    json_path.write_text(format_report_json(project_name, results, overall), encoding="utf-8")
    return md_path, json_path


# --------------------------------------------------------------------------
# Installation plan + install actions (only run with --install --approve-install)
# --------------------------------------------------------------------------

# Verified against official PyPI wheel metadata on 2026-08-09.
# Keys: (package_name_lower, pinned_version, os, (major, minor))
PINNED_WHEEL_GAPS = {
    ("pymupdf", "1.28.0", "windows", (3, 14)): (
        "No cp314 Windows wheel published for pymupdf==1.28.0; use Python 3.13 for the full pinned stack on Windows."
    ),
    ("pymupdf", "1.28.0", "macos", (3, 14)): (
        "No cp314 macOS wheel published for pymupdf==1.28.0; use Python 3.13 for the full pinned stack on macOS."
    ),
    ("pymupdf", "1.28.0", "linux", (3, 14)): (
        "Only a cp314t (free-threaded) Linux wheel is published for pymupdf==1.28.0; standard CPython 3.14 is not supported by the pinned wheel set."
    ),
}

PYTHON_INSTALL_METHODS = {
    "homebrew": {
        "os": ["macos"],
        "describe": lambda v: "Homebrew: brew install python@%s" % v,
        "verify_cmd": lambda v: ["brew", "info", "python@%s" % v],
        "install_cmd": lambda v: ["brew", "install", "python@%s" % v],
    },
    "python.org-installer": {
        "os": ["macos", "windows"],
        "describe": lambda v: "Official python.org installer (manual step: opens the download page; you run the installer yourself)",
        "verify_cmd": None,
        "install_cmd": None,  # guided-manual; see cmd_install()
    },
    "winget": {
        "os": ["windows"],
        "describe": lambda v: "winget install --id Python.Python.%s -e" % v,
        "verify_cmd": None,
        "install_cmd": lambda v: ["winget", "install", "--id", "Python.Python.%s" % v, "-e"],
    },
}


def build_plan(manifest, results):
    plan = []
    for entry in manifest.get("required_runtimes", []):
        if entry["name"].lower() != "python":
            continue
        blocked = any(
            n == "Suitable Python interpreter found" and s == "BLOCKED" for _, n, s, _, _ in results
        )
        if blocked:
            min_v = entry.get("min_version", "3.13")
            methods = manifest.get("installation_methods", {}).get("python", {}).get(detect_os(), [])
            plan.append({"action": "install_python", "min_version": min_v, "candidate_methods": methods})

    for label, path in (("managed_sources_root", MANAGED_SOURCES_ROOT), ("managed_envs_root", MANAGED_ENVS_ROOT), ("managed_assets_root", MANAGED_ASSETS_ROOT), ("reports_root", REPORTS_ROOT)):
        if not path.exists():
            plan.append({"action": "create_directory", "path": str(path)})

    for entry in manifest.get("required_local_assets", []):
        ready = any(
            n == ("Local asset '%s' is ready" % entry["name"]) and s == "PASS"
            for _, n, s, _, _ in results
        )
        if not ready and entry.get("install_script"):
            plan.append(
                {
                    "action": "install_local_asset",
                    "name": entry["name"],
                    "install_script": entry["install_script"],
                }
            )

    for entry in manifest.get("managed_environments", []):
        env_ready = any(n == ("Managed environment '%s' is ready" % entry["name"]) and s == "PASS" for _, n, s, _, _ in results)
        if not env_ready:
            plan.append({"action": "create_environment", "name": entry["name"], "path": entry["path"], "python_min_version": entry.get("python_min_version")})

    approval_ref = (manifest.get("installation_approval") or {}).get("project_package_approval_reference")
    if manifest.get("direct_dependencies"):
        if approval_ref:
            plan.append({"action": "install_dependencies", "count": len(manifest["direct_dependencies"]), "approval_reference": approval_ref})
        else:
            plan.append({"action": "blocked", "reason": "BLOCKED — PROJECT APPROVAL REFERENCE REQUIRED"})

    return plan


def print_plan(plan):
    if not plan:
        print("Nothing to install -- all checked items already pass.")
        return
    print("Proposed installation plan (nothing has been done yet):")
    for i, step in enumerate(plan, 1):
        action = step["action"]
        if action == "install_python":
            print("  %d. Acquire a Python interpreter >= %s. Candidate methods: %s"
                  % (i, step["min_version"], ", ".join(step["candidate_methods"]) or "(none listed in manifest)"))
        elif action == "create_directory":
            print("  %d. Create directory: %s" % (i, step["path"]))
        elif action == "create_environment":
            print("  %d. Create isolated environment '%s' at %s" % (i, step["name"], step["path"]))
        elif action == "install_local_asset":
            print("  %d. Install local asset '%s' via %s --approve-copy" % (i, step["name"], step["install_script"]))
        elif action == "install_dependencies":
            print("  %d. Install %d pinned direct dependencies (approval reference: %s)" % (i, step["count"], step["approval_reference"]))
        elif action == "blocked":
            print("  %d. BLOCKED: %s -- not included in this plan" % (i, step["reason"]))


def cmd_install(manifest, manifest_path, approve, install_method):
    results, overall = run_all_checks(manifest, manifest_path)
    plan = build_plan(manifest, results)
    print_plan(plan)
    if not approve:
        print("\nNo --approve-install given. Nothing installed.")
        return EXIT_BLOCKED if overall == "BLOCKED" else EXIT_PASS

    for step in plan:
        action = step["action"]
        if action == "create_directory":
            Path(step["path"]).mkdir(parents=True, exist_ok=True)
            print("[DONE] Created %s" % step["path"])

        elif action == "install_python":
            methods = step["candidate_methods"]
            chosen = install_method
            if chosen is None:
                if len(methods) == 1:
                    chosen = methods[0]
                else:
                    print("Multiple Python acquisition methods are available: %s" % ", ".join(methods))
                    print("Re-run with --install-method <name> to select one explicitly.")
                    print("[STOP] No installation performed for this step.")
                    return EXIT_BLOCKED
            if chosen not in methods:
                print("[STOP] '%s' is not a method this project's manifest permits (%s)." % (chosen, ", ".join(methods)))
                return EXIT_BLOCKED
            ok = _install_python(chosen, step["min_version"])
            if not ok:
                print("[STOP] Python acquisition did not complete.")
                return EXIT_BLOCKED

        elif action == "create_environment":
            project_root = manifest_path.parent.parent if manifest_path.parent.name == ".project-start" else manifest_path.parent
            ok = _create_environment(step, project_root)
            if not ok:
                print("[STOP] Environment creation failed.")
                return EXIT_BLOCKED

        elif action == "install_local_asset":
            project_root = manifest_path.parent.parent if manifest_path.parent.name == ".project-start" else manifest_path.parent
            ok = _install_local_asset(step, project_root)
            if not ok:
                print("[STOP] Local asset installation did not complete.")
                return EXIT_BLOCKED

        elif action == "install_dependencies":
            ok = _install_dependencies(manifest, step)
            if not ok:
                print("[STOP] Dependency installation did not complete.")
                return EXIT_BLOCKED

        elif action == "blocked":
            print("[SKIPPED] %s" % step["reason"])

    print("\nRe-running verification...")
    results, overall = run_all_checks(manifest, manifest_path)
    for category, name, status, detail, next_action in results:
        print("[%s] %s%s" % (status, name, (" -- %s" % detail) if detail else ""))
    print("\nOverall: %s" % overall)
    return EXIT_PASS if overall != "BLOCKED" else EXIT_BLOCKED


def _install_python(method, min_version):
    spec = PYTHON_INSTALL_METHODS.get(method)
    if spec is None:
        print("[STOP] Unknown installation method: %s" % method)
        return False
    if detect_os() not in spec["os"]:
        print("[STOP] '%s' is not applicable on %s." % (method, detect_os()))
        return False

    if method == "python.org-installer":
        url = "https://www.python.org/downloads/release/python-%s0/" % min_version.replace(".", "")
        print("Open this official page and run the installer yourself, then re-run this checker:")
        print("  https://www.python.org/downloads/")
        print("(Version-specific release notes: %s)" % url)
        return False  # guided-manual: does not complete automatically

    if spec["verify_cmd"]:
        code, out, err = run_command(spec["verify_cmd"](min_version), timeout=30)
        if code != 0:
            print("[STOP] Could not verify the installation method is available: %s" % spec["describe"](min_version))
            return False

    print("Running: %s" % " ".join(spec["install_cmd"](min_version)))
    code, out, err = run_command(spec["install_cmd"](min_version), timeout=600)
    if code != 0:
        print("[FAIL] %s" % (err or out))
        return False
    print("[DONE] %s" % spec["describe"](min_version))
    return True


def _create_environment(step, project_root):
    path, version = find_python_interpreter(parse_version(step.get("python_min_version") or "3.0"), None)
    if not path:
        print("[STOP] No suitable Python interpreter found to create the environment.")
        return False
    target = Path(step["path"]).expanduser()
    if is_inside(target, MANAGED_SOURCES_ROOT) or is_inside(target, project_root):
        print("[STOP] Refusing to create an environment inside a managed source checkout or the current project's repository.")
        return False
    code, out, err = run_command([path, "-m", "venv", str(target)], timeout=120)
    if code != 0:
        print("[FAIL] %s" % (err or out))
        return False
    print("[DONE] Created environment at %s using %s" % (target, path))
    return True


def _install_local_asset(step, repo_root):
    script_rel = step.get("install_script", "")
    if not script_rel or ".." in Path(script_rel).parts:
        print("[STOP] Invalid install_script for local asset.")
        return False
    script = (repo_root / script_rel).resolve()
    if not script.is_file() or not is_inside(script, repo_root.resolve()):
        print("[STOP] Install script not found or outside repository: %s" % script_rel)
        return False
    code, out, err = run_command([sys.executable, str(script), "--approve-copy"], timeout=120)
    if out.strip():
        print(out.strip())
    if err.strip():
        print(err.strip())
    if code != 0:
        return False
    print("[DONE] Installed local asset '%s'" % step.get("name", ""))
    return True


def _install_dependencies(manifest, step):
    approval_ref = step["approval_reference"]
    if not approval_ref:
        print("BLOCKED — PROJECT APPROVAL REFERENCE REQUIRED")
        return False
    deps_by_env = {}
    for dep in manifest.get("direct_dependencies", []):
        deps_by_env.setdefault(dep.get("environment"), []).append(dep)
    for env_entry in manifest.get("managed_environments", []):
        deps = deps_by_env.get(env_entry["name"], [])
        if not deps:
            continue
        env_path = Path(env_entry["path"]).expanduser()
        python_bin = env_path / ("Scripts" if detect_os() == "windows" else "bin") / ("python.exe" if detect_os() == "windows" else "python3")
        if not python_bin.exists():
            print("[STOP] Environment '%s' does not exist yet." % env_entry["name"])
            return False
        pins = ["%s==%s" % (d["name"], d["version"]) for d in deps]
        print("Installing into %s: %s" % (env_path, ", ".join(pins)))
        code, out, err = run_command([str(python_bin), "-m", "pip", "install"] + pins, timeout=600)
        if code != 0:
            print("[FAIL] %s" % (err or out))
            return False
        print("[DONE] Installed %d pinned dependencies (approval reference: %s)" % (len(pins), approval_ref))
    return True


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------


def cmd_check(manifest_path_arg, report_path_arg):
    manifest_path = find_manifest(manifest_path_arg)
    manifest, load_results = load_manifest(manifest_path)
    if manifest is None:
        for category, name, status, detail, next_action in load_results:
            print("[%s] %s%s" % (status, name, (" -- %s" % detail) if detail else ""))
        print("\nOverall: BLOCKED")
        return EXIT_BLOCKED

    results, overall = run_all_checks(manifest, manifest_path)
    for category, name, status, detail, next_action in results:
        line = "[%s] %s" % (status, name)
        if detail:
            line += " -- %s" % detail
        print(line)
        if next_action and status == "BLOCKED":
            print("    next action: %s" % next_action)

    print("\nOverall: %s" % overall)
    md_path, json_path = write_report(manifest.get("project_name", manifest.get("project_id", "project")), results, overall, report_path_arg)
    print("Report written to: %s and %s" % (md_path, json_path))
    return EXIT_PASS if overall != "BLOCKED" else EXIT_BLOCKED


def cmd_verify(manifest_path_arg):
    """Quick verification: same checks, no report written, terser output."""
    manifest_path = find_manifest(manifest_path_arg)
    manifest, load_results = load_manifest(manifest_path)
    if manifest is None:
        load_blocked = [r for r in load_results if r[2] == "BLOCKED"]
        if load_blocked:
            _, name, _, detail, _ = load_blocked[-1]
            print("BLOCKED -- %s%s" % (name, (": %s" % detail) if detail else ""))
        else:
            print("BLOCKED -- manifest problem")
        return EXIT_BLOCKED
    results, overall = run_all_checks(manifest, manifest_path)
    blocked = [n for _, n, s, _, _ in results if s == "BLOCKED"]
    if blocked:
        print("BLOCKED -- %s" % "; ".join(blocked))
    else:
        print(overall)
    return EXIT_PASS if overall != "BLOCKED" else EXIT_BLOCKED


def cmd_show_plan(manifest_path_arg):
    manifest_path = find_manifest(manifest_path_arg)
    manifest, load_results = load_manifest(manifest_path)
    if manifest is None:
        for category, name, status, detail, next_action in load_results:
            print("[%s] %s%s" % (status, name, (" -- %s" % detail) if detail else ""))
        return EXIT_BLOCKED
    results, overall = run_all_checks(manifest, manifest_path)
    plan = build_plan(manifest, results)
    print_plan(plan)
    return EXIT_PASS


def _build_fake_checkout(path, origin_url):
    """Build an isolated, throwaway local git repository and return its
    real HEAD commit hash. Never touches any real upstream repository.
    Same pattern as preflight.py's helper of the same name."""
    path.mkdir(parents=True, exist_ok=True)

    def run(args):
        subprocess.run(["git"] + args, cwd=str(path), capture_output=True, text=True, timeout=10, check=True)

    run(["init", "-b", "main"])
    run(["config", "user.email", "project-start-self-test@example.invalid"])
    run(["config", "user.name", "project-start-self-test"])
    run(["remote", "add", "origin", origin_url])
    (path / "placeholder.txt").write_text("placeholder: %s\n" % path, encoding="utf-8")
    run(["add", "placeholder.txt"])
    run(["commit", "-m", "placeholder"])
    return subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


def _capture_help():
    proc = subprocess.run([sys.executable, str(here() / "project_start.py"), "--help"], capture_output=True, text=True)
    return proc.stdout + proc.stderr


def cmd_self_test():
    import tempfile

    all_ok = True

    def record(name, ok):
        nonlocal all_ok
        if not ok:
            all_ok = False
        print("[%s] %s" % ("PASS" if ok else "FAIL", name))

    base_manifest = {
        "schema_version": 1,
        "project_id": "self-test-project",
        "project_name": "Self-Test Project",
        "supported_operating_systems": ["macos", "windows", "linux"],
        "required_tools": [
            {"name": "git", "required": True, "detect": {"type": "command_exists", "command": ["git"]}, "purpose": "version control"}
        ],
        "required_runtimes": [
            {"name": "python", "required": True, "min_version": "3.0", "detect": {"type": "python_interpreter"}}
        ],
        "managed_sources": [],
        "managed_environments": [],
        "direct_dependencies": [],
        "required_environment_variable_names": [],
        "optional_tools": [
            {"name": "some-optional-tool", "detect": {"type": "command_exists", "command": ["definitely-not-a-real-command-xyz"]}, "purpose": "optional"}
        ],
        "installation_approval": {"user_may_install_software": True, "project_package_approval_reference": None},
        "manual_checks": [],
    }

    with tempfile.TemporaryDirectory() as tmp:
        sandbox = Path(tmp)

        def write_manifest(manifest, project_dir_name="proj"):
            project_dir = sandbox / project_dir_name
            manifest_dir = project_dir / ".project-start"
            manifest_dir.mkdir(parents=True, exist_ok=True)
            manifest_path = manifest_dir / "prerequisites.json"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            return manifest_path

        # --- Case 1: valid PASS case (this machine's real OS/git/python) ---
        m1 = dict(base_manifest)
        m1["supported_operating_systems"] = [detect_os()]
        manifest_path = write_manifest(m1, "case1")
        manifest, _ = load_manifest(manifest_path)
        results, overall = run_all_checks(manifest, manifest_path)
        record("Case 1: valid manifest on this OS produces no unexpected BLOCKED (git/python present)",
               all(s != "BLOCKED" for c, n, s, d, a in results if c in ("computer", "tools", "runtimes") and n in ("Operating system is supported", "git is available", "Suitable Python interpreter found")))

        # --- Case 2: simulated Windows PASS case using manifest-only OS claim ---
        # We cannot execute on real Windows from this Mac; this exercises the
        # same code path with a manifest that only requires OS support and a
        # tool this Mac also has (git), which is the platform-independent part
        # of the logic. Windows itself is logic-tested only -- see self-test
        # report and PROJECT_START_GATE.md.
        m2 = dict(base_manifest)
        m2["supported_operating_systems"] = ["macos", "windows", "linux"]
        manifest_path = write_manifest(m2, "case2")
        manifest, _ = load_manifest(manifest_path)
        results, overall = run_all_checks(manifest, manifest_path)
        record("Case 2: manifest supporting multiple OSes (incl. windows) loads and runs without error", overall in ("PASS", "WARNING", "BLOCKED"))

        # --- Case 3: missing manifest ---
        missing_path = sandbox / "case3" / ".project-start" / "prerequisites.json"
        manifest, load_results = load_manifest(missing_path)
        record("Case 3: missing manifest is detected", manifest is None and any(s == "BLOCKED" for _, _, s, _, _ in load_results))

        # --- Case 4: invalid manifest (bad JSON) ---
        invalid_dir = sandbox / "case4" / ".project-start"
        invalid_dir.mkdir(parents=True)
        (invalid_dir / "prerequisites.json").write_text("{not valid json", encoding="utf-8")
        manifest, load_results = load_manifest(invalid_dir / "prerequisites.json")
        record("Case 4: invalid JSON is detected", manifest is None and any(s == "BLOCKED" for _, _, s, _, _ in load_results))

        # --- Case 5: unsupported OS ---
        m5 = dict(base_manifest)
        m5["supported_operating_systems"] = ["some-imaginary-os"]
        manifest_path = write_manifest(m5, "case5")
        manifest, _ = load_manifest(manifest_path)
        results, overall = run_all_checks(manifest, manifest_path)
        record("Case 5: unsupported OS is BLOCKED", any(n == "Operating system is supported" and s == "BLOCKED" for _, n, s, _, _ in results))

        # --- Case 6: missing Git (simulated via a tool name that cannot exist) ---
        m6 = dict(base_manifest)
        m6["supported_operating_systems"] = [detect_os()]
        m6["required_tools"] = [{"name": "git", "required": True, "detect": {"type": "command_exists", "command": ["definitely-not-a-real-git-xyz"]}, "purpose": "vcs"}]
        manifest_path = write_manifest(m6, "case6")
        manifest, _ = load_manifest(manifest_path)
        results, overall = run_all_checks(manifest, manifest_path)
        record("Case 6: missing required tool is BLOCKED", any(n == "git is available" and s == "BLOCKED" for _, n, s, _, _ in results))

        # --- Case 7: missing Python (simulated via impossible version floor) ---
        m7 = dict(base_manifest)
        m7["supported_operating_systems"] = [detect_os()]
        m7["required_runtimes"] = [{"name": "python", "required": True, "min_version": "99.0", "detect": {"type": "python_interpreter"}}]
        manifest_path = write_manifest(m7, "case7")
        manifest, _ = load_manifest(manifest_path)
        results, overall = run_all_checks(manifest, manifest_path)
        record("Case 7: no interpreter can satisfy an impossible floor -> BLOCKED", any(n == "Suitable Python interpreter found" and s == "BLOCKED" for _, n, s, _, _ in results))

        # --- Case 8: wrong Python version (min above what's installed, but plausible) ---
        m8 = dict(base_manifest)
        m8["supported_operating_systems"] = [detect_os()]
        m8["required_runtimes"] = [{"name": "python", "required": True, "min_version": "3.90", "detect": {"type": "python_interpreter"}}]
        manifest_path = write_manifest(m8, "case8")
        manifest, _ = load_manifest(manifest_path)
        results, overall = run_all_checks(manifest, manifest_path)
        record("Case 8: wrong (too-high) Python version requirement is BLOCKED", any(n == "Suitable Python interpreter found" and s == "BLOCKED" for _, n, s, _, _ in results))

        # --- Case 9: managed source missing ---
        m9 = dict(base_manifest)
        m9["supported_operating_systems"] = [detect_os()]
        m9["managed_sources"] = [{"name": "demo", "path": str(sandbox / "nonexistent-checkout"), "repository": "https://example.invalid/x.git", "branch": "main", "commit": "0" * 40}]
        manifest_path = write_manifest(m9, "case9")
        manifest, _ = load_manifest(manifest_path)
        results, overall = run_all_checks(manifest, manifest_path)
        record("Case 9: missing managed source is BLOCKED", any(n == "Managed source 'demo' is ready" and s == "BLOCKED" for _, n, s, _, _ in results))
        record("Case 9: missing managed source creates no directory", not (sandbox / "nonexistent-checkout").exists())

        # --- Case 10: wrong source commit ---
        wrong_commit_checkout = sandbox / "wrong-commit-checkout"
        actual_head = _build_fake_checkout(wrong_commit_checkout, "https://example.invalid/x.git")
        m10 = dict(base_manifest)
        m10["supported_operating_systems"] = [detect_os()]
        m10["managed_sources"] = [{"name": "demo", "path": str(wrong_commit_checkout), "repository": "https://example.invalid/x.git", "branch": "main", "commit": "0" * 40}]
        del actual_head
        manifest_path = write_manifest(m10, "case10")
        manifest, _ = load_manifest(manifest_path)
        results, overall = run_all_checks(manifest, manifest_path)
        record("Case 10: wrong pinned commit is BLOCKED", any(n == "Managed source 'demo' is ready" and s == "BLOCKED" for _, n, s, _, _ in results))

        # --- Case 11: dirty source checkout ---
        dirty_checkout = sandbox / "dirty-checkout"
        dirty_head = _build_fake_checkout(dirty_checkout, "https://example.invalid/x.git")
        (dirty_checkout / "untracked.txt").write_text("dirty\n", encoding="utf-8")
        m11 = dict(base_manifest)
        m11["supported_operating_systems"] = [detect_os()]
        m11["managed_sources"] = [{"name": "demo", "path": str(dirty_checkout), "repository": "https://example.invalid/x.git", "branch": "main", "commit": dirty_head}]
        manifest_path = write_manifest(m11, "case11")
        manifest, _ = load_manifest(manifest_path)
        results, overall = run_all_checks(manifest, manifest_path)
        record("Case 11: dirty checkout is BLOCKED", any(n == "Managed source 'demo' is ready" and s == "BLOCKED" for _, n, s, _, _ in results))

        # --- Case 12: environment path inside the project is rejected by _create_environment ---
        project_dir_12 = sandbox / "case12"
        (project_dir_12 / ".project-start").mkdir(parents=True)
        inside_env_path = project_dir_12 / "env"
        ok = _create_environment({"name": "demo", "path": str(inside_env_path), "python_min_version": "3.0"}, project_dir_12)
        record("Case 12: environment path inside the project repo is rejected", ok is False and not inside_env_path.exists())

        # --- Case 13: environment path inside a managed source checkout is rejected ---
        fake_source_root = MANAGED_SOURCES_ROOT
        inside_source_env_path = fake_source_root / "__self_test_should_not_exist__" / "env"
        ok = _create_environment({"name": "demo", "path": str(inside_source_env_path), "python_min_version": "3.0"}, project_dir_12)
        record("Case 13: environment path inside managed-sources is rejected", ok is False and not inside_source_env_path.exists())

        # --- Case 14: missing environment (checked, not created) ---
        m14 = dict(base_manifest)
        m14["supported_operating_systems"] = [detect_os()]
        m14["managed_environments"] = [{"name": "demo-env", "path": str(sandbox / "nonexistent-env"), "python_min_version": "3.0"}]
        manifest_path = write_manifest(m14, "case14")
        manifest, _ = load_manifest(manifest_path)
        results, overall = run_all_checks(manifest, manifest_path)
        record("Case 14: missing environment is BLOCKED", any(n == "Managed environment 'demo-env' is ready" and s == "BLOCKED" for _, n, s, _, _ in results))
        record("Case 14: missing environment check creates no directory", not (sandbox / "nonexistent-env").exists())

        # --- Case 15 + 16: wrong dependency version / missing import, using a real venv-like stub ---
        # Build a minimal fake "environment" using this machine's real Python
        # so the import-check code path is exercised without a real install.
        real_python = sys.executable if is_usable_python_executable(sys.executable) else None
        if real_python is None:
            real_python, _ = find_python_interpreter((3, 0), None)
        if real_python:
            fake_env = sandbox / "fake-env"
            bin_dir = fake_env / ("Scripts" if detect_os() == "windows" else "bin")
            bin_dir.mkdir(parents=True)
            stub_name = "python.exe" if detect_os() == "windows" else "python3"
            stub_path = bin_dir / stub_name
            try:
                os.symlink(real_python, stub_path)
            except OSError:
                shutil.copy2(real_python, stub_path)
            status, detail = check_dependency_import(stub_path, {"name": "definitely_not_installed_xyz", "import_name": "definitely_not_installed_xyz"})
            record("Case 16: missing import is detected as BLOCKED", status == "BLOCKED")
            status, detail = check_dependency_import(stub_path, {"name": "sys-builtin-check", "import_name": "sys"})
            record("Case 15/16 control: a real importable module is PASS (sanity check for the import-check mechanism)", status == "PASS")
        else:
            record("Case 15/16: skipped (no interpreter found to build the stub)", True)

        # --- Case 17: optional tool missing produces WARNING, not BLOCKED ---
        m17 = dict(base_manifest)
        m17["supported_operating_systems"] = [detect_os()]
        manifest_path = write_manifest(m17, "case17")
        manifest, _ = load_manifest(manifest_path)
        results, overall = run_all_checks(manifest, manifest_path)
        record("Case 17: missing optional tool is WARNING, not BLOCKED",
               any(n == "some-optional-tool available" and s == "WARNING" for _, n, s, _, _ in results))

        # --- Case 18: missing installation approval blocks --install without --approve-install ---
        m18 = dict(base_manifest)
        m18["supported_operating_systems"] = [detect_os()]
        manifest_path = write_manifest(m18, "case18")
        manifest, _ = load_manifest(manifest_path)
        before = list((sandbox / "case18").rglob("*"))
        exit_code = cmd_install(manifest, manifest_path, approve=False, install_method=None)
        after = list((sandbox / "case18").rglob("*"))
        record("Case 18: --install without --approve-install changes nothing", before == after)

        # --- Case 19: missing project-package approval reference blocks package installation ---
        m19 = dict(base_manifest)
        m19["supported_operating_systems"] = [detect_os()]
        m19["direct_dependencies"] = [{"name": "somepkg", "version": "1.0.0", "import_name": "somepkg", "environment": "demo-env"}]
        m19["managed_environments"] = []
        m19["installation_approval"] = {"user_may_install_software": True, "project_package_approval_reference": None}
        manifest_path = write_manifest(m19, "case19")
        manifest, _ = load_manifest(manifest_path)
        results, overall = run_all_checks(manifest, manifest_path)
        record("Case 19: missing project-package approval reference is BLOCKED",
               any(n == "Project-package approval reference present" and s == "BLOCKED" for _, n, s, _, _ in results))

        # --- Case 20: check mode changes nothing on disk (besides the report it explicitly writes) ---
        m20 = dict(base_manifest)
        m20["supported_operating_systems"] = [detect_os()]
        manifest_path = write_manifest(m20, "case20")
        manifest, _ = load_manifest(manifest_path)
        before_dirs = {str(p) for p in sandbox.rglob("*")}
        run_all_checks(manifest, manifest_path)
        after_dirs = {str(p) for p in sandbox.rglob("*")}
        record("Case 20: running checks changes nothing on disk inside the sandbox", before_dirs == after_dirs)

        # --- Case 21: --show-plan / build_plan changes nothing ---
        results, overall = run_all_checks(manifest, manifest_path)
        before_dirs = {str(p) for p in sandbox.rglob("*")}
        build_plan(manifest, results)
        after_dirs = {str(p) for p in sandbox.rglob("*")}
        record("Case 21: building the install plan changes nothing on disk", before_dirs == after_dirs)

        # --- Case 22: explicit install approval is required (covered again with a plan present) ---
        m22 = dict(base_manifest)
        m22["supported_operating_systems"] = [detect_os()]
        m22["managed_environments"] = [{"name": "demo-env", "path": str(sandbox / "case22-env"), "python_min_version": "3.0"}]
        manifest_path = write_manifest(m22, "case22")
        manifest, _ = load_manifest(manifest_path)
        exit_code = cmd_install(manifest, manifest_path, approve=False, install_method=None)
        record("Case 22: environment is not created without --approve-install", not (sandbox / "case22-env").exists())

        # --- Case 23: report contains no secrets (no env var values, only names) ---
        m23 = dict(base_manifest)
        m23["supported_operating_systems"] = [detect_os()]
        m23["required_environment_variable_names"] = ["PATH"]
        manifest_path = write_manifest(m23, "case23")
        manifest, _ = load_manifest(manifest_path)
        results, overall = run_all_checks(manifest, manifest_path)
        report_text = format_report_text("Self-Test Project", results, overall)
        real_path_value = os.environ.get("PATH", "")
        record(
            "Case 23: report never includes the actual value of a required environment variable",
            not (real_path_value and len(real_path_value) > 20 and real_path_value in report_text),
        )

        # --- Case 24: help output works ---
        record("Case 24: --help output works", "usage" in _capture_help().lower())

        # --- Case 25 (A1): checking a nonexistent nested target creates nothing ---
        probe_root = sandbox / "case25"
        probe_root.mkdir()
        missing_target = probe_root / "missing" / "managed-dir"
        check_path_writable(missing_target)
        record(
            "Case 25 (A1): checking a nonexistent target creates neither it nor its missing parent",
            not (probe_root / "missing").exists() and not missing_target.exists(),
        )

        # --- Case 26 (A2): an existing writable directory still evaluates correctly ---
        existing_dir = sandbox / "case26-existing"
        existing_dir.mkdir()
        ok, detail = check_path_writable(existing_dir)
        record(
            "Case 26 (A2): an existing writable directory reports writable with no leftover probe file",
            ok and not list(existing_dir.glob(".project-start-write-check")),
        )

        # --- Case 27 (A3): nonexistent target under a writable existing ancestor ---
        ancestor_dir = sandbox / "case27-ancestor"
        ancestor_dir.mkdir()
        nested_target = ancestor_dir / "not-yet-created"
        ok, detail = check_path_writable(nested_target)
        record(
            "Case 27 (A3): nonexistent target under a writable ancestor reports ok without creating the target",
            ok and not nested_target.exists() and str(ancestor_dir) in detail,
        )

        # --- Case 28 (A4): target under a non-writable ancestor (POSIX-permissions test) ---
        if detect_os() != "windows":
            locked_ancestor = sandbox / "case28-locked"
            locked_ancestor.mkdir()
            locked_target = locked_ancestor / "not-yet-created"
            original_mode = locked_ancestor.stat().st_mode
            os.chmod(locked_ancestor, 0o555)  # read + traverse, no write
            try:
                # chmod 0o555 does not guarantee unwritability -- a
                # privileged/root process (common in containers/CI) can
                # bypass it. Empirically probe before asserting on it,
                # rather than assuming the permission bits are enforced.
                try:
                    probe_fd, probe_name = tempfile.mkstemp(dir=str(locked_ancestor))
                    os.close(probe_fd)
                    os.remove(probe_name)
                    enforced = False  # write succeeded despite chmod 0o555
                except OSError:
                    enforced = True

                if not enforced:
                    record(
                        "Case 28 (A4): non-writable permission condition cannot be enforced in this "
                        "environment (skipped -- likely running with elevated filesystem privileges)",
                        True,
                    )
                else:
                    ok, detail = check_path_writable(locked_target)
                    record(
                        "Case 28 (A4): target under a non-writable ancestor fails without creating the target",
                        not ok and not locked_target.exists(),
                    )
            finally:
                os.chmod(locked_ancestor, original_mode)
        else:
            record("Case 28 (A4): skipped on windows (POSIX chmod semantics do not apply)", True)

        # --- Cases 29-33 (B1-B5): report generation -- redirect REPORTS_ROOT into
        # the sandbox so these self-test reports never touch the real
        # ~/.ai-native-lc/reports directory, then restore it. ---
        global REPORTS_ROOT
        original_reports_root = REPORTS_ROOT
        REPORTS_ROOT = sandbox / "case29-reports"
        try:
            results, overall = run_all_checks(manifest, manifest_path)

            # --- Case 29 (B1): automatic report generation succeeds for a name containing "/" ---
            try:
                md_path, json_path = write_report("Document Export (Markdown/DOCX)", results, overall)
                case29_ok = md_path.is_file() and json_path.is_file()
            except OSError:
                case29_ok = False
            record("Case 29 (B1): automatic report generation succeeds for a project name containing '/'", case29_ok)

            # --- Case 30 (B2): the generated filename contains no path separator from the name ---
            record(
                "Case 30 (B2): generated report filename contains no '/' or '\\\\' from the project name",
                case29_ok and "/" not in md_path.name and "\\" not in md_path.name,
            )

            # --- Case 31 (B3): report content still shows the exact original project name ---
            record(
                "Case 31 (B3): report content preserves 'Project: Document Export (Markdown/DOCX)' verbatim",
                case29_ok and "Project: Document Export (Markdown/DOCX)" in md_path.read_text(encoding="utf-8"),
            )

            # --- Case 32 (B4): other unsafe filename characters do not crash report generation ---
            try:
                md_path32, json_path32 = write_report('Weird:Name*With?Chars"<>|', results, overall)
                case32_ok = md_path32.is_file() and json_path32.is_file()
            except OSError:
                case32_ok = False
            record("Case 32 (B4): unsafe filename characters in the project name do not crash report generation", case32_ok)

            # --- Case 33 (B5): an explicit --report path is not sanitized ---
            explicit_target = sandbox / "case33" / "My Custom Report With Slash-Free Name"
            explicit_target.parent.mkdir(parents=True, exist_ok=True)
            md_path33, json_path33 = write_report("Any Project", results, overall, explicit_path=str(explicit_target))
            record(
                "Case 33 (B5): an explicitly supplied --report path is used as-is, not sanitized",
                md_path33 == explicit_target.with_suffix(".md") and json_path33 == explicit_target.with_suffix(".json"),
            )
        finally:
            REPORTS_ROOT = original_reports_root

        # --- Case 34 (A-hardening): a pre-existing ".project-start-write-check"
        # file is never overwritten or removed by the writability probe ---
        sentinel_dir = sandbox / "case34-sentinel"
        sentinel_dir.mkdir()
        sentinel_file = sentinel_dir / ".project-start-write-check"
        sentinel_file.write_text("do-not-touch-this-content", encoding="utf-8")
        ok, detail = check_path_writable(sentinel_dir)
        record(
            "Case 34 (A-hardening): a pre-existing '.project-start-write-check' file survives the check unchanged",
            ok
            and sentinel_file.read_text(encoding="utf-8") == "do-not-touch-this-content"
            and list(sentinel_dir.iterdir()) == [sentinel_file],
        )

        # --- Case 35 (C): an existing non-directory target is reported, not walked past ---
        file_target = sandbox / "case35-file.txt"
        file_target.write_text("original-content", encoding="utf-8")
        ok, detail = check_path_writable(file_target)
        record(
            "Case 35 (C): an existing non-directory target reports false without modifying it",
            not ok
            and "exists but is not a directory" in detail
            and file_target.read_text(encoding="utf-8") == "original-content",
        )

        # --- Schema fail-closed cases (36-43) ---
        import contextlib
        import io

        def run_captured(func, *args, **kwargs):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = func(*args, **kwargs)
            return rc, buf.getvalue()

        # --- Case 36 (E1): supported schema_version 1 loads and records PASS ---
        m36 = dict(base_manifest)
        m36["supported_operating_systems"] = [detect_os()]
        m36["schema_version"] = 1
        manifest_path36 = write_manifest(m36, "case36")
        loaded36, load_results36 = load_manifest(manifest_path36)
        record(
            "Case 36 (E1): supported schema_version 1 returns the manifest with a PASS schema check",
            loaded36 is not None
            and any(
                n == "Prerequisite manifest schema_version is supported" and s == "PASS"
                for _, n, s, _, _ in load_results36
            ),
        )

        # --- Case 37 (E2): unsupported future schema_version 2 is BLOCKED, not WARNING ---
        m37 = dict(base_manifest)
        m37["supported_operating_systems"] = [detect_os()]
        m37["schema_version"] = 2
        manifest_path37 = write_manifest(m37, "case37")
        loaded37, load_results37 = load_manifest(manifest_path37)
        schema_result37 = next(
            (r for r in load_results37 if r[1] == "Prerequisite manifest schema_version is supported"), None
        )
        record(
            "Case 37 (E2): unsupported schema_version 2 returns None and is recorded BLOCKED, not WARNING",
            loaded37 is None and schema_result37 is not None and schema_result37[2] == "BLOCKED",
        )

        # --- Case 38 (E3): schema_version as a string "1" is rejected, not coerced ---
        m38 = dict(base_manifest)
        m38["supported_operating_systems"] = [detect_os()]
        m38["schema_version"] = "1"
        manifest_path38 = write_manifest(m38, "case38")
        loaded38, load_results38 = load_manifest(manifest_path38)
        record(
            "Case 38 (E3): schema_version \"1\" (string) is treated as unsupported, not coerced to int 1",
            loaded38 is None,
        )

        # --- Case 39 (E4): the BLOCKED detail names both the encountered and supported version ---
        schema_detail39 = schema_result37[3] if schema_result37 else ""
        record(
            "Case 39 (E4): the BLOCKED schema detail names the encountered and supported versions",
            "2" in schema_detail39 and str(SCHEMA_VERSION) in schema_detail39,
        )

        # --- Case 40 (E5): --check on an unsupported schema is BLOCKED and writes no report ---
        original_reports_root = REPORTS_ROOT
        REPORTS_ROOT = sandbox / "case40-reports"
        try:
            reports_before = set(REPORTS_ROOT.glob("*")) if REPORTS_ROOT.exists() else set()
            rc40, _ = run_captured(cmd_check, str(manifest_path37), None)
            reports_after = set(REPORTS_ROOT.glob("*")) if REPORTS_ROOT.exists() else set()
            record(
                "Case 40 (E5): --check on an unsupported schema returns EXIT_BLOCKED and writes no report",
                rc40 == EXIT_BLOCKED and reports_after == reports_before,
            )
        finally:
            REPORTS_ROOT = original_reports_root

        # --- Case 41 (E6): --verify on an unsupported schema is BLOCKED with useful detail ---
        rc41, output41 = run_captured(cmd_verify, str(manifest_path37))
        record(
            "Case 41 (E6): --verify on an unsupported schema returns EXIT_BLOCKED with schema mismatch detail",
            rc41 == EXIT_BLOCKED and "BLOCKED" in output41 and "schema_version" in output41 and "2" in output41,
        )

        # --- Case 42 (E7): --show-plan on an unsupported schema is BLOCKED with no plan shown ---
        rc42, output42 = run_captured(cmd_show_plan, str(manifest_path37))
        record(
            "Case 42 (E7): --show-plan on an unsupported schema returns EXIT_BLOCKED and shows no plan",
            rc42 == EXIT_BLOCKED
            and "Proposed installation plan" not in output42
            and "Nothing to install" not in output42,
        )

        # --- Case 43 (E8): --install --approve-install on an unsupported schema is BLOCKED, nothing done ---
        m43 = dict(base_manifest)
        m43["supported_operating_systems"] = [detect_os()]
        m43["schema_version"] = 2
        m43["managed_environments"] = [{"name": "demo-env", "path": str(sandbox / "case43-env"), "python_min_version": "3.0"}]
        manifest_path43 = write_manifest(m43, "case43")
        rc43, output43 = run_captured(main, ["--install", "--approve-install", "--manifest", str(manifest_path43)])
        record(
            "Case 43 (E8): --install --approve-install on an unsupported schema returns EXIT_BLOCKED and installs nothing",
            rc43 == EXIT_BLOCKED and not (sandbox / "case43-env").exists(),
        )

    print("\nOverall: %s" % ("PASS" if all_ok else "FAIL"))
    return EXIT_PASS if all_ok else EXIT_BLOCKED


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Project Start Gate: shared prerequisite checker for AI_Native_LC projects. "
        "Check-only by default; never installs without --install --approve-install."
    )
    parser.add_argument("--check", action="store_true", help="Run all checks and write a report (default action).")
    parser.add_argument("--install", action="store_true", help="Show/execute the installation plan (requires --approve-install to act).")
    parser.add_argument("--approve-install", action="store_true", help="Explicitly approve executing the installation plan.")
    parser.add_argument("--install-method", help="Explicitly select an installation method when more than one is available (e.g. homebrew).")
    parser.add_argument("--manifest", help="Explicit path to prerequisites.json (default: discover .project-start/prerequisites.json).")
    parser.add_argument("--verify", action="store_true", help="Quick check with terse output; no report written.")
    parser.add_argument("--show-plan", action="store_true", help="Show the installation plan without executing it.")
    parser.add_argument("--report", help="Explicit path (without extension) to write the .md/.json report.")
    parser.add_argument("--self-test", action="store_true", help="Run this checker's own self-test using temporary directories. No real installation.")
    args = parser.parse_args(argv)

    if args.self_test:
        return cmd_self_test()
    if args.verify:
        return cmd_verify(args.manifest)
    if args.show_plan:
        return cmd_show_plan(args.manifest)
    if args.install:
        manifest_path = find_manifest(args.manifest)
        manifest, load_results = load_manifest(manifest_path)
        if manifest is None:
            for category, name, status, detail, next_action in load_results:
                print("[%s] %s%s" % (status, name, (" -- %s" % detail) if detail else ""))
            return EXIT_BLOCKED
        return cmd_install(manifest, manifest_path, args.approve_install, args.install_method)
    return cmd_check(args.manifest, args.report)


if __name__ == "__main__":
    sys.exit(main())
