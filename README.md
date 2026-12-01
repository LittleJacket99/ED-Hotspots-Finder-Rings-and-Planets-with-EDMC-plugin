<p align="center">
  <img src="assets/ED_Hotspots_Finder.png" width="420" alt="ED Hotspots Finder - Rings & Planets">
</p>

<h1 align="center">ED Hotspots Finder - Rings & Planets + EDMC Plugin</h1>


<p align="center">
  <a href="docs/RELEASE_v1.0.6.md">v1.0.6 (temporarily withdrawn)</a>
  ·
  <a href="docs/RELEASE_v1.0.6.md">v1.0.6 release notes</a>
  ·
  <a href="RELEASE_NOTES.md">Changelog</a>
</p>

The **v1.0.6 Release remains temporarily withdrawn**. The corrected Setup and consolidated replacement artifacts are approved locally and await republication. **v1.0.5** is the latest available stable release. The v1.0.6 links below will become available again after republication; its existing tag is unchanged. See the [release notes](docs/RELEASE_v1.0.6.md) for package status, the new Setup checksum and the upgrade from v1.0.5. [Previous releases and their published checksums](RELEASE_NOTES.md) remain available.

This project includes two connected tools for **Elite Dangerous**:

- **[ED Hotspots Finder - Rings & Planets](#finder)** — the desktop application for multi-system search, filtering and analysis across rings, hotspots, planets and Community Deposits database.
- **[Hotspots Finder EDMC Plugin](#edmc-plugin)** — the lightweight in-game companion for synchronizing RhinoSpotter bookmarks, checking Community Deposits shared in your current system and tracking selected surface deposits.

Both tools use the same **Community Deposits** database service: the Finder is the main search and analysis client, while the EDMC Plugin provides quick access to the same shared data during gameplay.
- **[Community Deposits](#community-deposits)** — the shared database of player-reported planetary surface deposits.
- **[RhinoSpotter integration](#rhinospotter-integration)** — allows to feed the database. 
- **[Quick start](#quick-start)**


<a id="finder"></a>

## ED Hotspots Finder - Rings & Planets

**ED Hotspots Finder - Rings & Planets** is a Windows companion for **Elite Dangerous** designed to search and analyze multiple star systems at once.

Its main goal is to help commanders identify systems that satisfy specific requirements, with a particular focus on **Powerplay-oriented system research**.

You can provide a list of systems manually or discover systems through filters such as **Power**, **Power State**, **Faction**, **Reference System** and **Distance**. The selected systems can then be searched for the characteristics you actually need: specific **ring types**, **mining hotspots**, **pristine reserves**, **planet types**, **landable bodies**, **volcanism** and other planetary information.

Instead of checking systems one by one across different tools, ED Hotspots Finder is designed to reduce a large candidate area to the systems that actually match the requirements of a Powerplay task or other targeted search.

<p align="center">
  <img src="docs/images/main-interface.png" width="1200" alt="ED Hotspots Finder main interface">
</p>

**Main features**


- Search many systems in a single operation.
- Manual **System Input** with automatic Spansh name normalization.
- System discovery through **Faction**, **Power**, **Power State**, **Reference System** and distance filters.
- Search for specific ring types and mining hotspots.
- Filter hotspots by commodity and pristine reserve status.
- Search planets by body type, landability and volcanism.
- View arrival-distance and other body information where available.
- Search the shared **Community Deposits** database.
- Synchronize compatible RhinoSpotter discoveries with the community database, uploading only new or modified bookmarks after the local sync state has been initialized.
- Sort and filter result tables directly inside the application.
- Open selected star system in different tools such as INARA, Spansh, EDSM.
- Export results to **CSV** and **XLSX**.
- Expand or restore the results area and open the detailed activity log.
- Choose between **Deep Black** and **Green Warm** themes.
- UI scaling options: 100%, 110%, 115% and 125%.
- Native window resize/maximize/restore, fixed filter layout and explicit Expand Results.
- Settings developer credit and GitHub link; the header includes the original transparent Mahon logo.

Spansh and Community Deposits are community-data sources. Missing or outdated data can affect results; no match is not proof that a system or body contains no relevant feature.

**Powerplay-oriented system research**


The application is particularly useful when a Powerplay task requires searching a large set of systems for specific physical characteristics.

A commander can first define the strategic search area through Powerplay, faction and distance filters, then search the resulting systems for the required hotspot, ring or planetary conditions.

This combines **where to search** with **what the system must contain** in a single workflow.

<p align="center">
  <img src="docs/images/search-results.png" width="1200" alt="ED Hotspots Finder example search results">
</p>

<p align="center"><em>Example search results after applying system and body filters.</em></p>

<a id="edmc-plugin"></a>

## Hotspots Finder EDMC Plugin

The **Hotspots Finder EDMC Plugin**, shown in the main EDMC panel as **Alliance Community Deposits**, is the in-game Community Deposits companion to the desktop Finder.

It is designed for the actions that are most useful while Elite Dangerous is running:

- **Sync Bookmarks** reads RhinoSpotter 5.1+ through `rs_api.py`, compares bookmarks locally by stable ID and fingerprint, and uploads only new or modified records;
- **Scan System** for Community Deposits in the current EDMC system;
- reopen cached results with **Open Deposits** without unnecessary repeat requests;
- use **Refresh Deposits** when relevant synchronized data changed;
- view **Body, Location, Material, Rigs, Density, Status, Latitude, Longitude and Reports**;
- select a deposit and use **Start Tracking** to open the compact navigation HUD;
- confirm a direct **Status Report** as Active/Depleted, without requiring a RhinoSpotter bookmark;
- use **▲ ▼** to move the whole plugin section and retain its position after restart;
- see the target body, material, RhinoSpotter **Location**, relative direction and altitude-aware distance while approaching the deposit;
- launch the desktop Finder directly with **Open Finder**.

The plugin uses the same Community Deposits backend as the desktop application and does not maintain a separate deposit database.

<p align="center">
  <img src="docs/images/edmc-plugin-panel.png" width="650" alt="Hotspots Finder EDMC Plugin panel">
</p>

<p align="center"><em>Compact controls inside EDMarketConnector.</em></p>

<p align="center">
  <img src="docs/images/edmc-plugin-results.png" width="1050" alt="Hotspots Finder EDMC Plugin Community Deposits results">
</p>

<p align="center"><em>Community Deposits results for the current system, including RhinoSpotter Location.</em></p>

<p align="center">
  <img src="docs/images/edmc-plugin-tracker.png" width="320" alt="Hotspots Finder EDMC Plugin navigation tracker">
</p>

<p align="center"><em>Always-on-top navigation HUD for a selected surface deposit.</em></p>

Documentation: **[Hotspots Finder EDMC Plugin](docs/EDMC_COMPANION.md)** · **[Plugin release notes](docs/COMPANION_RELEASE_NOTES.md)**

## Community Deposits

Access to the restricted Alliance Community Deposits service is **only for verified Mahon pledged CMDRs**. Standalone searches use their documented data sources. Production supports Rigs consensus, eligible canonical corrections, report reassociation, logical retirement and administrative protections. See [Community Deposits](docs/COMMUNITY_DEPOSITS.md) and [Sync troubleshooting](docs/SYNC_TROUBLESHOOTING.md).

Access is restricted to authorized users with a valid API key. **Read** permits browsing/tracking; **Write** permits bookmark sync and direct EDMC Status Reports. Configure the Commander's key in Finder Settings or EDMC's Configure Community API Keys. Inputs are masked and Windows Credential Manager storage is shared. Finder has no permissions indicator or separate background permission probe: catalog requests remain authenticated and Sync checks Write access before sending. Changing Commander or key invalidates obsolete results; EDMC retains its capability checks without restarting.

In Finder Settings > Community Deposits, choose a saved Commander to switch immediately. Type a name and click Save to add or correct it. Finder remembers the selected name and uses only that Commander's credential and bookmarks for Sync.

The **Alliance Community Deposits** filter starts from Settings' Default Max Ly. Changes to the default apply immediately; editing the filter alone does not save that preference. The maximum is **100 Ly**. There is no Load All command; ordinary searches follow authenticated cursor pages.

Sync uses batches of at most **five reports**. **Synced** is confirmed/previously confirmed unchanged, **Skipped** is a definite source/validation refusal, and **Pending** is recoverable or uncertain. Repeat the normal Sync command for recoverable bookmark failures; correct credentials first when indicated. For a lost direct-report receipt use **Status Report → Retry pending Status Report**, preserving the operation UUID across restarts. There is no automatic resend queue.

Community Status is selected independently from individual RhinoSpotter snapshots, using retained valid depletion times and explicit EDMC event times. The historical baseline is preserved. Neither Sync time, updated_at alone nor an Active bookmark automatically establishes shared Active. There is no automatic regeneration. Amount remains stored but hidden; Density/Rigs stay unchanged in v1.0.5.


ED Hotspots Finder also includes a community project whose goal is to build a **shared database of planetary surface deposits discovered by Elite Dangerous players**.

A deposit found by one commander can become useful information for other commanders searching the same region or looking for specific planetary resources.

The idea is simple:

**Discover → Bookmark → Synchronize → Share → Search**

Players can record planetary deposits while playing, contribute compatible discoveries to the shared database, and make them available through ED Hotspots Finder's multi-system searches.

**Help build the database**


The usefulness of Community Deposits grows with every contribution.

If you explore planetary surfaces or participate in surface mining, you can help by recording the deposits you encounter and synchronizing compatible records with the shared database.

ED Hotspots Finder can both search deposits already reported by other commanders and contribute compatible locally recorded deposits to the shared dataset.

Read more: **[Community Deposits documentation](docs/COMMUNITY_DEPOSITS.md)**

## RhinoSpotter integration

RhinoSpotter is an independent project developed by Fumlop and is not affiliated with ED Hotspots Finder.

Community deposit collection is integrated with **[RhinoSpotter](https://github.com/Fumlop/EDRhinoSpotter)**, an independent EDMC plugin developed by **Fumlop** for Elite Dangerous surface mining.

RhinoSpotter can record planetary mining locations and related information while a commander is exploring the surface. ED Hotspots Finder can use compatible locally recorded discoveries as a contribution source for the Community Deposits database.

This creates a complementary workflow:

**RhinoSpotter records discoveries in-game → ED Hotspots Finder synchronizes them → Community Deposits makes them searchable across systems.**

RhinoSpotter is a separate project and is not bundled with ED Hotspots Finder.

Read more: **[RhinoSpotter integration](docs/RHINOSPOTTER.md)**

## Frontier credits

Elite Dangerous artwork used by the Finder includes the Alliance/Mahon logo.

ED Hotspots Finder – Rings & Planets was created using assets and imagery from Elite Dangerous, with the permission of Frontier Developments plc, for non-commercial purposes. It is not endorsed by nor reflects the views or opinions of Frontier Developments and no employee of Frontier Developments was involved in the making of it.

[Frontier's Elite Dangerous media usage rules](https://forums.frontier.co.uk/threads/elite-dangerous-media-usage-rules.510879/)

Verification of Frontier's media usage rules for the Alliance/Mahon logo remains open for this release candidate.

## Quick start

Use the [Finder installation guide](docs/FINDER_INSTALLATION.md) for the portable Windows application. The [EDMC companion guide](docs/EDMC_COMPANION.md) covers its alternative Windows setup and manual ZIP.

Follow the [EDMC migration guide](docs/EDMC_COMPANION.md#upgrade-from-v105) before installing v1.0.6 from either companion package. Install the Finder EXE separately and update the configured Open Finder path if needed.

Both tools use the same [v1.0.6 GitHub Release](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/tag/v1.0.6), currently withdrawn. The links below are retained for republication; see the [package status and previous checksums](docs/RELEASE_v1.0.6.md#final-artifacts) before downloading:

| Download | Purpose |
| --- | --- |
| [Finder portable EXE](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/download/v1.0.6/ED-Hotspots-Finder-Rings-and-Planets-v1.0.6.exe) | Standalone Finder; includes Python |
| [Companion Windows setup](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/download/v1.0.6/Hotspots-Finder-EDMC-Plugin-Setup-v1.0.6.exe) | Install the EDMC companion only |
| [Companion manual ZIP](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/download/v1.0.6/Hotspots-Finder-EDMC-Plugin-v1.0.6.zip) | Alternative to the companion setup |
| [SHA256.txt](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/download/v1.0.6/SHA256.txt) | Verify the three packages |

**ED Hotspots Finder - Rings & Planets**

1. Download **ED-Hotspots-Finder-Rings-and-Planets-v1.0.6.exe** from the stable release and verify it against **SHA256.txt**.
2. Run the executable.
3. Enter one or more systems in **System Input**, or leave it empty and configure **System Filters**.
4. Enable **Hotspots**, **Planets** and/or **Community Deposits** as needed.
5. Set the relevant filters and click **SCAN**.
6. Review the result tabs, use column filters if needed, and export the current tab to CSV or XLSX.

Python is not required for the public Windows build.

**Hotspots Finder EDMC Plugin**

Use the Windows setup or follow the ZIP steps below. The setup installs the EDMC companion only, automatically replaces recognised previous versions without manual folder operations, removes its own temporary backup/workspace after success, and retains recovery files if automatic rollback fails. Close EDMC and confirm its active plugin directory. Manual ZIP backups stay under your control and are not deleted by Setup. [Installation and rollback guide](docs/EDMC_COMPANION.md#install-with-the-windows-setup)

**Manual ZIP installation:** the following folder-replacement steps are not required when using Setup.

1. Download **Hotspots-Finder-EDMC-Plugin-v1.0.6.zip** from the same stable release and verify it against **SHA256.txt**.
2. Locate EDMC's active plugin directory in Settings > Plugins and close EDMC before replacing files. For an upgrade, follow the [migration guide](docs/EDMC_COMPANION.md#upgrade-from-v105) and move the old companion outside that directory. Extract the ZIP into the active plugin directory; the default is:

```text
%LOCALAPPDATA%\EDMarketConnector\plugins\
```

3. Confirm that this file exists:

```text
%LOCALAPPDATA%\EDMarketConnector\plugins\EDHF_Alliance_Community_Deposits\load.py
```

4. Restart EDMarketConnector completely.
5. Use **Scan System** to check Community Deposits in your current system, **Open Deposits** to reopen cached results and **Start Tracking** to navigate to a selected deposit.
6. Install RhinoSpotter 5.1+ if you also want to use **Sync Bookmarks** and contribute your discoveries to the shared Community Deposits database.
7. Use **Open Finder** from EDMC to launch the desktop application directly once you select the new Finder EXE path.

**Support Systems**

With a Reference system set, enable **Support Systems** in System Filters to find Fortified systems up to 20 LY and Strongholds up to 30 LY. Faction and Power can narrow those results. Turning Support Systems off restores the previous Max LY and Power states selections.

**System Input and normalization**


Enter one system per line. Before the scan starts, each manual system name is resolved against Spansh and converted to its canonical capitalization.

For example:

```text
mehit   -> Mehit
wuRANgo -> Wurango
SEEDI   -> Seedi
```

Duplicate systems are removed after normalization. If a name cannot be resolved, the scan reports the error instead of silently querying an invalid system.

**System Filters**


When **System Input** is empty, the app can resolve systems from filters instead.

Available controls include:

- **Faction**
- **Power**
- **Power States**
- **Reference System**
- **Distance**

The Reference System is normalized through the same Spansh system-name lookup used for manual input.

**Hotspots**


Hotspot searches can be filtered by ring type and mineral/material. **Only Pristine** limits results to pristine systems where the available source data supports that classification.

**Planets**


Planet searches support body-type filters and **Only Landables**. Returned data can include landability, volcanism and arrival distance where supplied by Spansh.

**Export**


The current result tab can be exported to:

- **CSV** — UTF-8 with BOM and semicolon delimiters for convenient opening in European Excel installations.
- **XLSX** — generated locally by the application, with a frozen header row and autofilter.

**Settings**


Application settings are stored locally in:

```text
%APPDATA%\HotspotsFinder\config.json
```

Current settings include startup filter defaults, RhinoSpotter options, theme and UI scale.

RhinoSpotter synchronization also keeps a compact local state file at:

```text
%APPDATA%\HotspotsFinder\rhinospotter_sync_state.json
```

It stores synchronization metadata and bookmark fingerprints so unchanged bookmarks can be skipped before any Community Deposits request is made.

**Troubleshooting**


| Problem | What to check |
| --- | --- |
| A system name is rejected | Check the spelling and whether Spansh can resolve the system. |
| A scan returns unexpected or incomplete data | Open **Log Details**, verify the active filters and retry with a small system list. |
| Community Deposits cannot be loaded | Verify the Commander API key and Read permission, then check connectivity or wait as directed by HTTP 429. |
| RhinoSpotter sync finds no bookmarks | Open Settings and verify that the RhinoSpotter source is detected. RhinoSpotter 5.1+ is read through its documented `%LOCALAPPDATA%\\EDMarketConnector\\plugins\\RhinoSpotter\\rs_api.py`; direct SQLite and legacy JSON access are compatibility fallbacks for older installations only. |
| The interface is too large or too small | Open **Settings**, change UI Scale, save and restart the app. |
| Windows SmartScreen appears | The executable is currently unsigned. Confirm that it was downloaded from this repository's Releases page. |

## Build from source

With the requirements installed, run `python finder/hotspots_finder_gui_v8_final.py` from this checkout, or pass the absolute script path from another directory. For direct test discovery, add the checkout and its `finder/` directory to `PYTHONPATH`.

These steps are for developers and release maintainers.

1. Install Python on Windows.
2. Clone or download this repository.
3. Install runtime requirements:

```powershell
python -m pip install -r requirements.txt
```

4. Install PyInstaller:

```powershell
python -m pip install pyinstaller
```

5. Run:

```text
scripts\build_windows_v8.bat
```

The internal build files still use **v8** in their filenames because that was the final development iteration before the first public release. Public versioning started at **v1.0.0**; the development branch targets **v1.0.6**.

The build uses `scripts/HotspotsFinder-v8.spec`, bundles `assets/EDHF_logo.ico`, `assets/ED_Hotspots_Finder.png` and the original transparent `assets/Mahon_logo.png`, and uses `finder/hotspots_finder_gui_v8_final.py` as the entry point. The Windows icon includes transparent 32-bit variants at 16, 24, 32, 48, 64 and 256 pixels. The GitHub Release publishes the standalone executable with the public version in its filename.

Expected release files after final verification. Run `scripts/build_companion_release.ps1 -IncludeInstaller` with Inno Setup 7 for the two companion packages. The same staged payload goes into both formats.

```text
release\v1.0.6\ED-Hotspots-Finder-Rings-and-Planets-v1.0.6.exe
release\v1.0.6\Hotspots-Finder-EDMC-Plugin-v1.0.6.zip
release\v1.0.6\Hotspots-Finder-EDMC-Plugin-Setup-v1.0.6.exe
release\v1.0.6\SHA256.txt
```

`build-v1.0.6` and `dist-v1.0.6` are isolated build intermediates. `release_manifest.json` lists 24 Finder modules, 11 shared modules, 20 EDMC modules and three graphics resources. Packaging excludes tests, smoke fixtures, credentials and personal data. The displayed version is v1.0.6; Windows numeric metadata is 1.0.6.0, string version is 1.0.6 and the prerelease flag is cleared. For repeated release builds, run the BAT from a separate checkout or source snapshot to preserve previous outputs. The approved artifacts are already built; these instructions are for reproducing the build.

The backend legacy cartel importer and standalone uploader have been removed; the active Finder RhinoSpotter modules remain required. Backend migration and deploy verification are separate from client packaging.

**Project structure**


| Component | Role |
| --- | --- |
| `finder/hotspots_finder_gui_v8_final.py` | Final desktop entry point and application-level behaviour |
| `finder/hotspots_finder_gui_v8_*.py` | Modular GUI layers used by the final interface |
| `finder/finder_engine.py` | Shared scan/filter helpers |
| `finder/local_scan.py` | Local scan orchestration |
| `finder/system_filter_search.py` | Faction/Power/Reference System resolution and system-name canonicalization |
| `finder/community_deposits.py` | Community Deposits API client |
| `finder/rhinospotter_sync.py` | RhinoSpotter record normalization and upload logic |
| `finder/rhinospotter_sync_service.py` | GUI-friendly RhinoSpotter sync wrapper |
| `finder/results_export.py` | CSV/XLSX export helpers |
| `finder/app_settings.py` | Persistent local settings |
| `finder/startup_splash.py` | Startup splash and first-window reveal handling |
| `scripts/HotspotsFinder-v8.spec` | PyInstaller configuration used by the current Windows build |
| `assets/` | Windows icon, splash/logo and header graphics |
| `edmc_plugin/EDHF_Alliance_Community_Deposits/` | Companion package and shared client modules |
| `docs/` and `tests/` | Guides and automatic regression tests |

**Privacy and network access**

See the [privacy policy](docs/PRIVACY.md) for local storage and data sent to services.


The application may make network requests to:

- **Spansh** for Elite Dangerous system/body data and system-name resolution.
- **GitHub Releases** for update checks.
- **ED Alliance Community Deposits** for community deposit retrieval and RhinoSpotter report synchronization.

Application settings remain local in `%APPDATA%\HotspotsFinder\config.json`. RhinoSpotter delta-sync state is also stored locally in `%APPDATA%\HotspotsFinder\rhinospotter_sync_state.json`; the cache stores synchronization metadata and hashes rather than a second copy of bookmark coordinates.

**Related projects and data sources**


- **[RhinoSpotter](https://github.com/Fumlop/EDRhinoSpotter)** by Fumlop — EDMC surface-mining plugin used as an optional source for Community Deposits contributions.
- **Spansh** — system and body data, system-name resolution and search support.
- **ED Alliance Community Deposits** — shared community database used to store and retrieve player-reported planetary deposits.

## License

ED Hotspots Finder - Rings & Planets is released under the **GNU General Public License v3.0 (GPL-3.0)**.

See [LICENSE](LICENSE) for the full license text.

[v1.0.6 release notes](docs/RELEASE_v1.0.6.md) · [Previous releases and published checksums](RELEASE_NOTES.md)
