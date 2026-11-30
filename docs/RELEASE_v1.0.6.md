# v1.0.6 release candidate

v1.0.5 remains the published stable version. The v1.0.6 packages are Windows release candidates.

## Finder

- Select a saved Commander in Settings → Community Deposits or type a name and save it. Finder remembers the selected profile and stores API keys in Windows Credential Manager.
- Support Systems uses a required Reference system. It finds Fortified systems within 20 LY and Strongholds within 30 LY. Faction and Power can further narrow results.
- Sync previews distinguish records ready to send from unchanged records already confirmed. Results separate new, modified, matched, unchanged, skipped and Sync Pending records.

- Planet searches support Metallic Magma and Rocky Magma Volcanism filters with planet type and Only Landables constraints. Result filters group supported variants while cells retain original names.
- Finder results abbreviate Body and Ring for display while preserving underlying data.

## EDMC companion

- The main panel is **Alliance Community Deposits**. EDMC 6.1.2 lists **EDHF_Alliance_Community_Deposits v. 1.0.6** in Settings → Plugins.
- A per-user Windows setup EXE is available alongside the manual ZIP. During an upgrade from v1.0.5, the setup moves the old companion outside the active plugins directory before installing the new package. Follow the companion guide for manual ZIP migration and rollback.
- The compact System Deposits table keeps headers fixed, shows abbreviated bodies, and adjusts the Status column after a direct report. Long names wrap in the tracker and Status Report confirmation. Status Report Pending uses its existing separate retry command.

## Packages and requirements

- **ED-Hotspots-Finder-Rings-and-Planets-v1.0.6.exe** is the standalone Finder for Windows. Its bundled Python runtime is included.
- **Hotspots-Finder-EDMC-Plugin-v1.0.6.zip** contains the manual EDMC package and is the asset name recognised by the EDMC updater.
- **Hotspots-Finder-EDMC-Plugin-Setup-v1.0.6.exe** installs only the EDMC companion. Close EDMC before upgrading and confirm its active plugin location. The setup supports local Windows directories. It keeps previous companion files outside the plugin directory for recovery.
- Verify all three files against **SHA256.txt**. Community Deposits requires an authorised API key. Read permits browsing. Sync and direct reports require Write. RhinoSpotter is used for bookmark Sync. EDMC continues to identify the Commander from game data.

[Installation, migration and rollback](EDMC_COMPANION.md) · [RhinoSpotter integration](RHINOSPOTTER.md) · [Frontier credits](../README.md#frontier-credits)

## Coordinated backend release

Production geographic matching uses a 150-metre inclusive limit. Rigs consensus, protected administrative corrections, canonical corrections, report reassociation and retirement are active in production after the rollout of migrations 0008–0011. Both clients can show available refusal reasons in Sync Pending. See [Community Deposits](COMMUNITY_DEPOSITS.md) and [Sync troubleshooting](SYNC_TROUBLESHOOTING.md).

## Candidate verification

The isolated regression suite passed 227 tests with Pillow. The Finder GUI and the companion in the complete EDMC 6.1.2 process were exercised against staging using isolated profiles. The final portable Finder EXE, companion ZIP and companion setup were built and checked against their approved revisions. The final frozen Finder passed manual testing, including live theme changes in Settings.

## Publication checks

- Confirm the applicable Frontier permission for the Alliance/Mahon logo and any other Frontier assets used by the Finder. The requested attribution matches the Finder credits and README. The official media rules page previously returned HTTP 403, so asset permission remains unverified.
- Verify the final portable EXE, installer and ZIP, including payload parity, checksums and the supported EDMC destination detection paths.
- Approve the final source change, then publish the reviewed v1.0.6 revision and upload the three exact assets plus SHA256.txt. Verify asset names and hashes after upload. Retain the stable v1.0.5 files and history.

