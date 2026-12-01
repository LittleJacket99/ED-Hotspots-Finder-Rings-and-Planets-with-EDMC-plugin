# v1.0.6 stable release

The v1.0.6 [GitHub Release](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/tag/v1.0.6) is the latest available stable release and includes the corrected Setup. The release tag points to revision **f54f73826f49e3297c5433902686ca907d92b7f9**. Previous release notes and checksums remain available in the [changelog](../RELEASE_NOTES.md).

## Finder

- Select a saved Commander in Settings → Community Deposits or type a name and save it. Finder remembers the selected profile and stores API keys in Windows Credential Manager.
- Support Systems uses a required Reference system. It finds Fortified systems within 20 LY and Strongholds within 30 LY. Faction and Power can further narrow results.
- Sync previews distinguish records ready to send from unchanged records already confirmed. Results separate new, modified, matched, unchanged, skipped and Sync Pending records.
- Planet searches support Metallic Magma and Rocky Magma Volcanism filters with planet type and Only Landables constraints. Result filters group supported variants while cells retain original names.
- Finder results abbreviate Body and Ring for display while preserving underlying data.
- Systems results sort Population and Powerplay Progress numerically without changing their displayed formatting.
- Community results show System and Distance (LY) once per consecutive system group. Underlying values remain available after sorting, filtering and column rearrangement.
- Settings adopts theme changes immediately, including consecutive Deep Black/Green Warm changes and reopening the window.
- The Windows application icon has transparent 32-bit variants optimised for 16, 24, 32, 48, 64 and 256 pixels, used by both the Tk window and EXE.
- Removed the redundant permissions indicator and its separate background probe. Commander/API Key storage, authenticated reads and pre-Sync Write checks are retained, together with protection against obsolete asynchronous results.
- Restored themed Max LY fields in enabled/disabled states. Refined the Planets/Community Deposits proportions and the System Input help layout without changing the window size. Support Systems help highlights Acquisition targets while retaining support for other Reference systems.
- Nakato Kaine appears alphabetically in the general Power list; Edmund Mahon remains prioritised.
- Reference Tables includes Rhino Mining Guide. RhinoSpotter remains an independent Fumlop project; Settings links to its repository instead of the former Get RhinoSpotter button. Integration and Sync are retained.

## EDMC companion

- The main panel is **Alliance Community Deposits**. EDMC 6.1.2 lists **EDHF_Alliance_Community_Deposits v. 1.0.6** in Settings → Plugins.
- A per-user Windows setup EXE is available alongside the manual ZIP. For recognised v1.0.5/v1.0.6 installations, Setup replaces the previous companion automatically: no manual moving, renaming or deletion of the old plugin folder is required. Close EDMC and confirm its active plugin directory. Setup temporarily moves the old companion outside Plugins for rollback, then deletes its own backup/workspace after successful activation. Failed rollback retains recovery files. Manual ZIP backups are user-managed and remain untouched; follow the companion guide for manual migration and rollback.
- The compact System Deposits table keeps headers fixed, shows abbreviated bodies, and adjusts the Status column after a direct report. Long names wrap in the tracker and Status Report confirmation. Status Report Pending uses its existing separate retry command.
- System Deposits uses automatic natural Body → Location → Material → Rigs ordering. Manual sorting/filter controls and Reset Filters were removed to keep the window lightweight; vertical and horizontal scrolling remain aligned with fixed headers.
- Tracker geometry starts at 300 × 122 pixels and grows for long names; material and Location use separate lines. Existing saved positions, dragging, closing and navigation logic are preserved.
- Sync Pending displays concise available rejection reasons. Start Tracking and Status Report retain the original selected deposit identity; direct-report retry preserves its Pending UUID.

## Packages and requirements

- **ED-Hotspots-Finder-Rings-and-Planets-v1.0.6.exe** is the standalone Finder for Windows. Its bundled Python runtime is included.
- **Hotspots-Finder-EDMC-Plugin-v1.0.6.zip** contains the manual EDMC package and is the asset name recognised by the EDMC updater.
- **Hotspots-Finder-EDMC-Plugin-Setup-v1.0.6.exe** installs only the EDMC companion. Close EDMC before upgrading and confirm its active plugin location. The corrected Setup supports local Windows directories and uses temporary backup files only for installation recovery; it does not keep a backup after successful activation.
- Verify all three files against **SHA256.txt**. Community Deposits requires an authorised API key. Read permits browsing. Sync and direct reports require Write. RhinoSpotter is used for bookmark Sync. EDMC continues to identify the Commander from game data.

