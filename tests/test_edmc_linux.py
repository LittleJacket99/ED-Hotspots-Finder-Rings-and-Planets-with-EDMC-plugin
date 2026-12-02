import json
import os
from contextlib import closing
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from edmc_plugin.EDHF_Alliance_Community_Deposits import api_credentials
from edmc_plugin.EDHF_Alliance_Community_Deposits import sync_state_lock


class SecretToolTests(unittest.TestCase):
    def test_secret_only_travels_through_stdin(self):
        target = api_credentials._target("Fixture")
        with patch.object(api_credentials.subprocess, "run") as run:
            run.return_value = subprocess.CompletedProcess([], 0, "", "")
            api_credentials._secret_tool("store", target, "synthetic-secret")
            command = run.call_args.args[0]
            self.assertNotIn("synthetic-secret", command)
            self.assertEqual(run.call_args.kwargs["input"], "synthetic-secret")
            run.return_value = subprocess.CompletedProcess([], 0, "synthetic-secret", "")
            self.assertEqual(api_credentials._secret_tool("lookup", target), "synthetic-secret")

    def test_missing_entry_and_unavailable_keyring(self):
        target = api_credentials._target("Fixture")
        with patch.object(api_credentials.subprocess, "run") as run:
            run.return_value = subprocess.CompletedProcess([], 1, "", "")
            self.assertIsNone(api_credentials._secret_tool("lookup", target))
            run.return_value.stderr = "internal diagnostic"
            with self.assertRaisesRegex(OSError, "keyring unavailable"):
                api_credentials._secret_tool("lookup", target)
            run.side_effect = subprocess.TimeoutExpired(["secret-tool"], 15)
            with self.assertRaisesRegex(OSError, "keyring unavailable"):
                api_credentials._secret_tool("store", target, "synthetic-secret")
            run.side_effect = FileNotFoundError()
            with self.assertRaisesRegex(OSError, "libsecret-tools"):
                api_credentials._secret_tool("lookup", target)


@unittest.skipUnless(sys.platform == "linux", "Linux flock")
class LinuxStateTests(unittest.TestCase):
    def test_flock_reentry_timeout_and_release_across_processes(self):
        child = (
            "from pathlib import Path; import sys; "
            "from edmc_plugin.EDHF_Alliance_Community_Deposits.sync_state_lock import linux_file_lock\n"
            "try:\n"
            "    with linux_file_lock(Path(sys.argv[1]), 80): pass\n"
            "except TimeoutError: sys.exit(12)\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sync.lock"
            def child_status():
                return subprocess.run([sys.executable, "-c", child, str(path)], timeout=5).returncode
            with sync_state_lock.linux_file_lock(path):
                with sync_state_lock.linux_file_lock(path, 0):
                    self.assertEqual(child_status(), 12)
            self.assertEqual(child_status(), 0)
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)

    def test_xdg_state_requires_absolute_path(self):
        with patch.dict(os.environ, XDG_STATE_HOME="/tmp/synthetic-state"):
            self.assertEqual(sync_state_lock.linux_state_dir(), Path("/tmp/synthetic-state/HotspotsFinder"))
        with patch.dict(os.environ, XDG_STATE_HOME="relative"):
            self.assertEqual(sync_state_lock.linux_state_dir(), Path.home() / ".local/state/HotspotsFinder")


    def test_confirm_rejects_changed_bookmarks_or_database(self):
        from edmc_plugin.EDHF_Alliance_Community_Deposits import rhinospotter_client as client

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            first, second = root / "first.db", root / "second.db"
            bookmark = dict(
                commander="Fixture", system="Sol", planet_name="Earth",
                longitude=2.0, latitude=1.0, commodity="Tritium", amount="High",
                planet_radius=2000000, marked_at="2026-01-01T00:00:00Z",
            )
            for path in (first, second):
                with closing(sqlite3.connect(path)) as db, db:
                    db.execute("CREATE TABLE bookmarks(id INTEGER PRIMARY KEY, data TEXT)")
                    db.execute("INSERT INTO bookmarks VALUES(1, ?)", (json.dumps(bookmark),))
            with (
                patch.dict(os.environ, XDG_STATE_HOME=directory),
                patch.object(client, "SYNC_STATE_PATH", root / "state.json"),
                patch.object(client, "credential_configured", return_value=True),
                patch.object(client, "_execute_sync_plan") as upload,
            ):
                plan = client.preview_sync(root, commander="Fixture", sqlite_path=first)
                self.assertEqual(plan["new"], 1)
                self.assertTrue(client.confirm_sync(
                    root, commander="Fixture", sqlite_path=second, expected_snapshot=plan["snapshot"],
                )["stale"])
                with closing(sqlite3.connect(first)) as db, db:
                    db.execute("UPDATE bookmarks SET data=?", (json.dumps({**bookmark, "amount": "Low"}),))
                self.assertTrue(client.confirm_sync(
                    root, commander="Fixture", sqlite_path=first, expected_snapshot=plan["snapshot"],
                )["stale"])
                upload.assert_not_called()
