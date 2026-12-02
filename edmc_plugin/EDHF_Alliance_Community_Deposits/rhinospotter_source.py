"""Shared RhinoSpotter bookmark normalization and read-only SQLite access."""

import hashlib
import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path


def clean_text(value):
    if value is None:
        return None

    value = str(value).strip()

    return value if value else None


def make_report_id(record):
    """
    Create a stable ID for one RhinoSpotter bookmark.

    RhinoSpotter 5.3+ can edit material, rigs, amount, density and location.
    The identity therefore uses only immutable bookmark data plus RhinoSpotter's
    stable row id when available.
    """

    identity = {
        "commander": clean_text(record.get("commander")),
        "system": clean_text(record.get("system")),
        "source": "rhinospotter",
        "source_record_id": record.get("source_record_id"),
        "planet_name": clean_text(record.get("planet_name")),
        "latitude": record.get("latitude"),
        "longitude": record.get("longitude"),
        "marked_at": clean_text(record.get("marked_at")),
    }

    canonical = json.dumps(
        identity,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )

    digest = hashlib.sha256(
        canonical.encode("utf-8")
    ).hexdigest()

    return f"rhino-{digest}"


def normalize_record(record):
    payload = {
        "report_id": make_report_id(record),
        "source": "rhinospotter",
        "source_record_id": record.get("source_record_id"),
        "commander": clean_text(record.get("commander")),
        "system": clean_text(record.get("system")),
        "system_address": record.get("system_address"),
        "planet_name": clean_text(record.get("planet_name")),
        "body_id": record.get("body_id"),
        "location_index": record.get("location_index"),
        "latitude": record.get("latitude"),
        "longitude": record.get("longitude"),
        "planet_radius": record.get("planet_radius"),
        "commodity": clean_text(record.get("commodity")),
        "rigs": record.get("rigs"),
        "amount": clean_text(record.get("amount")),
        "density": clean_text(record.get("density")),
        "heading": record.get("heading"),
        "marked_at": clean_text(record.get("marked_at")),
        "updated_at": clean_text(record.get("updated_at")),
    }

    # Keep absent distinct from explicit null: the API treats null as a
    # request to reactivate a previously depleted deposit.
    if "depleted_at" in record:
        payload["depleted_at"] = clean_text(record.get("depleted_at"))

    # Do not send optional null fields.
    return {
        key: value
        for key, value in payload.items()
        if value is not None or key == "depleted_at" and key in payload
    }


def _source_label(source):
    if isinstance(source, Path):
        return source.name
    return str(source)


def validate_record(record, source):
    if not isinstance(record, dict):
        raise ValueError(f"{_source_label(source)}: record is not a JSON object")

    required = [
        "system",
        "planet_name",
        "latitude",
        "longitude",
        "commodity",
    ]

    missing = [
        field
        for field in required
        if record.get(field) is None
        or record.get(field) == ""
    ]

    if missing:
        raise ValueError(
            f"{_source_label(source)}: missing fields: "
            + ", ".join(missing)
        )


def api_record(mark):
    """Map rs_api.bookmarks() outward keys to EDHF's stable internal names."""

    if not isinstance(mark, dict):
        return mark

    record = {
        "source_record_id": mark.get("id"),
        "commander": mark.get("commander"),
        "system": mark.get("system"),
        "planet_name": mark.get("body"),
        "location_index": mark.get("location"),
        "latitude": mark.get("latitude"),
        "longitude": mark.get("longitude"),
        "planet_radius": mark.get("planet_radius"),
        "commodity": mark.get("material"),
        "rigs": mark.get("rigs"),
        "amount": mark.get("amount"),
        "density": mark.get("density"),
        "heading": mark.get("heading"),
        "marked_at": mark.get("marked_at"),
        "updated_at": mark.get("updated_at"),
        "system_address": mark.get("system_address"),
        "body_id": mark.get("body_id"),
    }
    if "depleted_at" in mark:
        record["depleted_at"] = mark["depleted_at"]
    return record


def _body_key(record):
    system = clean_text(record.get("system"))
    body = clean_text(record.get("planet_name"))
    if not system or not body:
        return None
    return system.casefold(), body.casefold()


def _propagate_planet_radii(records):
    """Fill old missing radii from another bookmark on the same body.

    RhinoSpotter only began recording planet_radius in September 2026. A body's
    radius is stable, so one newer bookmark makes older bookmarks on that same
    (system, body) comparable without inventing a value.
    """

    known = {}
    for record in records:
        key = _body_key(record)
        radius = record.get("planet_radius") if isinstance(record, dict) else None
        if key is not None and radius not in (None, ""):
            known.setdefault(key, radius)

    inferred = 0
    missing = 0
    for record in records:
        if not isinstance(record, dict):
            continue
        if record.get("planet_radius") not in (None, ""):
            continue
        key = _body_key(record)
        radius = known.get(key) if key is not None else None
        if radius is not None:
            record["planet_radius"] = radius
            inferred += 1
        else:
            missing += 1
    return inferred, missing


def prepare_records(items):
    """Validate raw records, propagate body radius where possible, normalize."""

    valid = []
    errors = 0
    for label, record in items:
        try:
            validate_record(record, label)
            valid.append(record)
        except Exception as exc:
            errors += 1
            print(f"[ERROR] {label}: {exc}", file=sys.stderr)

    inferred, missing = _propagate_planet_radii(valid)
    deposits = [normalize_record(record) for record in valid]
    return deposits, errors, inferred, missing


def _read_database(path, *, count_only=False):
    path = Path(path).expanduser().resolve()
    try:
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=5.0)) as conn:
            conn.execute("PRAGMA query_only = ON")
            if count_only:
                return conn.execute("SELECT COUNT(*) FROM bookmarks").fetchone()[0]
            columns = {row[1] for row in conn.execute("PRAGMA table_info(bookmarks)")}
            tracks_depletion = "depleted_at" in columns
            query = (
                "SELECT id, data, depleted_at FROM bookmarks ORDER BY id"
                if tracks_depletion else "SELECT id, data, NULL FROM bookmarks ORDER BY id"
            )
            return conn.execute(query).fetchall(), tracks_depletion
    except sqlite3.Error as exc:
        raise RuntimeError(f"Could not read RhinoSpotter database {path}: {exc}") from exc


def count_database_bookmarks(path):
    return _read_database(path, count_only=True)


def load_database(path):
    rows, tracks_depletion = _read_database(path)
    items = []
    errors = 0
    regrown = {}
    for bookmark_id, data, stored_depletion in rows:
        label = f"{Path(path).name}: bookmark #{bookmark_id}"
        try:
            record = json.loads(data)
        except (TypeError, ValueError) as exc:
            errors += 1
            print(f"[ERROR] {label}: {exc}", file=sys.stderr)
            continue
        if isinstance(record, dict):
            record.setdefault("source_record_id", bookmark_id)
            if tracks_depletion and stored_depletion is None and record.get("depleted_at") is None:
                # Private SQLite history is only used to validate reactivation.
                regrown[make_report_id(record)] = record.get("regrown", [])
        items.append((label, record))

    records, validation_errors, inferred, missing = prepare_records(items)
    return {
        "records": records,
        "records_found": len(rows),
        "records_valid": len(records),
        "read_errors": errors + validation_errors,
        "radius_inferred": inferred,
        "radius_missing": missing,
        "sqlite_regrown": regrown,
    }
