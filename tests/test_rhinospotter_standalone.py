"""Offline tests for the shared Standalone source and both sync entry points."""

import json
import os
import sqlite3
import tempfile
import unittest
from contextlib import ExitStack, closing, nullcontext
from pathlib import Path
from unittest.mock import patch

import rhinospotter_sync as finder
import rhinospotter_sync_service as service
from edmc_plugin.EDHF_Alliance_Community_Deposits import rhinospotter_client as edmc
from edmc_plugin.EDHF_Alliance_Community_Deposits import rhinospotter_source as source
from edmc_plugin.EDHF_Alliance_Community_Deposits.sync_plan import record_fingerprint


ROOT = Path(__file__).resolve().parents[1]
DEPLETED = "2026-01-03T00:00:00Z"
EDITED = "2026-02-20T01:00:00+01:00"
BOOKMARK = dict(
    commander="Fixture", system="Sol", planet_name="Earth", longitude=2.0,
    latitude=1.0, commodity="Tritium", amount="High", planet_radius=2000000,
    marked_at="2026-01-01T00:00:00Z", updated_at=EDITED,
    system_address=42, body_id=7,
)


class StandaloneSyncTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        temp = stack.enter_context(tempfile.TemporaryDirectory(dir=ROOT))
        self.root = Path(temp)
        self.db = self.root / "RhinoSpotter" / "db" / "rhinospotter.db"
        self.db.parent.mkdir(parents=True)
        self.plugin_dir = self.root / "EDMC Plugins" / "Community"
        self.api = self.plugin_dir.parent / "RhinoSpotter" / "rs_api.py"
        self.api.parent.mkdir(parents=True)
        self.cache = self.root / "cache.json"
        local_app_data = os.environ.get("LOCALAPPDATA")
        if local_app_data is None:
            stack.callback(os.environ.pop, "LOCALAPPDATA", None)
        else:
            stack.callback(os.environ.__setitem__, "LOCALAPPDATA", local_app_data)
        os.environ["LOCALAPPDATA"] = str(self.root)
        for module in (service, finder, edmc):
            stack.enter_context(patch.object(module, "sync_state_mutex", return_value=nullcontext()))
        for module in (finder, edmc):
            stack.enter_context(patch.object(module, "SYNC_STATE_PATH", self.cache))
        for module in (service, edmc):
            stack.enter_context(patch.object(module, "credential_configured", return_value=True))
            stack.enter_context(patch.object(module, "get_api_key", return_value="synthetic"))
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.execute("CREATE TABLE bookmarks(id INTEGER PRIMARY KEY, depleted_at TEXT, data TEXT)")
        self.write(BOOKMARK)

    def write(self, record):
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.execute(
                "INSERT OR REPLACE INTO bookmarks VALUES (1, ?, ?)",
                (record.get("depleted_at"), json.dumps(record)),
            )

    def preview(self):
        return edmc.preview_sync(self.plugin_dir, commander="Fixture")

    def seed_depletion(self):
        old = source.normalize_record({**BOOKMARK, "source_record_id": 1, "depleted_at": DEPLETED})
        finder.save_sync_state_entry("sqlite", self.db, {
            "fingerprints": {"id:1": record_fingerprint(old)},
            "depletion_states": {"id:1": DEPLETED},
        })

    def test_api_priority_including_empty_incompatible_and_failing_api(self):
        self.assertEqual(self.preview()["source_type"], "sqlite")
        for code, error in (
            ("SCHEMA = 1\ndef bookmarks(): return []\n", None),
            ("SCHEMA = 2\n", "Unsupported RhinoSpotter API schema"),
            ("SCHEMA = 1\ndef bookmarks(): raise RuntimeError('fixture failure')\n", "fixture failure"),
        ):
            with self.subTest(error=error):
                self.api.write_text(code, encoding="utf-8")
                with patch.object(edmc, "load_database") as sqlite:
                    if error:
                        with self.assertRaisesRegex(edmc.RhinoSpotterError, error):
                            self.preview()
                    else:
                        result = self.preview()
                        self.assertEqual((result["source_type"], result["records_found"]), ("rs_api", 0))
                    sqlite.assert_not_called()

    def test_edit_reactivation_and_cache_after_rejected_then_accepted_receipt(self):
        self.seed_depletion()
        api_state = {"fingerprints": {"id:1": "previous-api-fingerprint"}}
        edmc._save_sync_state_entry(self.api, api_state)
        plan = self.preview()
        outgoing = plan["pending"][0]["record"]
        finder_plan = service.preview_sync(self.db, commander="Fixture")
        self.assertEqual(finder_plan["pending"], plan["pending"])
        self.assertEqual(plan["modified"], 1)
        self.assertIsNone(outgoing["depleted_at"])
        self.assertEqual(outgoing["updated_at"], EDITED)
        self.assertEqual((outgoing["system_address"], outgoing["body_id"]), (42, 7))
        report_id = outgoing["report_id"]
        rejection = dict(ok=False, report_id=report_id, error_code="STALE_UPDATE", error="Fixture")
        receipt = dict(ok=True, report_id=report_id, action="updated_report")

        def confirm(result, preview):
            with patch.object(edmc, "send_deposit_batch", return_value={
                "status": "ok", "received": 1, "results": [result],
            }) as send:
                edmc.confirm_sync(self.plugin_dir, commander="Fixture", expected_snapshot=preview["snapshot"])
            send.assert_called_once()

        confirm(rejection, plan)
        self.assertEqual(finder.get_sync_state_entry("sqlite", self.db)["depletion_states"]["id:1"], DEPLETED)
        self.assertEqual(self.preview()["skipped_reports"][0]["error_code"], "STALE_UPDATE")
        self.write({**BOOKMARK, "updated_at": "2026-02-21T00:00:00Z"})
        confirm(receipt, self.preview())
        self.assertIsNone(finder.get_sync_state_entry("sqlite", self.db)["depletion_states"]["id:1"])
        self.assertEqual(edmc._get_sync_state_entry(self.api), api_state)
        self.assertEqual(self.preview()["unchanged"], 1)

    def test_reset_or_ambiguous_clear_is_skipped(self):
        self.seed_depletion()
        for change in (
            {"updated_at": None}, {"updated_at": DEPLETED}, {"updated_at": "2026-01-02T00:00:00Z"},
            {"amount": None}, {"amount": "Depleted"},
            {"regrown": [{"depleted_at": DEPLETED, "regrown_at": "2026-02-20T00:00:00Z"}]},
            {"regrown": [{"depleted_at": DEPLETED, "regrown_at": "2026-02-16T00:00:00Z"}]},
        ):
            with self.subTest(change=change):
                self.write({**BOOKMARK, **change})
                plan = self.preview()
                self.assertEqual(plan["pending"], [])
                self.assertEqual(plan["skipped_reports"][0]["error_code"], "ACTIVE_TRANSITION_UNVERIFIABLE")

        self.write(BOOKMARK)
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.execute("UPDATE bookmarks SET depleted_at = ?", (DEPLETED,))
        self.assertEqual(self.preview()["pending"], [])

    def test_confirmed_legacy_payload_without_depletion_does_not_hide_reactivation(self):
        self.seed_depletion()
        state = finder.get_sync_state_entry("sqlite", self.db)
        active = source.load_database(self.db)["records"][0]
        # Older Finder builds could obtain a receipt for the active-looking
        # payload while leaving the confirmed depletion intact on the server.
        state["fingerprints"]["id:1"] = record_fingerprint(active)
        finder.save_sync_state_entry("sqlite", self.db, state)
        plan = self.preview()
        self.assertEqual(plan["modified"], 1)
        self.assertIsNone(plan["pending"][0]["record"]["depleted_at"])

    def test_confirmation_rechecks_records_source_and_commander(self):
        plan = self.preview()
        self.assertNotIn("depleted_at", plan["pending"][0]["record"])
        self.assertFalse(self.cache.exists())
        with patch.object(edmc, "send_deposit_batch") as send:
            self.write({**BOOKMARK, "rigs": 2})
            result = edmc.confirm_sync(self.plugin_dir, commander="Fixture", expected_snapshot=plan["snapshot"])
            self.assertTrue(result["stale"])
            plan = self.preview()
            self.api.write_text("SCHEMA = 1\ndef bookmarks(): return []\n", encoding="utf-8")
            result = edmc.confirm_sync(self.plugin_dir, commander="Fixture", expected_snapshot=plan["snapshot"])
            self.assertTrue(result["stale"])
            self.api.unlink()
            mismatched = edmc.preview_sync(self.plugin_dir, commander="Other")
            self.assertTrue(mismatched["confirm_blocked"])
            with self.assertRaisesRegex(edmc.RhinoSpotterError, "does not match"):
                edmc.confirm_sync(self.plugin_dir, commander="Other", expected_snapshot=mismatched["snapshot"])
        send.assert_not_called()

    def test_reader_keeps_wal_updates_and_does_not_change_database(self):
        with closing(sqlite3.connect(self.db)) as writer:
            writer.execute("PRAGMA journal_mode=WAL")
            writer.execute("INSERT INTO bookmarks VALUES (2, NULL, ?)", (json.dumps(BOOKMARK),))
            writer.commit()
            wal = self.db.with_name(self.db.name + "-wal")
            before = self.db.read_bytes(), wal.read_bytes()
            self.assertEqual(service.inspect_source(self.db)["records_found"], 2)
            self.assertEqual(self.preview()["records_found"], 2)
            self.assertEqual((self.db.read_bytes(), wal.read_bytes()), before)
            with closing(sqlite3.connect(self.db.as_uri() + "?mode=ro", uri=True)) as reader:
                with self.assertRaisesRegex(sqlite3.OperationalError, "readonly"):
                    reader.execute("DELETE FROM bookmarks")

    def test_legacy_schema_and_escaped_path_are_readable(self):
        legacy = self.root / "legacy #?.db".replace("?", "%")
        with closing(sqlite3.connect(legacy)) as conn, conn:
            conn.execute("CREATE TABLE bookmarks(id INTEGER PRIMARY KEY, data TEXT)")
            conn.execute("INSERT INTO bookmarks VALUES (1, ?), (2, 'invalid')", (json.dumps(BOOKMARK),))
        with patch("sys.stderr"):
            loaded = finder.load_rhinospotter_records(legacy)
        self.assertEqual((loaded["records_found"], loaded["read_errors"]), (2, 1))
        self.assertEqual(loaded["sqlite_regrown"], {})
        self.assertEqual(loaded["deposits"][0]["source_record_id"], 1)
