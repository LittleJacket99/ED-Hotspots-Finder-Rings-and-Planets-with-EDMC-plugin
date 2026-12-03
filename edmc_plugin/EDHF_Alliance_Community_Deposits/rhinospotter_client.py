from __future__ import annotations

import os
import json
import sys
from pathlib import Path
from time import sleep
from types import ModuleType
from typing import Any

from .api_credentials import credential_configured, get_api_key
from .batch_protocol import validate_batch_request, validate_batch_response, record_sync_failure, initialize_outcomes, cache_outcomes, transport_failure
from .sync_state_lock import linux_state_dir, sync_state_mutex
from .rhinospotter_source import (
    api_record as _api_record,
    clean_text as _clean_text,
    load_database,
    normalize_record,
    prepare_records,
    validate_record,
)
from .sync_plan import (
    apply_credential_availability,
    build_sync_plan,
    load_source_module,
    record_fingerprint,
    record_state_key,
)
from .community_api import chunks, send_deposit_batch, BATCH_PAUSE_SECONDS


SUPPORTED_SCHEMA = 1

APP_DATA_DIR = (
    linux_state_dir() if sys.platform == "linux"
    else Path(os.environ.get("APPDATA") or Path.home()) / "HotspotsFinder"
)

SYNC_STATE_PATH = APP_DATA_DIR / "rhinospotter_sync_state.json"
SYNC_STATE_VERSION = 1


class RhinoSpotterError(RuntimeError):
    """Raised when RhinoSpotter cannot be read or synchronized."""


class RhinoSpotterNotInstalled(RhinoSpotterError):
    """Raised when a compatible RhinoSpotter EDMC plugin is unavailable."""


def _state_source_key(path: Path, source_type: str = "rs_api") -> str:
    normalised = os.path.normcase(
        os.path.abspath(str(path.expanduser()))
    )
    return f"{source_type}:{normalised}"


