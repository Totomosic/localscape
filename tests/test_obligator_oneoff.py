import socket
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import obligator_cache as oc


class OneOffTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.server = Path(self.tmp.name) / "upstream/rsmod"
        self.root = self.server / ".data/cache"
        self.root.mkdir(parents=True)
        (self.server / ".data/symbols").mkdir()
        (self.server / ".data/symbols/obj.sym").write_text("1\ttest\n")
        self.disk(self.root / "vanilla", b"base")
        self.source = Path(self.tmp.name) / "source"
        self.disk(self.source, b"donor")
        (self.root / "xteas.json").write_text("[]")
        subprocess.run(["git", "init", "-q", str(self.server)], check=True)
        subprocess.run(["git", "-C", str(self.server), "-c", "user.name=Test",
                        "-c", "user.email=test@example.invalid", "commit", "-q",
                        "--allow-empty", "-m", "fixture"], check=True)
        self.count = 0
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            self.port = s.getsockname()[1]

    @staticmethod
    def disk(d, payload):
        d.mkdir(parents=True, exist_ok=True)
        (d / "main_file_cache.dat2").write_bytes(payload)
        (d / "main_file_cache.idx255").write_bytes(b"index")

    def build(self, _server, work, _source):
        self.count += 1
        cache = work / ".data/cache"
        for n in oc.OUTPUT:
            self.disk(cache / n, str(self.count).encode())
        (cache / oc.OUTPUT[0] / oc.MARKER).write_text("rev233/obligator-v1\n")

    def runit(self, **opts):
        return oc.prepare(self.server, self.source, self.port, builder=self.build, **opts)

    def test_dry_run_and_invalid_input_are_read_only(self):
        before = list(self.root.iterdir())
        self.assertIn("Would import", self.runit(dry=True))
        self.assertEqual(list(self.root.iterdir()), before)
        self.assertEqual(self.count, 0)
        (self.source / "main_file_cache.idx255").unlink()
        with self.assertRaisesRegex(ValueError, "Missing cache data"):
            self.runit()
        self.assertEqual(list(self.root.iterdir()), before)

    def test_actually_matches_and_detects_corruption_or_changed_source_and_force(self):
        self.runit()
        self.assertIn("Already prepared", self.runit())
        self.assertEqual(self.count, 1)
        (self.root / "js5/main_file_cache.dat2").write_bytes(b"X")
        self.runit()
        (self.source / "main_file_cache.dat2").write_bytes(b"other")
        self.runit()
        self.runit(force=True)
        self.assertEqual(self.count, 4)
        self.assertEqual((self.root / "vanilla/main_file_cache.dat2").read_bytes(), b"base")

    def test_combined_upgrade_is_distinct_rolls_back_and_preserves_legacy_opt_in(self):
        self.runit()
        old_hash = oc.outputs(self.root)
        old_state = (self.root / oc.STATE).read_bytes()

        def full_build(*args):
            self.build(*args)
            cache = args[1] / ".data/cache"
            (cache / oc.OUTPUT[0] / oc.ITEM_MARKER).write_text(oc.ITEM_VERSION)

        def upgrade(**kw):
            return oc.prepare(self.server, self.source, self.port, full=True, builder=full_build, **kw)

        self.assertIn("Would import", upgrade(dry=True))
        self.assertEqual((self.root / oc.STATE).read_bytes(), old_state)
        self.assertIn("Prepared item caches", upgrade())
        self.assertEqual(self.count, 2)
        self.assertIn("Already prepared", upgrade())
        with self.assertRaisesRegex(ValueError, "deliberate downgrade"):
            self.runit()
        self.assertEqual(self.count, 2)
        self.assertIn("Restored prior", upgrade(rollback=True))
        self.assertEqual((self.root / oc.STATE).read_bytes(), old_state)
        self.assertEqual(oc.outputs(self.root), old_hash)
        self.assertFalse((self.root / oc.OUTPUT[0] / oc.ITEM_MARKER).exists())
        self.assertIn("Already prepared", self.runit())

    def test_combined_mode_does_not_promote_old_marker_only(self):
        self.runit()
        old = (self.root / oc.STATE).read_bytes()
        with self.assertRaises(FileNotFoundError):
            self.runit(full=True)
        self.assertEqual((self.root / oc.STATE).read_bytes(), old)

    def test_stop_guard_and_lock(self):
        with socket.socket() as s:
            s.bind(("127.0.0.1", self.port))
            s.listen()
            with self.assertRaisesRegex(ValueError, "port"):
                self.runit()
        with oc.exclusive(self.root, self.port):
            with self.assertRaisesRegex(ValueError, "already running"):
                self.runit()
        self.assertEqual(self.count, 0)

    def test_failed_staging_keeps_old_cache(self):
        self.disk(self.root / "game", b"prior")
        def broken(*args):
            self.build(*args)
            raise RuntimeError("packer failed")
        with self.assertRaisesRegex(RuntimeError, "packer failed"):
            oc.prepare(self.server, self.source, self.port, builder=broken)
        self.assertEqual((self.root / "game/main_file_cache.dat2").read_bytes(), b"prior")
        self.assertFalse((self.root / oc.JOURNAL).exists())
        self.assertFalse((self.root / oc.STATE).exists())

    def test_rollback_and_interrupted_promotion(self):
        self.disk(self.root / "game", b"prior")
        self.runit()
        self.assertIn("Would restore", self.runit(dry=True, rollback=True))
        self.runit(rollback=True)
        self.assertEqual((self.root / "game/main_file_cache.dat2").read_bytes(), b"prior")
        self.assertFalse((self.root / "obligator-233").exists())
        self.assertFalse((self.root / oc.STATE).exists())
        # Simulate process death between moving the old directory and installing the new one.
        token = "a" * 32
        folder = oc.backup_dir(self.root, token)
        folder.mkdir(parents=True)
        oc.save(folder / "manifest.json", {"previous": ["game"]})
        oc.save(self.root / oc.JOURNAL, {"backup": token})
        (self.root / "game").rename(folder / "game")
        with self.assertRaisesRegex(ValueError, "Interrupted"):
            self.runit()
        self.runit(rollback=True)
        self.assertEqual((self.root / "game/main_file_cache.dat2").read_bytes(), b"prior")

    def test_promotion_failure_restores_all_old_outputs(self):
        self.disk(self.root / "game", b"prior")
        rename = Path.rename
        def interrupt(path, target):
            if path.name == "enriched" and ".obligator-work-" in str(path):
                raise OSError("simulated rename failure")
            return rename(path, target)
        with patch.object(Path, "rename", interrupt), self.assertRaises(OSError):
            self.runit()
        self.assertEqual((self.root / "game/main_file_cache.dat2").read_bytes(), b"prior")
        self.assertFalse((self.root / oc.STATE).exists())
        self.assertFalse((self.root / oc.JOURNAL).exists())
        self.assertFalse((self.root / "obligator-233").exists())

    def test_normal_setup_and_deploy_do_not_call_this_script(self):
        workspace = Path(__file__).resolve().parents[1]
        for p in [workspace / "tools/dev.py", workspace / "tools/tmux.sh", *workspace.glob("deploy/*.sh")]:
            self.assertNotIn("prepare-obligator-cache", p.read_text())
