"""Unit tests for init_engagement_workspace.py.

Every test uses a tempfile.TemporaryDirectory as an explicit --root/root=
value. None of these tests may touch a real My Work, customer project,
SharePoint/OneDrive location, or repository project workspace -- the
script only writes under projects_root, and projects_root is always the
tempdir here.
"""
import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "init_engagement_workspace.py"
spec = importlib.util.spec_from_file_location("init_engagement_workspace", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class SlugifyTests(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(mod.slugify("Acme Corp"), "acme-corp")

    def test_punctuation_and_extra_spaces_collapse(self):
        self.assertEqual(mod.slugify("  Multi   Space!! Co.  "), "multi-space-co")

    def test_underscore_and_case(self):
        self.assertEqual(mod.slugify("ALLCAPS_Name"), "allcaps-name")

    def test_empty_string_falls_back(self):
        self.assertEqual(mod.slugify(""), "engagement")

    def test_only_punctuation_falls_back(self):
        self.assertEqual(mod.slugify("!!!"), "engagement")


class WorkLayoutTests(unittest.TestCase):
    def test_creates_expected_tree_and_readmes(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td).resolve()
            result = mod.create_engagement_project(
                "Acme Corp", "Platform Rollout", root=root, layout=mod.LAYOUT_WORK
            )
            project_root = result["project_root"]

            self.assertEqual(result["layout"], mod.LAYOUT_WORK)
            self.assertEqual(project_root, root / "acme-corp--platform-rollout")

            for area in ("Inbox", "Sources", "Working", "Deliverables", "Context"):
                self.assertTrue((project_root / area).is_dir(), f"missing {area}")

            for area in ("Inbox", "Sources", "Working", "Deliverables"):
                self.assertTrue(
                    (project_root / area / "README.md").is_file(), f"missing {area}/README.md"
                )
            self.assertFalse((project_root / "Context" / "README.md").exists())

            self.assertTrue((project_root / "Working" / "handoffs").is_dir())
            identity_path = project_root / ".skillfoundry" / "project.json"
            self.assertTrue(identity_path.is_file(), "missing immutable project identity")
            self.assertTrue(str(result["project_id"]).startswith("sfp-"))
            self.assertEqual(result["identity_file"], identity_path)

            for category in mod.SOURCES_CATEGORIES:
                self.assertTrue((project_root / "Sources" / category).is_dir())
            for category in mod.DELIVERABLES_CATEGORIES:
                self.assertTrue((project_root / "Deliverables" / category).is_dir())

    def test_writes_all_context_files_with_substituted_frontmatter(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            result = mod.create_engagement_project(
                "Acme Corp", "Platform Rollout", root=root, layout=mod.LAYOUT_WORK
            )
            context_dir = result["context_dir"]
            expected_files = mod.build_context_files("Acme Corp", "Platform Rollout")

            self.assertEqual(len(expected_files), 13)
            self.assertEqual(result["created"], 13)
            self.assertEqual(result["skipped"], 0)

            for filename in expected_files:
                path = context_dir / filename
                self.assertTrue(path.is_file(), f"missing {filename}")
                text = path.read_text(encoding="utf-8")
                self.assertIn("**Customer:** Acme Corp", text)
                self.assertIn("**Initiative:** Platform Rollout", text)

    def test_idempotent_without_force_then_overwrites_with_force(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            first = mod.create_engagement_project(
                "Acme Corp", "Platform Rollout", root=root, layout=mod.LAYOUT_WORK
            )
            first_project_id = first["project_id"]

            second = mod.create_engagement_project(
                "Acme Corp", "Platform Rollout", root=root, layout=mod.LAYOUT_WORK
            )
            self.assertEqual(second["created"], 0)
            self.assertEqual(second["skipped"], 13)
            self.assertEqual(second["project_id"], first_project_id)

            third = mod.create_engagement_project(
                "Acme Corp", "Platform Rollout", root=root, layout=mod.LAYOUT_WORK, force=True
            )
            self.assertEqual(third["created"], 13)
            self.assertEqual(third["skipped"], 0)
            self.assertEqual(
                third["project_id"],
                first_project_id,
                "--force must never replace immutable project identity",
            )


class LegacyLayoutTests(unittest.TestCase):
    def test_legacy_without_root_raises_value_error(self):
        with self.assertRaises(ValueError):
            mod.create_engagement_project(
                "Acme Corp", "Platform Rollout", root=None, layout=mod.LAYOUT_LEGACY
            )

    def test_legacy_with_root_creates_flat_layout_only(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            result = mod.create_engagement_project(
                "Acme Corp", "Platform Rollout", root=root, layout=mod.LAYOUT_LEGACY
            )
            project_root = result["project_root"]

            self.assertEqual(result["layout"], mod.LAYOUT_LEGACY)
            self.assertEqual(result["context_dir"], project_root)

            for directory in ("meetings", "workshops", "sources", "deliverables"):
                self.assertTrue((project_root / directory).is_dir(), f"missing {directory}")

            # Work-area (capitalized) tree must not be created under legacy layout.
            # Compare against the actual directory listing (case-sensitive) rather
            # than Path.exists(), which is case-insensitive on default macOS/Windows
            # filesystems and would otherwise match the lowercase legacy dirs above.
            entries = set(p.name for p in project_root.iterdir())
            for area in ("Inbox", "Sources", "Working", "Deliverables", "Context"):
                self.assertNotIn(area, entries, f"unexpected {area}")

            # Context files land directly in project_root, not a Context/ subfolder.
            self.assertTrue((project_root / "00-engagement-charter.md").is_file())
            self.assertEqual(result["created"], 13)


if __name__ == "__main__":
    unittest.main()
