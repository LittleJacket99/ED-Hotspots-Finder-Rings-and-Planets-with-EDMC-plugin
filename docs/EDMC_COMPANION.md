# EDMC companion — Alliance Community Deposits

The companion brings the shared planetary deposit database into EDMarketConnector. It appears as **Alliance Community Deposits** in the main panel and as **EDHF_Alliance_Community_Deposits** in Settings > Plugins.

Access requires a valid API key issued to a verified Edmund Mahon pledged CMDR. The desktop Finder is a separate, optional application.

## Downloads

| Package | Use |
| --- | --- |
| [Windows Setup EXE](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/download/v1.0.8/Hotspots-Finder-EDMC-Plugin-Setup-v1.0.8.exe) | Recommended: automatic installation and upgrade |
| [Manual ZIP](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/download/v1.0.8/Hotspots-Finder-EDMC-Plugin-v1.0.8.zip) | Alternative: manual installation |

Choose **one** package. Both contain the same companion. Verify downloads against [SHA256.txt](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/download/v1.0.8/SHA256.txt).

## Install with the Windows setup

1. Close EDMC completely, including its tray icon.
2. Run the Setup as the Windows user who runs EDMC.
3. Confirm the active plugin directory shown by the installer. If it differs from EDMC Settings > Plugins, select the correct directory.
4. Complete installation and restart EDMC.

The installer automatically replaces recognised previous v1.0.5/v1.0.8 copies. No manual moving, renaming or deletion is necessary. Settings, credentials and Sync state are preserved.

The temporary recovery backup is deleted after successful activation. If replacement fails, Setup attempts to restore the previous installation. If recovery or cleanup fails, follow the installer message identifying the affected files. Do not remove recovery files before resolving the failure. Unrecognised or unsafe destinations are blocked for review.

## Manual ZIP installation

1. Locate your active plugin directory in EDMC Settings > Plugins. The default on Windows is `%LOCALAPPDATA%\EDMarketConnector\plugins`.
2. Close EDMC and Finder.
3. Extract the ZIP outside the active plugin directory.
4. Move any existing companion folder (`EDHF_Community_Navigator` or `EDHF_Alliance_Community_Deposits`) outside Plugins before copying the new `EDHF_Alliance_Community_Deposits` folder into it.
5. Check that the new folder contains `load.py` and restart EDMC.

Keep only one active companion copy. Preserve your EDMC settings, Windows credentials, `%APPDATA%\HotspotsFinder` and the separate RhinoSpotter plugin.

## Upgrade from v1.0.5

Use the Windows Setup for automatic replacement, or follow the manual ZIP instructions above. For a voluntary downgrade, close EDMC and replace the active companion with a previous release ZIP or your own code backup. Keep just one active copy. The Setup does not retain its temporary backup after success.

To uninstall, close EDMC and remove the companion folder from its active Plugins directory. Setup has no registered uninstaller.

## Configuration

Use **Configure Community API Keys** to save your Commander-specific API key. Keys are masked and stored in Windows Credential Manager, shared with Finder. Read permits browsing and tracking; Write permits contributions and Status Reports.

Install [RhinoSpotter](RHINOSPOTTER.md) separately if you want to contribute bookmarks. It is not required for browsing, tracking or direct Status Reports.

## Commands and credentials

| Command | Purpose |
| --- | --- |
| **Sync Bookmarks** | Preview and contribute new or changed RhinoSpotter bookmarks. |
| **Scan System** | Search the shared database for deposits in your current system. |
| **Open Deposits / Refresh Deposits** | Reopen cached results or refresh them when available. |
| **Status Report** | Confirm a deposit as Active or Depleted. |
| **Start Tracking** | Navigate to a selected deposit using the compact HUD. |
| **Open Finder** | Launch the configured desktop EXE. |

Use the title arrows to move the companion panel within EDMC. Its position is remembered.

<p align="center"><img src="images/edmc-plugin-panel.png" width="400" alt="EDMC companion panel"></p>

<p align="center"><img src="images/edmc-plugin-results.png" width="500" alt="System Deposits (coordinates redacted)"></p>

<p align="center"><img src="images/edmc-plugin-tracker.png" width="200" alt="Navigation HUD"></p>

## Status Report

Select a deposit and choose **Report Active** or **Report Depleted**, then confirm the selected deposit and state. A RhinoSpotter bookmark is not required. Report only the state you have actually observed.

If confirmation is uncertain, use **Status Report → Retry pending Status Report**. This retries the same operation rather than creating a duplicate. Pending operations survive restart. See [troubleshooting](SYNC_TROUBLESHOOTING.md#status-report).

## Sync and shared state

Preview and confirm contributions. The summary distinguishes **Synced**, **Skipped** and **Pending** records. Unchanged confirmed bookmarks are not resent. A local Active bookmark does not automatically reactivate a shared deposit.

See [Community Deposits](COMMUNITY_DEPOSITS.md), [RhinoSpotter integration](RHINOSPOTTER.md) and [Sync troubleshooting](SYNC_TROUBLESHOOTING.md).

## Update channel

The companion checks the latest stable GitHub release using the versioned ZIP asset. See the [companion changelog](COMPANION_RELEASE_NOTES.md) and [build guide](BUILD_FROM_SOURCE.md).

[Back to README](../README.md)
