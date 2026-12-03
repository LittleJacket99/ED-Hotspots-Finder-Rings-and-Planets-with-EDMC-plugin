# Alliance Community Deposits — EDMC companion

EDMarketConnector plugin for ED Hotspots Finder - Rings & Planets.

The shared database is exclusively accessible to verified Edmund Mahon pledged CMDRs with an authorised API key.

## Installation

Choose either the Windows Setup EXE or the manual ZIP from the [stable release](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/tag/v1.0.7). The portable Finder is a separate application.

- **Setup (recommended):** close EDMC completely, run the installer as your normal Windows user and confirm the active plugin directory. Recognised previous versions are replaced automatically. The temporary backup is cleaned after successful activation; if recovery fails, follow the installer message.
- **Manual ZIP:** locate the active EDMC plugin directory, close EDMC and Finder, move any previous companion folder outside Plugins, then extract the new `EDHF_Alliance_Community_Deposits` folder there. Keep only one active copy.

Existing settings and credentials are preserved. Verify downloads against the release checksum file. See the [complete EDMC guide](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/blob/main/docs/EDMC_COMPANION.md).

## Access and commands

Use **Configure Community API Keys** to configure your Commander-specific key. Read allows browsing and tracking; Write allows contributions and direct Status Reports. Keys are stored in Windows Credential Manager.

- **Sync Bookmarks:** preview and contribute eligible new or modified RhinoSpotter bookmarks.
- **Scan System:** retrieve shared deposits in the current system.
- **Status Report:** confirm an observed Active or Depleted state.
- **Start Tracking:** navigate to a selected shared deposit.
- **Open Finder:** open the configured desktop EXE.

RhinoSpotter is a separate project by Fumlop and is required only for bookmark Sync, not browsing, tracking or direct Status Reports.

## Sync results and retries

**Synced** means confirmed or previously confirmed unchanged. **Skipped** means a known invalid, outdated or unverifiable source record. **Pending** means a contribution requires review or a manual retry.

For bookmark retries, use **Sync Bookmarks** after resolving the displayed issue. For an uncertain direct report, use **Status Report → Retry pending Status Report** to preserve the original operation and avoid duplicate events.

A local Active bookmark or RhinoSpotter's automatic 40-day depletion reset does not automatically reactivate a shared deposit.

## Documentation

- [EDMC companion guide](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/blob/main/docs/EDMC_COMPANION.md)
- [Community Deposits](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/blob/main/docs/COMMUNITY_DEPOSITS.md)
- [RhinoSpotter integration](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/blob/main/docs/RHINOSPOTTER.md)
- [Sync troubleshooting](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/blob/main/docs/SYNC_TROUBLESHOOTING.md)
- [Privacy](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/blob/main/docs/PRIVACY.md)
- [Build from source](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/blob/main/docs/BUILD_FROM_SOURCE.md)
