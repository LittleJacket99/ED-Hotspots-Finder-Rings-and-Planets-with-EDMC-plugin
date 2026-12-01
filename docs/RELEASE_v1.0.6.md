# v1.0.6 stable release

v1.0.6 is the current stable release. The [GitHub Release](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/tag/v1.0.6) contains the portable Finder and two alternative EDMC companion packages. Previous release notes and checksums remain available in the [changelog](../RELEASE_NOTES.md).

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
- A per-user Windows setup EXE is available alongside the manual ZIP. During an upgrade from v1.0.5, the setup moves the old companion outside the active plugins directory before installing the new package. Follow the companion guide for manual ZIP migration and rollback.
- The compact System Deposits table keeps headers fixed, shows abbreviated bodies, and adjusts the Status column after a direct report. Long names wrap in the tracker and Status Report confirmation. Status Report Pending uses its existing separate retry command.
- System Deposits uses automatic natural Body → Location → Material → Rigs ordering. Manual sorting/filter controls and Reset Filters were removed to keep the window lightweight; vertical and horizontal scrolling remain aligned with fixed headers.
- Tracker geometry starts at 300 × 122 pixels and grows for long names; material and Location use separate lines. Existing saved positions, dragging, closing and navigation logic are preserved.
- Sync Pending displays concise available rejection reasons. Start Tracking and Status Report retain the original selected deposit identity; direct-report retry preserves its Pending UUID.

## Packages and requirements

- **ED-Hotspots-Finder-Rings-and-Planets-v1.0.6.exe** is the standalone Finder for Windows. Its bundled Python runtime is included.
- **Hotspots-Finder-EDMC-Plugin-v1.0.6.zip** contains the manual EDMC package and is the asset name recognised by the EDMC updater.
- **Hotspots-Finder-EDMC-Plugin-Setup-v1.0.6.exe** installs only the EDMC companion. Close EDMC before upgrading and confirm its active plugin location. The setup supports local Windows directories. It keeps previous companion files outside the plugin directory for recovery.
- Verify all three files against **SHA256.txt**. Community Deposits requires an authorised API key. Read permits browsing. Sync and direct reports require Write. RhinoSpotter is used for bookmark Sync. EDMC continues to identify the Commander from game data.

[Installation, migration and rollback](EDMC_COMPANION.md) · [RhinoSpotter integration](RHINOSPOTTER.md) · [Frontier credits](../README.md#frontier-credits)

## Coordinated backend release

Production geographic matching uses a 150-metre inclusive limit. Rigs consensus, protected administrative corrections, canonical corrections, report reassociation and retirement are active in production after the rollout of migrations 0008–0011. Both clients can show available refusal reasons in Sync Pending. See [Community Deposits](COMMUNITY_DEPOSITS.md) and [Sync troubleshooting](SYNC_TROUBLESHOOTING.md).

## Release verification

The isolated Finder/EDMC regression suite passed **231/231 tests** with Pillow after removal of the permissions indicator, with zero attempted network or real Credential Manager access. The subsequent commit changed only the icon, so the functional suite was not repeated for that asset-only change. Earlier integrated client checks used staging and isolated profiles, including the complete EDMC 6.1.2 process.

The final Finder EXE was built by the official Windows BAT from application revision **ffecadf8606f35788cf3fca8d6cc035df3551582**. The build verified resources and every Windows icon variant against the approved ICO. Its manual frozen acceptance test passed; preceding manual checks also covered the Settings theme fix and grouped Community distance. The companion ZIP and setup retain their previously approved bytes. Their 22-file payload is identical to the current companion sources, and the isolated installed setup payload matches the ZIP byte for byte. Documentation-only revisions do not change these artifact checksums.

## Final artifacts

The verified v1.0.6 release files are listed below. The Finder is portable; the companion ZIP and setup are alternative installation methods. Download all files from the [v1.0.6 GitHub Release](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/tag/v1.0.6) and compare the chosen package against its SHA256.txt.

| File | Size (bytes) |
| --- | ---: |
| `ED-Hotspots-Finder-Rings-and-Planets-v1.0.6.exe` | 23,946,694 |
| `Hotspots-Finder-EDMC-Plugin-v1.0.6.zip` | 69,833 |
| `Hotspots-Finder-EDMC-Plugin-Setup-v1.0.6.exe` | 2,224,240 |

The release's **SHA256.txt** must contain:

```text
3e90ea360410e9414aa6db9262b18dd72dcd95c7e8f02abaa420a1c5c146d400  ED-Hotspots-Finder-Rings-and-Planets-v1.0.6.exe
720d93e5af8e962a27655444e1aa00a3e96750a1d36ea9190f536c817408b3fd  Hotspots-Finder-EDMC-Plugin-v1.0.6.zip
92cb19f761c7a8de6eded51170df257aeeb9831128a49667d075848007f61ab4  Hotspots-Finder-EDMC-Plugin-Setup-v1.0.6.exe
```

## Publication checks

- Confirm the applicable Frontier permission for the Alliance/Mahon logo and any other Frontier assets used by the Finder. The requested attribution matches the Finder credits and README. The official media rules page previously returned HTTP 403, so asset permission remains unverified.
- Verify the final portable EXE, installer and ZIP, including payload parity, checksums and the supported EDMC destination detection paths.
- Approve the final source change, then publish the reviewed v1.0.6 revision and upload the three exact assets plus SHA256.txt. Verify asset names and hashes after upload. Retain the stable v1.0.5 files and history.

