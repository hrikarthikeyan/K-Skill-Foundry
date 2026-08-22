#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import sf_upgrade as up


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class UpgradeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.project = self.root / "project"
        self.project.mkdir()
        self.bundle = self.root / "bundle"
        (self.bundle / "payload").mkdir(parents=True)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def make_release(self, *, version: str = "1.0.0", central: bytes = b"central-v1\n",
                     project_owned: bytes = b"project-seed\n", include_project: bool = True) -> Path:
        (self.bundle / "payload/central.txt").write_bytes(central)
        files = [
            {
                "source": "payload/central.txt",
                "target": ".cursor/rules/central.txt",
                "ownership": "central-managed",
                "sha256": digest(central),
            }
        ]
        if include_project:
            (self.bundle / "payload/project.md").write_bytes(project_owned)
            files.append(
                {
                    "source": "payload/project.md",
                    "target": "project/notes.md",
                    "ownership": "project-owned",
                    "sha256": digest(project_owned),
                }
            )
        manifest = {
            "schema_version": 1,
            "release_id": "demo-" + version,
            "component_id": "demo",
            "version": version,
            "files": files,
        }
        (self.bundle / "release.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        return self.bundle

    def test_initial_apply_and_project_owned_preserved_on_upgrade(self) -> None:
        rel1 = up.load_release(self.make_release())
        plan, backup = up.apply_release(rel1, self.project, dry_run=False)
        self.assertIsNotNone(backup)
        self.assertEqual({p.action for p in plan}, {"create", "seed-project-owned"})
        self.assertEqual((self.project / ".cursor/rules/central.txt").read_bytes(), b"central-v1\n")
        self.assertEqual((self.project / "project/notes.md").read_bytes(), b"project-seed\n")
        self.assertTrue(up.state_path(self.project, "demo").is_file())

        (self.project / "project/notes.md").write_text("consultant-owned change\n", encoding="utf-8")
        rel2 = up.load_release(self.make_release(version="1.1.0", central=b"central-v2\n",
                                                project_owned=b"new seed should not win\n"))
        plan2, _ = up.apply_release(rel2, self.project, dry_run=False)
        by_target = {p.target: p.action for p in plan2}
        self.assertEqual(by_target[".cursor/rules/central.txt"], "update")
        self.assertEqual(by_target["project/notes.md"], "preserve-project-owned")
        self.assertEqual((self.project / ".cursor/rules/central.txt").read_bytes(), b"central-v2\n")
        self.assertEqual((self.project / "project/notes.md").read_text(encoding="utf-8"), "consultant-owned change\n")

    def test_modified_central_file_blocks_upgrade(self) -> None:
        up.apply_release(up.load_release(self.make_release()), self.project, dry_run=False)
        target = self.project / ".cursor/rules/central.txt"
        target.write_text("local edit\n", encoding="utf-8")
        rel2 = up.load_release(self.make_release(version="1.1.0", central=b"central-v2\n"))
        plan, _ = up.build_plan(rel2, self.project)
        self.assertIn("conflict-project-modified", [p.action for p in plan])
        before = target.read_text(encoding="utf-8")
        with self.assertRaises(up.UpgradeError):
            up.apply_release(rel2, self.project, dry_run=False)
        self.assertEqual(target.read_text(encoding="utf-8"), before)

    def test_unmanaged_existing_central_file_is_conflict(self) -> None:
        target = self.project / ".cursor/rules/central.txt"
        target.parent.mkdir(parents=True)
        target.write_text("existing unmanaged\n", encoding="utf-8")
        release = up.load_release(self.make_release())
        plan, _ = up.build_plan(release, self.project)
        self.assertEqual({p.action for p in plan if p.target == ".cursor/rules/central.txt"},
                         {"conflict-unmanaged-existing"})

    def test_dry_run_writes_nothing(self) -> None:
        release = up.load_release(self.make_release())
        plan, backup = up.apply_release(release, self.project, dry_run=True)
        self.assertIsNone(backup)
        self.assertTrue(any(p.writes_content for p in plan))
        self.assertFalse((self.project / ".cursor").exists())
        self.assertFalse((self.project / ".skillfoundry").exists())
        self.assertFalse((self.project / ".sf-upgrade-backup").exists())

    def test_rollback_restores_previous_files_and_state(self) -> None:
        rel1 = up.load_release(self.make_release())
        up.apply_release(rel1, self.project, dry_run=False)
        original_state = up.state_path(self.project, "demo").read_bytes()
        rel2 = up.load_release(self.make_release(version="1.1.0", central=b"central-v2\n"))
        _plan, backup = up.apply_release(rel2, self.project, dry_run=False)
        self.assertEqual((self.project / ".cursor/rules/central.txt").read_bytes(), b"central-v2\n")
        self.assertIsNotNone(backup)
        up.rollback(self.project, backup)
        self.assertEqual((self.project / ".cursor/rules/central.txt").read_bytes(), b"central-v1\n")
        self.assertEqual(up.state_path(self.project, "demo").read_bytes(), original_state)

    def test_hash_mismatch_is_rejected(self) -> None:
        self.make_release()
        data = json.loads((self.bundle / "release.json").read_text(encoding="utf-8"))
        data["files"][0]["sha256"] = "0" * 64
        (self.bundle / "release.json").write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaises(up.UpgradeError):
            up.load_release(self.bundle)

    def test_path_traversal_and_git_target_are_rejected(self) -> None:
        self.make_release()
        for bad in ("../escape.txt", ".git/config"):
            data = json.loads((self.bundle / "release.json").read_text(encoding="utf-8"))
            data["files"][0]["target"] = bad
            (self.bundle / "release.json").write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(up.UpgradeError):
                up.load_release(self.bundle)
            self.make_release()

    def test_symlinked_internal_state_or_backup_path_is_rejected(self) -> None:
        outside = self.root / "outside"
        outside.mkdir()
        try:
            (self.project / ".skillfoundry").symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks unavailable")
        release = up.load_release(self.make_release())
        with self.assertRaises(up.UpgradeError):
            up.apply_release(release, self.project, dry_run=False)

    def test_release_cannot_silently_drop_previous_central_path(self) -> None:
        up.apply_release(up.load_release(self.make_release(include_project=False)), self.project, dry_run=False)
        # A v2 manifest with only a different central path would orphan the prior one.
        new_data = b"x\n"
        (self.bundle / "payload/other.txt").write_bytes(new_data)
        manifest = {
            "schema_version": 1,
            "release_id": "demo-2.0.0",
            "component_id": "demo",
            "version": "2.0.0",
            "files": [{"source": "payload/other.txt", "target": ".cursor/rules/other.txt",
                       "ownership": "central-managed", "sha256": digest(new_data)}],
        }
        (self.bundle / "release.json").write_text(json.dumps(manifest), encoding="utf-8")
        with self.assertRaises(up.UpgradeError):
            up.build_plan(up.load_release(self.bundle), self.project)


if __name__ == "__main__":
    unittest.main(verbosity=2)
