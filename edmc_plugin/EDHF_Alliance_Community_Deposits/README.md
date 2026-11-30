# Alliance Community Deposits - v1.0.6

EDMarketConnector plugin for ED Hotspots Finder - Rings & Planets.

## Installation and update from v1.0.4

The main EDMC panel is **Alliance Community Deposits**. EDMC 6.1.2 shows **EDHF_Alliance_Community_Deposits v. 1.0.6** in Settings > Plugins. EDMC adds the hook name in parentheses when it differs from the folder name.

The optional **Hotspots-Finder-EDMC-Plugin-Setup-v1.0.6.exe** installs only this plugin. Confirm EDMC's active plugin directory and close EDMC completely. Setup backs up recognized previous copies outside the plugin directory. For setup-to-ZIP, move the installed folder out of the plugin directory before placing the ZIP folder there. To remove the companion, move its folder out while EDMC is closed.

## Upgrade from v1.0.5

1. Find the active plugin directory in EDMC Settings > Plugins, then close EDMC and Finder. Use the configured directory if it differs from the default.
2. Extract **Hotspots-Finder-EDMC-Plugin-v1.0.6.zip** to a staging directory outside the active plugin directory. Verify that **EDHF_Alliance_Community_Deposits/load.py** is present.
3. Move **EDHF_Community_Navigator** to a code backup directory outside the active plugin directory. If both companion folders already exist, resolve the duplicate before restarting EDMC.
4. Move the prepared **EDHF_Alliance_Community_Deposits** folder into the active plugin directory. Confirm it is the only copy of this companion, then restart EDMC. For a clean install, skip the old-folder backup.
5. To roll back, close EDMC, move the new folder out of the active plugin directory, and restore the backup under its original folder name before restarting.

Preserve EDMC settings, Windows credentials, %APPDATA%\HotspotsFinder (including Sync state and Pending reports), and the adjacent RhinoSpotter plugin. The setup EXE follows the same staging, backup and single-plugin transition.


The desktop EXE is installed separately and can be selected for **Open Finder**. RhinoSpotter is a separate plugin by Fumlop and is required only for Sync Bookmarks, not for community browsing, tracking or direct Status Reports.

## Access and commands

Community Deposits are restricted to authorized API-key holders. **Read** permits scanning/browsing/tracking. **Write** permits bookmark synchronization and direct Status Reports; using all functions normally requires both permissions. Configure the Commander's key with **Configure Community API Keys**. Fields are masked; credentials are stored in Windows Credential Manager, not plugin preferences or release files. Changing keys rechecks permissions without restarting and discards stale results from the previous credential session.

- **Sync Bookmarks** reads the documented RhinoSpotter API, compares stable-ID fingerprints and sends only eligible changed/new reports after **Confirm Synchronization**. Cancel sends nothing.
- **Scan System**, **Open Deposits**, **Refresh Deposits** and **No Deposits** reflect the current system's authenticated result cache. Reads follow all cursor pages.
- **System Deposits** displays Body, Location, Material, Rigs, Density, Status, Latitude, Longitude and Reports. Amount remains stored but hidden. There is no bottom details panel or State reference/Last Update/Last Report column.
- **Start Tracking** navigates to the selected canonical deposit. Valid live Status.json radius takes precedence; invalid/missing live radius falls back to the canonical finite positive radius. Invalid radii are never used in distance calculations.
- **Status Report** offers **Report Active** and **Report Depleted**, even to confirm the same state again. Select a canonical deposit, then confirm the named deposit/state. No bookmark is required. Cancel sends nothing. Read-only keys cannot report.
- **▲ ▼** move the complete Companion section one place at a time. The plugin stores only its own position preference and restores it after EDMC restarts. Arrows are disabled at limits or while busy. Unknown host layouts disable ordering safely.
- **Open Finder** launches the configured desktop EXE.

## Sync results and retries

The summary is **N Synced · M Skipped · P Pending**.

- **Synced**: confirmed by the Worker, or locally unchanged since a previous confirmed sync. An invariant sync sends no new batch.
- **Skipped**: a definite validation or temporal rejection such as STALE_UPDATE or ACTIVE_TRANSITION_UNVERIFIABLE. Edit or re-mark the source to supply an eligible real version; repeating identical source data is not a recovery.
- **Pending**: temporary errors, authentication problems or an uncertain receipt. For recoverable bookmarks use **Sync Bookmarks** again; fix API Key/Write permissions first when indicated.

Requests contain at most **five reports**, with pacing. Successful items are retained when other items/batches fail. HTTP 429 stops later sends for that Commander; wait as directed before manually retrying. There is no automatic resend queue. The client never invents source timestamps.

Direct reports have a separate pending store. A lost receipt keeps the original Commander, deposit, state and operation UUID across restarts. Use **Status Report → Retry pending Status Report**. A retry retains the original event/time and does not create another event. A new confirmed deliberate report uses a new UUID. Success is shown only after a valid Worker receipt; responses from an old Commander session are ignored.

## Shared state and RhinoSpotter 6.6.0

RhinoSpotter `marked_at` is the original bookmark time. `updated_at` is Edit/Re-mark time and can be None. Tons mined, Mark depleted and automatic 40-day removal of Depleted do not necessarily advance it. API timestamps with a space and six decimal places are preserved.

Individual reports remain separate. The Worker can accept a strictly newer valid depletion time without a newer content version only if all other content/technical values are unchanged. An unversioned Active transition is not forced; it is Skipped with an explanation. An Active bookmark, Re-mark or Edit is not automatically proof of a new shared Active observation.

Shared state comes from retained valid depletion evidence or explicit direct reports, preserving the legacy baseline. Later comparable evidence wins; conflicting equal times resolve conservatively to Depleted. No automatic regeneration exists in this database. Rigs/Density stay unchanged in v1.0.5.

**Status** shows Active or Depleted with UTC calendar-day age when a complete valid time exists. A date-only legacy reference is displayed as its original date, without inventing a time. Provenance and original timestamps remain in the data; the compact GUI does not add a details panel.

## Updates and packaging

Automatic checks use the latest stable GitHub release and detect the companion version from the versioned ZIP asset name.

`build_companion_release.ps1` is prepared to package the 20 modules declared in `release_manifest.json`, this README and LICENSE only. It stages the EDHF_Alliance_Community_Deposits folder and writes to `release/v1.0.6/`. Smoke guards, synthetic plugins, caches, personal configuration, keys, tests and admin tools are excluded.

Use the same packaging script with **-IncludeInstaller** to build both packages from the checked staging payload with Inno Setup 7.
