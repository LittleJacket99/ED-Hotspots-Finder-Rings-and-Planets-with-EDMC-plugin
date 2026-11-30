"""Offline Finder Commander migration, authorization and asynchronous isolation."""
from contextlib import nullcontext
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import app_settings
import community_deposits
import hotspots_finder_gui_v8_community as gui
from hotspots_finder_gui_v8_final import FinderV8FinalApp
import local_scan
import rhinospotter_sync_service as sync
from test_sync_preview import record, record_fingerprint


class CommanderProfileTests(unittest.TestCase):
    def test_legacy_profile_is_migrated_and_only_names_are_saved(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            path.write_text(json.dumps({"other": True, "v8_settings": {
                "community_api": {"commander": "  Alpha  "}}}), encoding="utf-8")
            original = path.read_bytes()
            with patch.object(app_settings, "APP_DATA_DIR", path.parent), \
                    patch.object(app_settings, "CONFIG_PATH", path):
                settings = app_settings.load_settings()
                self.assertEqual(settings["community_api"], {"commander": "Alpha", "commanders": ["Alpha"]})
                self.assertEqual(path.read_bytes(), original)
                settings["community_api"].update(
                    commander="Beta", commanders=["ALPHA", " alpha ", None, " ", "Beta", " beta "],
                    api_key="never-save-this",
                )
                app_settings.save_settings(settings)
                self.assertEqual(app_settings.load_settings()["community_api"],
                                 {"commander": "Beta", "commanders": ["ALPHA", "Beta"]})
                contents = path.read_text(encoding="utf-8")
                self.assertNotIn("never-save-this", contents)
                self.assertTrue(json.loads(contents)["other"])

    def test_profile_probe_uses_only_selected_credential_and_checks_binding(self):
        keys = {"Alpha": "fixture-read", "Beta": "fixture-write", "Other": "fixture-mismatch"}

        def response(_url, *, params, headers, timeout):
            self.assertEqual(params, {"system": "__credential_check__"})
            token = headers["Authorization"]
            permissions = {
                "Bearer fixture-read": {"commander": "Alpha", "can_write": False},
                "Bearer fixture-write": {"commander": "beta", "can_write": True},
                "Bearer fixture-mismatch": {"commander": "Beta", "can_write": True},
            }[token]
            return SimpleNamespace(status_code=200, json=lambda: {
                "status": "ok", "permissions": permissions, "deposits": [],
            })

        with patch.object(community_deposits, "get_api_key", side_effect=keys.get), \
                patch.object(community_deposits.requests, "get", side_effect=response) as get:
            for commander, access in ("Alpha", "read"), ("Beta", "write"), ("Other", "read"), ("Missing", "missing"):
                self.assertEqual(community_deposits.profile_access(commander), access)
            self.assertEqual(get.call_count, 3)

    def test_explicit_empty_commander_never_falls_back_to_new_active_profile(self):
        with patch.object(app_settings, "load_settings") as load, \
                patch.object(community_deposits, "get_api_key") as key:
            with self.assertRaises(community_deposits.CommunityDepositsError):
                community_deposits.fetch_all_deposits(commander="")
            load.assert_not_called()
            key.assert_not_called()

    def test_scan_worker_and_catalog_are_bound_to_started_profile(self):
        view = SimpleNamespace(
            _canonicalize_manual_systems=lambda systems: systems,
            cancel_event=None, after=Mock(), _scan_complete=Mock(), _scan_failed=Mock(),
            _scan_cancelled=Mock(), _community_credentials_generation=2, _finish_scan=Mock(),
        )
        view._deliver_scan_result = lambda *args: FinderV8FinalApp._deliver_scan_result(view, *args)
        with patch.object(local_scan, "run_local_scan", return_value={"community_rows": ["Alpha row"]}) as scan:
            FinderV8FinalApp._scan_worker(view, {"systems": [], "community_generation": 1, "community_commander": "Alpha"})
        self.assertEqual(scan.call_args.args[0]["community_commander"], "Alpha")
        _, delivery, *args = view.after.call_args.args
        delivery(*args)
        view._scan_complete.assert_not_called()
        view._finish_scan.assert_called_once()
        config = local_scan.normalize_config({"systems": [], "community_commander": "Alpha"})
        with patch.object(community_deposits, "fetch_all_deposits", return_value=([], [])) as fetch:
            local_scan._load_community_results(config, shared_systems=[])
        self.assertEqual(fetch.call_args.kwargs["commander"], "Alpha")

    def test_stale_sync_preview_before_or_during_confirmation_cannot_send(self):
        context = (1, "Alpha", Path("rhino"))
        view = SimpleNamespace(_community_credentials_generation=2, _finish_rhino_upload=Mock(),
                               _rhino_upload_worker=Mock())
        callback = Mock()
        gui.FinderV8CommunityApp._deliver_rhino_result(view, context, callback, {"snapshot": "old"})
        callback.assert_not_called()

        view._community_credentials_generation = 1
        def confirm(*args, **kwargs):
            view._community_credentials_generation = 2
            return True
        with patch.object(gui, "show_sync_preview", side_effect=confirm), \
                patch.object(gui.threading, "Thread") as thread:
            gui.FinderV8CommunityApp._rhino_preview_ready(view, context, {"snapshot": "old"}, [], False)
        thread.assert_not_called()
        self.assertIn("Start Sync again", view._finish_rhino_upload.call_args.args[0])

    def test_missing_or_read_only_profile_cannot_start_sync_preview_or_confirmation(self):
        view = SimpleNamespace(
            _require_community_write=gui.FinderV8CommunityApp._require_community_write,
            _community_credentials_generation=1, _deliver_rhino_result=Mock(),
            _rhino_upload_failed=Mock(), _rhino_preview_ready=Mock(), after=Mock(),
        )
        with patch.object(sync, "preview_sync") as preview, patch.object(sync, "confirm_sync") as confirm:
            for access, message in ("missing", "Configure"), ("read", "Read-only"):
                with patch.object(community_deposits, "profile_access", return_value=access):
                    context = (1, "Alpha", Path("rhino"))
                    gui.FinderV8CommunityApp._rhino_preview_worker(view, context, [], False)
                    self.assertIn(message, view.after.call_args.args[-1])
                    gui.FinderV8CommunityApp._rhino_upload_worker(view, context, [], False, "old")
                    self.assertIn(message, view.after.call_args.args[-1])
        preview.assert_not_called()
        confirm.assert_not_called()

    def test_scoped_sync_sends_only_selected_bookmarks_and_preserves_shared_cache(self):
        alpha = record(1, "Alpha")
        beta = record(2, "Beta")
        loaded = {"source_type": "rs_api", "source_path": "rhino", "records_found": 2,
                  "records_valid": 2, "read_errors": 0, "revision_stable": True,
                  "deposits": [alpha, beta]}
        before = {"fingerprints": {"id:2": record_fingerprint(beta)},
                  "depletion_states": {"id:2": None}, "rejections": {"id:3": {"reason": "STALE_UPDATE"}}}
        receipt = {"status": "ok", "received": 1,
                   "results": [{"ok": True, "report_id": alpha["report_id"], "action": "inserted"}]}
        with patch.object(sync, "resolve_source", return_value=("rs_api", Path("rhino"))), \
                patch.object(sync, "load_rhinospotter_records", return_value=loaded), \
                patch.object(sync, "get_sync_state_entry", return_value=before), \
                patch.object(sync, "sync_state_mutex", side_effect=nullcontext), \
                patch.object(sync, "credential_configured", return_value=True), \
                patch.object(sync, "get_api_key", side_effect={"Alpha": "fixture-alpha"}.get) as key, \
                patch.object(sync, "send_batch", return_value=receipt) as send, \
                patch.object(sync, "save_sync_state_entry") as save:
            plan = sync.preview_sync("rhino", commander="Alpha")
            self.assertEqual([item["record"] for item in plan["pending"]], [alpha])
            self.assertTrue(sync.confirm_sync("rhino", plan["snapshot"], commander="Beta")["stale"])
            send.assert_not_called()
            sync.confirm_sync("rhino", plan["snapshot"], commander="Alpha")
            key.assert_called_once_with("Alpha")
            send.assert_called_once_with([alpha], api_key="fixture-alpha")
            state = save.call_args.args[2]
            self.assertEqual(state["fingerprints"], {**before["fingerprints"], "id:1": record_fingerprint(alpha)})
            self.assertEqual(state["depletion_states"], before["depletion_states"])
            self.assertEqual(state["rejections"], before["rejections"])