def _load_sync_state() -> dict[str, Any]:
    try:
        with sync_state_mutex():
            state = json.loads(SYNC_STATE_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {
            "version": SYNC_STATE_VERSION,
            "sources": {},
        }

    if (
        not isinstance(state, dict)
        or state.get("version") != SYNC_STATE_VERSION
        or not isinstance(state.get("sources"), dict)
    ):
        return {
            "version": SYNC_STATE_VERSION,
            "sources": {},
        }

    return state


def _get_sync_state_entry(path: Path, source_type: str = "rs_api") -> dict[str, Any]:
    state = _load_sync_state()
    entry = state["sources"].get(_state_source_key(path, source_type), {})
    return dict(entry) if isinstance(entry, dict) else {}


def _save_sync_state_entry(path: Path, entry: dict[str, Any], source_type: str = "rs_api") -> None:
    with sync_state_mutex():
        state = _load_sync_state_unlocked()
        state["sources"][_state_source_key(path, source_type)] = dict(entry)
        SYNC_STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
        temp_path = SYNC_STATE_PATH.with_suffix(".json.tmp")
        temp_path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
        temp_path.replace(SYNC_STATE_PATH)


def _load_sync_state_unlocked() -> dict[str, Any]:
    try:
        state = json.loads(SYNC_STATE_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"version": SYNC_STATE_VERSION, "sources": {}}
    if (not isinstance(state, dict) or state.get("version") != SYNC_STATE_VERSION
            or not isinstance(state.get("sources"), dict)):
        return {"version": SYNC_STATE_VERSION, "sources": {}}
    return state


def _record_state_key(record: dict[str, Any]) -> str:
    return record_state_key(record)


def _record_fingerprint(record: dict[str, Any]) -> str:
    return record_fingerprint(record)


def _api_revision(module: ModuleType) -> Any:
    try:
        return module.revision()
    except Exception:
        return None


def _api_version(module: ModuleType) -> str:
    try:
        return str(module.version())
    except Exception:
        return ""


def resolve_rs_api(plugin_dir: str | Path) -> Path:
    plugin_dir = Path(plugin_dir).resolve()
    path = plugin_dir.parent / "RhinoSpotter" / "rs_api.py"
    if not path.is_file():
        raise RhinoSpotterNotInstalled(f"RhinoSpotter API not found: {path}")
    return path


def _load_rs_api(path: Path) -> ModuleType:
    plugin_path = str(path.parent)
    added_path = plugin_path not in sys.path
    if added_path:
        sys.path.insert(0, plugin_path)

    try:
        module = load_source_module("edhf_alliance_community_deposits_rs_api", path)
    except RhinoSpotterError:
        raise
    except Exception as exc:
        raise RhinoSpotterError(
            f"Could not import RhinoSpotter API {path}: {exc}"
        ) from exc
    finally:
        if added_path:
            try:
                sys.path.remove(plugin_path)
            except ValueError:
                pass

    schema = getattr(module, "SCHEMA", None)
    if schema != SUPPORTED_SCHEMA:
        raise RhinoSpotterError(
            f"Unsupported RhinoSpotter API schema {schema!r}; "
            f"expected schema {SUPPORTED_SCHEMA}."
        )

    return module


def _normalise_record(record: dict[str, Any]) -> dict[str, Any]:
    try:
        validate_record(record, "RhinoSpotter bookmark")
    except ValueError as exc:
        raise RhinoSpotterError(str(exc)) from exc
    return normalize_record(record)


def load_bookmarks(
    plugin_dir: str | Path,
    *,
    path: Path | None = None,
    module: ModuleType | None = None,
    revision_before: Any = None,
) -> dict[str, Any]:
    path = path or resolve_rs_api(plugin_dir)
    module = module or _load_rs_api(path)

    if revision_before is None:
        revision_before = _api_revision(module)

    try:
        bookmarks = module.bookmarks()
    except Exception as exc:
        raise RhinoSpotterError(
            f"RhinoSpotter API could not read bookmarks: {exc}"
        ) from exc

    if not isinstance(bookmarks, list):
        raise RhinoSpotterError(
            "RhinoSpotter API returned an unexpected bookmarks value."
        )

    records, errors, inferred, missing_radius = prepare_records(
        (f"rs_api bookmark #{index}", _api_record(mark))
        for index, mark in enumerate(bookmarks, start=1)
    )

    revision_after = _api_revision(module)

    return {
        "records_found": len(bookmarks),
        "records_valid": len(records),
        "read_errors": errors,
        "radius_inferred": inferred,
        "radius_missing": missing_radius,
        "api_version": _api_version(module),
        "api_schema": getattr(module, "SCHEMA", None),
        "revision_before": revision_before,
        "revision": revision_after,
        "revision_stable": (
            revision_before is not None
            and revision_after is not None
            and revision_before == revision_after
        ),
        "records": records,
    }


def sync_bookmarks(
    plugin_dir: str | Path, *, commander: str | None = None
) -> dict[str, Any]:
    """Reject legacy direct uploads; a preview and explicit confirmation are required."""
    del plugin_dir, commander
    raise RhinoSpotterError(
        "Direct bookmark sync is disabled. Use preview_sync() and confirm_sync()."
    )


def _load_sqlite_bookmarks(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise RhinoSpotterNotInstalled(f"RhinoSpotter database not found: {path}")
    try:
        return load_database(path)
    except RuntimeError as exc:
        raise RhinoSpotterError(str(exc)) from exc


def _read_windows_source(plugin_dir: str | Path):
    try:
        path = resolve_rs_api(plugin_dir)
    except RhinoSpotterNotInstalled:
        local_app_data = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
        path = (local_app_data / "RhinoSpotter" / "db" / "rhinospotter.db").resolve()
        if not path.is_file():
            raise RhinoSpotterNotInstalled(
                "RhinoSpotter source not found. Check the EDMC plugin or the local RhinoSpotter database."
            ) from None
        return path, "sqlite", _load_sqlite_bookmarks(path)
    return path, "rs_api", load_bookmarks(plugin_dir, path=path)


def _read_sync_inputs(
    plugin_dir: str | Path, commander: str, *, check_credentials: bool = False,
    sqlite_path: str | Path | None = None,
):
    if sys.platform == "linux":
        if not sqlite_path or not Path(sqlite_path).expanduser().is_absolute():
            raise RhinoSpotterNotInstalled(
                "Select the RhinoSpotter database in the companion settings."
            )
        path = Path(sqlite_path).expanduser().resolve()
        source_type = "sqlite"
        loaded = _load_sqlite_bookmarks(path)
    else:
        path, source_type, loaded = _read_windows_source(plugin_dir)

    state = _get_sync_state_entry(path, source_type)

    previous = state.get("fingerprints", {})
    if not isinstance(previous, dict):
        previous = {}
    plan = build_sync_plan(
        records=loaded["records"], previous_fingerprints=previous,
        loaded=loaded, source_type=source_type, source_path=str(path),
        state_entry=state, commander=commander,
    )
    if check_credentials:
        plan = apply_credential_availability(plan, credential_configured)
    # Preserve the plugin's existing all-or-nothing active-Commander check.
    plan["confirm_blocked"] = bool(plan["commander_mismatches"])
    return path, loaded, state, plan


def preview_sync(
    plugin_dir: str | Path, *, commander: str, sqlite_path: str | Path | None = None,
) -> dict[str, Any]:
    """Build a read-only preview under the shared sync mutex."""
    if not (commander or "").strip():
        raise RhinoSpotterError("Active commander is required to preview bookmarks.")
    with sync_state_mutex():
        return _read_sync_inputs(
            plugin_dir, commander, check_credentials=True, sqlite_path=sqlite_path
        )[-1]


def confirm_sync(
    plugin_dir: str | Path, *, commander: str, expected_snapshot: str,
    sqlite_path: str | Path | None = None,
) -> dict[str, Any]:
    """Rebuild and validate the preview before invoking the existing uploader."""
    if not (commander or "").strip():
        raise RhinoSpotterError("Active commander is required to synchronize bookmarks.")
    with sync_state_mutex():
        path, loaded, state, plan = _read_sync_inputs(
            plugin_dir, commander, check_credentials=True, sqlite_path=sqlite_path
        )
        if plan["snapshot"] != expected_snapshot:
            return {"stale": True, "plan": plan}
        if plan["commander_mismatches"]:
            raise RhinoSpotterError(
                "RhinoSpotter bookmark commander does not match the active commander."
            )
        return _execute_sync_plan(path, loaded, state, plan, commander)


def _execute_sync_plan(path, loaded, state, plan, commander):
    expected_commander = (commander or "").strip().lower()
    source_type = plan["source_type"]

    # RhinoSpotter 5.5.1 revision() can miss edits to arbitrary rows because
    # its current aggregate revision is not a complete content hash. Always
    # read the local bookmarks and let stable-id fingerprints decide what
    # needs uploading. This still avoids all Community Deposits/D1 work when
    # nothing changed.
    records = loaded["records"]
    current_fingerprints = plan["current_fingerprints"]
    records_to_send = [item["record"] for item in plan["pending"]]

    systems = sorted({
        str(record.get("system")).strip()
        for record in records
        if record.get("system")
    }, key=str.casefold)

    summary = {
        "records_found": loaded["records_found"],
        "records_valid": loaded["records_valid"],
        "read_errors": loaded["read_errors"],
        "radius_inferred": loaded["radius_inferred"],
        "radius_missing": loaded["radius_missing"],
        "api_version": loaded.get("api_version", ""),
        "api_schema": loaded.get("api_schema"),
        "revision": loaded.get("revision"),
        "revision_unchanged": bool(
            source_type == "rs_api" and state.get("complete")
            and state.get("revision") == loaded.get("revision")
        ),
        "records_sent": 0,
        "local_unchanged": plan["unchanged"],
        "removed_local": plan["removed_local"],
        "systems": systems,
        "inserted": 0,
        "matched": 0,
        "updated": 0,
        "unchanged": 0,
        "changed_systems": [],
        "errors": loaded["read_errors"],
        "state_saved": False,
    }

    initialize_outcomes(summary, plan)
    changed_systems: set[str] = set()
    successful_keys: set[str] = set()

    by_commander: dict[str, list[dict[str, Any]]] = {}
    for record in records_to_send:
        commander = _clean_text(record.get("commander"))
        if not commander:
            summary["errors"] += 1
            continue
        by_commander.setdefault(commander.lower(), []).append(record)

    for records in by_commander.values():
        commander = _clean_text(records[0].get("commander")) or ""
        if expected_commander and commander.lower() != expected_commander:
            raise RhinoSpotterError(
                "Bookmark commander does not match the active API profile."
            )
        api_key = get_api_key(commander)
        if not api_key:
            for record in records:
                record_sync_failure(summary, str(record["report_id"]), {"error_code":"AUTH_REQUIRED"}, record)
            continue
        throttled = False
        attempted_batch = False
        for batch in chunks(records):
            try:
                validate_batch_request(batch)
            except ValueError as exc:
                raise RhinoSpotterError(str(exc)) from exc
            if any(
                (_clean_text(record.get("commander")) or "").lower()
                != commander.lower()
                for record in batch
            ):
                raise RhinoSpotterError(
                    "Bookmark commander does not match the configured API profile."
                )
            metadata_by_report = {
                str(record["report_id"]): (
                    str(record.get("system")).strip(), _record_state_key(record)
                )
                for record in batch
            }
            if throttled:
                for record in batch:
                    record_sync_failure(summary, str(record["report_id"]), {}, record)
                continue
            if attempted_batch:
                sleep(BATCH_PAUSE_SECONDS)
            attempted_batch = True
            summary["records_sent"] += len(batch)
            try:
                result = send_deposit_batch(batch, api_key=api_key)
            except (RuntimeError, OSError, ValueError) as exc:
                throttled = "429" in str(exc)
                if throttled:
                    summary["throttled"] = True
                for record in batch:
                    record_sync_failure(summary, str(record["report_id"]), transport_failure(exc), record)
                continue
            try:
                result_by_report = validate_batch_response(batch, result)
            except ValueError:
                # An untrusted/incomplete receipt never advances fingerprints.
                for record in batch:
                    record_sync_failure(summary, str(record["report_id"]), {}, record)
                continue

            for report_id, item in result_by_report.items():
                if not item["ok"]:
                    record_sync_failure(summary, report_id, item, next(record for record in batch if str(record["report_id"]) == report_id))
                    continue
                summary["synced"] += 1
                action = item["action"]
                if action == "inserted":
                    summary["inserted"] += 1
                elif action == "matched_existing_deposit":
                    summary["matched"] += 1
                elif action == "updated_report":
                    summary["updated"] += 1
                else:
                    summary["unchanged"] += 1
                system, state_key = metadata_by_report[report_id]
                successful_keys.add(state_key)
                if action in {"inserted", "matched_existing_deposit", "updated_report"} and system:
                    changed_systems.add(system)

    summary["changed_systems"] = sorted(changed_systems, key=str.casefold)

    complete = (
        not summary["pending_reports"]
        and not loaded["read_errors"]
        and not plan["commander_mismatches"]
        and (source_type != "rs_api" or bool(loaded.get("revision_stable")))
    )

    try:
        with sync_state_mutex():
            latest = _get_sync_state_entry(path, source_type)
            saved_fingerprints, saved_depletion_states, saved_rejections = cache_outcomes(latest, plan, successful_keys, summary)
            state_entry = {
                "complete": complete,
                "revision": loaded.get("revision") if complete else None,
                "records_found": loaded["records_found"],
                "records_valid": loaded["records_valid"],
                "radius_inferred": loaded["radius_inferred"],
                "radius_missing": loaded["radius_missing"],
                "systems": systems,
                "fingerprints": saved_fingerprints,
                "depletion_states": saved_depletion_states,
                "rejections": saved_rejections,
            }
            _save_sync_state_entry(path, state_entry, source_type=source_type)
    except OSError as exc:
        summary["state_error"] = str(exc)
    else:
        summary["state_saved"] = True

    return summary