[Installation, migration and rollback](EDMC_COMPANION.md) · [RhinoSpotter integration](RHINOSPOTTER.md) · [Frontier credits](../README.md#frontier-credits)

## Coordinated backend release

Production geographic matching uses a 150-metre inclusive limit. Rigs consensus, protected administrative corrections, canonical corrections, report reassociation and retirement are active in production after the rollout of migrations 0008–0011. Both clients can show available refusal reasons in Sync Pending. See [Community Deposits](COMMUNITY_DEPOSITS.md) and [Sync troubleshooting](SYNC_TROUBLESHOOTING.md).

## Release verification

The isolated Finder/EDMC regression suite passed **231/231 tests** with Pillow after removal of the permissions indicator, with zero attempted network or real Credential Manager access. The subsequent commit changed only the icon, so the functional suite was not repeated for that asset-only change. Earlier integrated client checks used staging and isolated profiles, including the complete EDMC 6.1.2 process.

The final Finder EXE was built by the official Windows BAT from application revision **ffecadf8606f35788cf3fca8d6cc035df3551582**. The build verified resources and every Windows icon variant against the approved ICO. Its manual frozen acceptance test passed; preceding manual checks also covered the Settings theme fix and grouped Community distance. Finder and the companion ZIP retain their previously approved bytes.

The replacement Setup corresponds to installer revision **157613a6beae8dfab539747ac53cd746479d4c33**. It was compiled with Inno Setup 7.1.1 and promoted from the exact tested candidate without recompilation. All six native isolated scenarios passed: clean installation, v1.0.5 upgrade, repeated v1.0.6 reinstall, both recognised folders, replacement failure with complete rollback, and forced rollback failure preserving recovery files. Successful installations left no new backup/workspace; pre-existing backups and synthetic settings, credential state, fingerprints and Pending data were preserved. The real Windows Credential Manager was not used. All 18 packaging tests passed. These checks were not repeated during promotion.

The companion's 22-file payload is identical to the current sources, and the tested installed Setup payload matches the unchanged ZIP byte for byte. Documentation-only revisions do not change these artifact checksums.

## Final artifacts

The table and checksums below identify the published artifacts. Finder and ZIP are unchanged; Setup is the corrected, already-tested installer. The Finder is portable; the companion ZIP and setup are alternative installation methods. All four downloads are available from the [v1.0.6 Release](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/tag/v1.0.6).

| File | Size (bytes) |
| --- | ---: |
| `ED-Hotspots-Finder-Rings-and-Planets-v1.0.6.exe` | 23,946,694 |
| `Hotspots-Finder-EDMC-Plugin-v1.0.6.zip` | 69,833 |
| `Hotspots-Finder-EDMC-Plugin-Setup-v1.0.6.exe` | 2,167,991 |

The replacement release's **SHA256.txt** contains:

```text
3e90ea360410e9414aa6db9262b18dd72dcd95c7e8f02abaa420a1c5c146d400  ED-Hotspots-Finder-Rings-and-Planets-v1.0.6.exe
720d93e5af8e962a27655444e1aa00a3e96750a1d36ea9190f536c817408b3fd  Hotspots-Finder-EDMC-Plugin-v1.0.6.zip
b86b2b291f81e16d83b6f414e06aac908b786f4f222b7f7038f3bce0b1b3b7af  Hotspots-Finder-EDMC-Plugin-Setup-v1.0.6.exe
```

For provenance only, the superseded Setup from the withdrawn release was **2,224,240 bytes**, SHA256 `92cb19f761c7a8de6eded51170df257aeeb9831128a49667d075848007f61ab4`. It retained backups after success and is not the replacement installer. That older binary and its original checksum file are preserved locally.

## Publication checks

- Confirm the applicable Frontier permission for the Alliance/Mahon logo and any other Frontier assets used by the Finder. The requested attribution matches the Finder credits and README. The official media rules page previously returned HTTP 403, so asset permission remains unverified.
- Verify the final portable EXE, installer and ZIP, including payload parity, checksums and the supported EDMC destination detection paths.
- Approve the final source change, then publish the reviewed v1.0.6 revision and upload the three exact assets plus SHA256.txt. Verify asset names and hashes after upload. Retain the stable v1.0.5 files and history.

