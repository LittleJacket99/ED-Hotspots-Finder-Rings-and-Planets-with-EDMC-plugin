# v1.0.8

Windows companion distribution retains RhinoSpotter EDMC and Standalone support with Windows Credential Manager and shared Win32 state. Native Linux experimentation is maintained separately.

# v1.0.7

Official RhinoSpotter Standalone v7.0.0 support through read-only SQLite fallback when rs_api is absent. API priority, stable report identities and confirmation checks are preserved. Source caches remain separate and switching sources may cause an initial resend.

# Hotspots Finder EDMC Plugin — Release Notes

In v1.0.6 the main EDMarketConnector panel is **Alliance Community Deposits**. Settings > Plugins in EDMC 6.1.2 lists **EDHF_Alliance_Community_Deposits v. 1.0.6**. Older names and installation paths below refer to their historical releases.

## v1.0.6

The v1.0.6 [GitHub Release](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/tag/v1.0.6) is a historical release and includes the corrected Setup. The current published stable release is v1.0.8. The ZIP and Windows setup remain alternative installation methods.

- Renamed the package from EDHF_Community_Navigator to EDHF_Alliance_Community_Deposits while preserving credential targets, EDMC preferences, shared fingerprints/cache, mutex and Status Report Pending UUIDs.
- Added a per-user Windows setup alongside the manual ZIP. Both contain the same 20 modules plus README and LICENSE. The portable Finder is a separate application. Follow the [migration guide](EDMC_COMPANION.md#upgrade-from-v105) to keep one active companion. ZIP upgrades retain user-managed backups outside Plugins; Setup removes its own temporary backup/workspace after successful activation and preserves recovery files if rollback fails. Existing backups are never cleaned by Setup.
- Setup automatically replaces recognised previous v1.0.5/v1.0.6 companion folders, without manual renaming, moving or deletion. Close EDMC and confirm the destination; manual folder replacement is needed only for the ZIP alternative.
- Setup detects the TOML plugin directory first, falls back to the legacy registry only when TOML is absent, and allows destination confirmation/editing. Uncertain silent destinations require an explicit validated path. Duplicate-copy and reparse-point checks are retained.
- Simplified System Deposits uses natural Body → Location → Material → Rigs ordering, abbreviated bodies, fixed headings and aligned vertical/horizontal scrolling. Intermediate manual filters and sorting controls are absent.
- Status Report updates resize the Status column; Start Tracking and Status Report continue using the original selected deposit. Long names fit the confirmation dialogs.
- The tracker starts at 300 × 122 pixels, grows for long names and displays material and Location on separate lines, preserving saved geometry and navigation behaviour.
- Sync Pending includes concise available rejection reasons with generic fallback. Direct Status Report retry keeps its existing Pending UUID workflow; no automatic resend queue is introduced.
- Existing Finder/EDMC persistent state and API contracts remain compatible. Shared service rules now include 150-metre matching, Rigs consensus, protected canonical corrections, reassociation and retirement; see [Community Deposits](COMMUNITY_DEPOSITS.md).

The companion ZIP is unchanged. The exact Setup candidate that passed six native isolated scenarios and 18 packaging tests has been promoted without recompilation. Its new checksum is in the [artifact record](../RELEASE_NOTES.md#v1.0.6-artifacts); the superseded Setup checksum is retained separately for provenance. Historical notes follow unchanged.

## v1.0.2 — First public EDMC Plugin release

First public release of **Hotspots Finder EDMC Plugin**, included in the unified **ED Hotspots Finder v1.0.2** GitHub release.

### Features

- Synchronize RhinoSpotter 5.1+ bookmarks through the documented `rs_api.py` interface.
- Add local fingerprint-based delta synchronization so unchanged bookmarks are skipped before any Community Deposits request.
- Share the same `%APPDATA%\HotspotsFinder\rhinospotter_sync_state.json` state with the desktop Finder.
- Use stable RhinoSpotter bookmark IDs plus local fingerprints to detect edits, while keeping `revision()` as metadata rather than the sole sync gate.
- Preserve stable RhinoSpotter bookmark identity when editable bookmark values change.
- Allow **Location**, **Material**, **Rigs**, **Amount**, **Density** and depletion state to update an existing synchronized report without creating a duplicate.
- Keep compatibility with previously synchronized reports.
- Distinguish new, matched, updated and unchanged synchronization results.
- Scan Community Deposits for the current Elite Dangerous system.
- Cache the current-system result snapshot and reopen it without unnecessary API requests.
- Mark cached results for refresh only when synchronized data relevant to the current system changed.
- Display **Body, Location, Material, Rigs, Amount, Density, Latitude, Longitude, Reports and Updated**.
- Track a selected deposit with a compact always-on-top surface-navigation HUD.
- Show material and RhinoSpotter **Location** directly in the tracker.
- Show **Travel to <system>** when the tracked target is in another system.
- Show **Approach body <body>** while the ship is still too far from the target body for surface coordinates to be available.
- Combine surface separation with live altitude during aerial approach so the target distance remains meaningful before landing.
- Use live heading to display a relative direction arrow.
- Remember the tracker position independently from the main EDMC window.
- Launch ED Hotspots Finder directly from EDMC through **Open Finder**.
- Automatically check the shared Finder + EDMC Plugin GitHub release channel on EDMC startup and offer to open GitHub when a newer release is available.
- Follow the current EDMC theme in the main controls and results window while keeping the tracker on its fixed high-contrast palette.

### Community Deposits behavior

The plugin uses the same Community Deposits backend as ED Hotspots Finder. It does not create or maintain a separate deposit database.

Repeated synchronization of an unchanged RhinoSpotter report does not intentionally advance the deposit's visible **Updated** timestamp.

Meaningful mutable fields include **Location**, **Material**, **Rigs**, **Amount**, **Density** and depletion state.

Compatibility was verified with RhinoSpotter 5.5.1 using API `SCHEMA = 1`.

### Installation

Download:

```text
Hotspots-Finder-EDMC-Plugin-v1.0.2.zip
```

Extract it so this folder exists:

```text
%LOCALAPPDATA%\EDMarketConnector\plugins\EDHF_Community_Navigator\
```

Then restart EDMarketConnector.

RhinoSpotter 5.1+ is required only for **Sync Bookmarks**. Community Deposits scanning and tracking can still be used independently.
