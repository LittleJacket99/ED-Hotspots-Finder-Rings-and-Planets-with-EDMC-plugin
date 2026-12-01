# EDMC Companion - v1.0.6

The main EDMC panel is **Alliance Community Deposits**. EDMC 6.1.2 shows **EDHF_Alliance_Community_Deposits v. 1.0.6** in Settings > Plugins. EDMC adds the hook name in parentheses when it differs from the folder name.

Choose either the per-user Windows setup or the manual ZIP. Both deploy the same companion payload. The portable Finder EXE is a separate download.

The latest stable downloads are in the [v1.0.6 Release](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/tag/v1.0.6): [corrected Windows setup](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/download/v1.0.6/Hotspots-Finder-EDMC-Plugin-Setup-v1.0.6.exe) or [manual ZIP](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/download/v1.0.6/Hotspots-Finder-EDMC-Plugin-v1.0.6.zip). Compare the chosen package against [SHA256.txt](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/download/v1.0.6/SHA256.txt). The [v1.0.6 notes](RELEASE_v1.0.6.md#final-artifacts) list the current verified checksums and identify the superseded Setup separately.

## Upgrade from v1.0.5

**Manual ZIP upgrade:** follow these steps when replacing the companion yourself. The Windows setup automates the replacement as described below; it does not retain a rollback copy after a successful installation.

1. Find the active plugin directory in EDMC Settings > Plugins, then close EDMC and Finder. Use the configured directory if it differs from the default.
2. Extract **Hotspots-Finder-EDMC-Plugin-v1.0.6.zip** to a staging directory outside the active plugin directory. Verify that **EDHF_Alliance_Community_Deposits/load.py** is present.
3. Move **EDHF_Community_Navigator** to a code backup directory outside the active plugin directory. If both companion folders already exist, resolve the duplicate before restarting EDMC.
4. Move the prepared **EDHF_Alliance_Community_Deposits** folder into the active plugin directory. Confirm it is the only copy of this companion, then restart EDMC. For a clean install, skip the old-folder backup.
5. To roll back, close EDMC, move the new folder out of the active plugin directory, and restore the backup under its original folder name before restarting.

Preserve EDMC settings, Windows credentials, %APPDATA%\HotspotsFinder (including Sync state and Pending reports), and the adjacent RhinoSpotter plugin. Manual ZIP backups are under your control; Setup does not remove them.

## Install with the Windows setup

Run **Hotspots-Finder-EDMC-Plugin-Setup-v1.0.6.exe** as the Windows user who runs EDMC. Confirm the plugin directory shown by Setup. It checks the EDMC TOML configuration first and consults the legacy registry when the TOML is absent. If detection cannot establish a reliable destination, verify it in the wizard. The suggested default is %LOCALAPPDATA%\EDMarketConnector\plugins. Custom paths on local drives are supported. Close EDMC completely, including its tray icon, before proceeding.

For a recognised v1.0.5 or v1.0.6 installation, Setup performs the replacement automatically. You do not need to extract the ZIP or manually move, rename or delete the previous companion folder. The manual steps above apply only when you choose ZIP installation. Unrecognised or unsafe destinations still require review rather than automatic deletion.

Setup stages the payload and temporarily moves recognised previous companion folders to a fresh **EDHF-companion-backup** workspace beside the plugin directory. Once the new companion is activated, Setup deletes that workspace and the backups it created. It does not enumerate or remove pre-existing backups or unrelated folders, and it does not change settings, Windows credentials, fingerprints or Pending state.

A failed replacement restores moved folders using the existing rollback mechanism. If rollback cannot restore every folder, the workspace is retained and the error identifies its location. Keep EDMC closed and review that backup before recovery. If Windows prevents cleanup after successful activation, Setup reports the temporary files it could not remove; the new companion stays installed. An interrupted process may also require manual review of its workspace.

Setup's automatic rollback protects a failed installation, not a later voluntary downgrade. To retain a manual recovery copy after success, create your own backup outside Plugins before running Setup or retain the previous release ZIP. Such pre-existing backups are left untouched.

To switch from setup to ZIP, close EDMC, move the installed companion folder to a backup outside the plugin directory and place the verified ZIP folder in its place. Setup deploys only the companion folder. To remove it, move that folder out of the active plugin directory with EDMC closed. Setup has no registered uninstaller, so a manual ZIP upgrade can replace the setup files without leaving a stale uninstall entry.

## Build the packages locally

Run **scripts/build_companion_release.ps1** for the ZIP or pass **-IncludeInstaller** for both packages. Install Inno Setup 7 using the official download page and pass **-IsccPath** if the compiler is outside the standard directories. The **-OutputDirectory** option supports isolated verification. Both formats use the manifest's 20 modules plus README and LICENSE from the same staging directory. Verify the hashes in SHA256.txt before installing.

[Official Inno Setup downloads](https://jrsoftware.org/isdl.php)

## Commands and credentials

- Sync Bookmarks reads RhinoSpotter's public API and asks for confirmation. Scan System loads authenticated pages; Open Deposits reopens the cached system; Refresh Deposits refreshes stale data.
- System Deposits contains the compact community table and Status Report/Start Tracking below it. Amount, update columns and lower details panel are absent. Rigs and Density display the canonical values returned by the service; the table does not edit them.
- Configure Community API Keys uses masked input and Windows Credential Manager. Read permits browsing/tracking; Write permits Sync and direct events. Permissions refresh on key changes without restarting, and stale asynchronous responses cannot grant old permissions.
- Start Tracking uses canonical target coordinates and a finite positive live radius or canonical fallback. Travel/approach guidance, heading and altitude-aware calculations are retained.
- The small title arrows move the whole section, preserving internal widget order. Their preference survives restart. Host geometry is checked before moving; limits/busy/unsupported layouts disable the arrows.

## Status Report

Select a canonical community deposit and choose Report Active or Report Depleted. Both options remain available for deliberate confirmations. Confirm the named deposit/state before sending; Cancel sends nothing. A valid Write key is required, but no RhinoSpotter bookmark is required. The Worker derives Commander from the key and records UTC database time.

A new confirmed click creates a new UUID/event, even for the same state. A technical retry reuses the original UUID. On an uncertain receipt the GUI shows **Status Report not confirmed. Use Status Report → Retry pending Status Report.** The operation survives restart; its menu entry disappears after a valid success receipt. No optimistic update or automatic retry queue is used. HTTP 429 waiting and credential errors remain explicit.

## Sync and shared state

Bookmark requests contain at most five reports. Synced is confirmed/previously confirmed unchanged; Skipped is a definite source/validation rejection; Pending is recoverable or uncertain. Bookmark recovery uses Sync Bookmarks; direct-event recovery uses the Status Report menu. Failed source versions are not silently counted as successful. Sync Pending shows a concise reason where available. See [Sync troubleshooting](SYNC_TROUBLESHOOTING.md). Source timestamps and stable identity are preserved, including RhinoSpotter 6.6.0 nullable updated_at.

Individual snapshots never substitute for direct Active observations. The Worker preserves legacy baseline and monotonic verified depletion separately, resolving shared Active/Depleted with valid depletion times and explicit recorded_at events. Neither Sync time nor updated_at alone ranks shared observations. There is no automatic regeneration. Status uses calendar-day UTC age for precise dates and the original date for partial historical references.

## Update channel

Automatic checks use the latest stable GitHub release. EDMC identifies companion updates from the versioned ZIP asset name.
