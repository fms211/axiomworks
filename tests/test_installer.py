"""Exercise real installation boundaries without changing the active account."""

import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("aw_setup", ROOT / "installer/install.py")
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)


class InstallerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.profile = self.root / "trial space"
        self.state = self.profile / ".codex/axiomworks"
        self.relative = Path(".agents/skills/axiomworks/SKILL.md")
        self.coordinator = self.profile / self.relative
        self.groups = list(setup.PREFIXES)

    def manage(self, action, only=None):
        return setup.run(action, self.profile, [only] if only else self.groups)

    def test_plan_readonly_and_external_owner(self):
        self.manage("plan")
        self.assertFalse(self.profile.exists())
        self.coordinator.parent.mkdir(parents=True)
        self.coordinator.write_text("existing", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Preserving"):
            self.manage("install")
        self.assertEqual(self.coordinator.read_text(), "existing")
        self.assertFalse((self.profile / ".codex/agents").exists())

    def test_install_idempotent_rollback_upgrade_and_dirty_exit(self):
        self.manage("install")
        before = self.coordinator.read_bytes()
        self.manage("install")
        self.assertFalse(any(self.state.glob("change-*/pending.json")))
        ledger = json.loads((self.state / "skills.json").read_text())
        self.assertNotIn("previous", ledger)
        changed = self.root / "sample"
        shutil.copytree(setup.SKILLS, changed)
        update = changed / "axiomworks/SKILL.md"
        update.write_bytes(before + b"\nTest release.\n")
        with patch.object(setup, "SKILLS", changed), patch.object(setup, "VERSION", "1.0.0-test.2"):
            self.manage("upgrade")
            self.assertEqual(self.coordinator.read_bytes(), update.read_bytes())
            self.manage("rollback")
            self.assertEqual(self.coordinator.read_bytes(), before)
        self.coordinator.write_text("human edit", encoding="utf-8")
        for op in ("upgrade", "rollback", "uninstall"):
            with self.assertRaisesRegex(ValueError, "Preserving"):
                self.manage(op)
        self.assertEqual(self.coordinator.read_text(), "human edit")
        self.coordinator.write_bytes(before)
        self.manage("uninstall")
        self.assertFalse(self.coordinator.exists())
        self.manage("rollback")
        self.assertEqual(self.coordinator.read_bytes(), before)

    def test_recover_interrupted_multigroup_change(self):
        fn = setup.save_json
        counter = 0

        def fail_once(path, data):
            nonlocal counter
            if path.name == "agents.json" and counter == 0:
                counter += 1
                raise OSError("simulated")
            fn(path, data)

        with patch.object(setup, "save_json", fail_once):
            with self.assertRaisesRegex(OSError, "simulated"):
                self.manage("install")
        self.assertEqual(counter, 1)
        self.assertFalse(self.coordinator.exists())
        self.assertFalse((self.state / "pending.json").exists())
        self.manage("install")
        self.assertTrue(self.coordinator.is_file())

    def test_no_snapshots_rollback(self):
        self.manage("install", "agents")
        before = len(list((self.profile / ".codex/agents").glob("aw-*.toml")))
        self.assertEqual(before, 15)
        with self.assertRaisesRegex(ValueError, "no previous"):
            self.manage("rollback", "agents")
        self.assertFalse(self.coordinator.exists())
        self.assertEqual(len(list((self.profile / ".codex/agents").glob("*.toml"))), before)
        self.manage("uninstall", "agents")

    def test_foreign_copy_survives_rollback(self):
        self.manage("install", "agents")
        agent = self.profile / ".codex/agents/aw-visualization-engineer.toml"
        original = agent.read_bytes()
        self.manage("uninstall", "agents")
        for contents in (original, b"external profile"):
            agent.write_bytes(contents)
            with self.assertRaisesRegex(ValueError, "existing file"):
                self.manage("rollback", "agents")
            self.assertEqual(agent.read_bytes(), contents)
            self.assertFalse((self.state / "pending.json").exists())
            self.assertTrue(self.manage("status", "agents")[0]["conflicts"])

    def test_manifest_paths_stay_local(self):
        self.state.mkdir(parents=True)
        file = self.root / "unrelated"
        file.write_bytes(b"personal")
        (self.state / "agents.json").write_text(
            json.dumps({"entries": {"../../unrelated": "0" * 64}})
        )
        with self.assertRaisesRegex(ValueError, "Invalid"):
            self.manage("uninstall", "agents")
        self.assertEqual(file.read_bytes(), b"personal")
