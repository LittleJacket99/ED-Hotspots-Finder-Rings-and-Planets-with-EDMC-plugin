<p align="center">
  <img src="assets/ED_Hotspots_Finder.png" width="420" alt="ED Hotspots Finder - Rings &amp; Planets">
</p>

<h1 align="center">ED Hotspots Finder - Rings &amp; Planets + EDMC Plugin</h1>

<p align="center">
  <a href="https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/tag/v1.0.6">v1.0.6 stable</a> ·
  <a href="docs/RELEASE_v1.0.6.md">Release notes</a> ·
  <a href="RELEASE_NOTES.md">Changelog</a>
</p>

**ED Hotspots Finder** is a collection of tools for Elite Dangerous designed to simplify mining, planetary resource discovery and Powerplay-oriented system research.

At the heart of the project is **Alliance Community Deposits**, a shared database of planetary surface mining deposits, built by and exclusively accessible to verified Edmund Mahon agents.

The project includes two complementary tools:

- **[ED Hotspots Finder - Rings & Planets](#finder)** — a desktop application for discovering and analysing star systems, mining hotspots, planets and community-reported deposits.
- **[Hotspots Finder EDMC Plugin](#edmc-plugin)** — an in-game companion for accessing, contributing to and navigating shared planetary deposits.

While standard Finder searches are available to everyone, access to the Community Deposits database requires an authorised Commander API key.

[Community Deposits](#community-deposits) · [RhinoSpotter integration](#rhinospotter-integration) · [Downloads & Quick start](#quick-start) · [Documentation](#documentation)

---

<a id="finder"></a>

## ED Hotspots Finder - Rings & Planets

ED Hotspots Finder is a Windows desktop application powered by **[Spansh](https://spansh.co.uk/)** data, designed to search and analyse multiple star systems in a single operation.

Whether you're looking for specific mining hotspots, landable planets or suitable systems for Powerplay objectives, the Finder combines strategic system filters with detailed resource searches in one interface.

<p align="center">
  <img src="docs/images/main-interface.png" width="1200" alt="Finder main interface and Hotspots search">
</p>

### Main features

- **Multi-system search** — search manually selected systems or discover new ones through advanced filters.
- **Powerplay research** — filter by Power, Power State, Faction, Reference System and distance.
- **Support Systems** — identify Fortified and Stronghold systems within their respective support ranges (20 and 30 LY).
- **Hotspot search** — filter by ring type, mineral and pristine reserves.
- **Planet search** — filter by body type, landability and volcanism.
- **Alliance Community Deposits** — search shared planetary mining deposits across multiple systems.
- **RhinoSpotter synchronization** — contribute new or updated discoveries to the community database.
- **Interactive results** — sort, filter and expand result tables.
- **External tools** — open systems directly in INARA, Spansh or EDSM.
- **Data export** — save search results as CSV or XLSX.
- **Customizable interface** — choose between Deep Black and Green Warm themes and adjust UI scaling.
- **Reference resources** — access useful mining reference tables and guides.

<p align="center">
  <img src="docs/images/search-results.png" width="1200" alt="Finder Planets search results">
</p>
<p align="center"><em>Planet search results.</em></p>

<p align="center">
  <img src="docs/images/systems-results.png" width="1200" alt="Finder Systems results and Powerplay data">
</p>
<p align="center"><em>Systems and Powerplay information.</em></p>

<p align="center">
  <img src="docs/images/community-deposits.png" width="1200" alt="Finder Alliance Community Deposits search results">
</p>
<p align="center"><em>Shared planetary deposit search results.</em></p>

Search results depend on the availability and accuracy of community-supplied data.

<a id="edmc-plugin"></a>

## Hotspots Finder EDMC Plugin

Available in EDMarketConnector as **Alliance Community Deposits**, the plugin brings the shared database directly into your gameplay.

### Main features

- **Sync Bookmarks** — contribute new or updated RhinoSpotter discoveries to the community database.
- **Scan System** — discover community-reported deposits in your current star system.
- **Status Report** — report deposits as Active or Depleted directly from EDMC.
- **System Deposits** — browse detailed deposit information, including material, location, density, rigs, status and coordinates.
- **Start Tracking** — navigate to a selected deposit using a compact, always-on-top navigation HUD with relative direction and distance.
- **Open Finder** — launch the desktop application directly from EDMC.

<table align="center">
  <tr>
    <td align="center"><img src="docs/images/edmc-plugin-panel.png" width="400" alt="EDMC companion panel"><br><em>Companion panel</em></td>
    <td align="center"><img src="docs/images/edmc-plugin-tracker.png" width="200" alt="Navigation tracker"><br><em>Navigation HUD</em></td>
  </tr>
</table>

<p align="center">
  <img src="docs/images/edmc-plugin-results.png" width="500" alt="EDMC System Deposits table">
</p>
<p align="center"><em>System Deposits.</em></p>

<table align="center">
  <tr>
    <td align="center"><img src="docs/images/edmc-plugin-sync-preview.png" width="300" alt="Sync Preview"><br><em>Sync Preview</em></td>
    <td align="center"><img src="docs/images/edmc-plugin-status.png" width="450" alt="Status Report"><br><em>Status Report</em></td>
  </tr>
</table>

Documentation: [EDMC Plugin Guide](docs/EDMC_COMPANION.md) · [Plugin Changelog](docs/COMPANION_RELEASE_NOTES.md)

<a id="community-deposits"></a>

## Alliance Community Deposits

**Discover together. Share discoveries. Mine smarter.**

Alliance Community Deposits is a shared database of planetary surface mining deposits, created to support Edmund Mahon agents.

Every discovery contributed by a Commander can help other agents locate valuable resources and plan their mining activities.

### How it works

1. Discover planetary mining deposits in Elite Dangerous.
2. Record your discoveries using RhinoSpotter.
3. Synchronize your bookmarks through the Finder or EDMC plugin.
4. Search and access discoveries contributed by other Mahon agents.
5. Keep deposit information up to date through synchronization and Status Reports.

```mermaid
flowchart LR
    R["RhinoSpotter"] --> F["Finder"]
    R --> E["EDMC Plugin"]
    F <-->|Search / Sync| D[("Alliance Community<br/>Deposits")]
    E <-->|Scan / Sync / Report| D

    classDef database fill:#163b24,stroke:#57c85b,color:#ffffff,stroke-width:2px;
    class D database;
```

The database combines community contributions and updates to maintain shared information about deposit locations, materials, density, rigs and availability.

### Access

Access to the database is exclusive to **verified Edmund Mahon pledged CMDRs** and requires an authorised API key.

Commander profiles and API keys can be configured through either the Finder or EDMC plugin. Credentials are stored using Windows Credential Manager and shared between both tools.

Every contribution helps expand and improve the database.

Read more: [Community Deposits Guide](docs/COMMUNITY_DEPOSITS.md) · [Sync Troubleshooting](docs/SYNC_TROUBLESHOOTING.md)

## RhinoSpotter integration

**[RhinoSpotter](https://github.com/Fumlop/EDRhinoSpotter)** is an independent EDMC plugin developed by **Fumlop**, designed to record planetary surface mining locations.

ED Hotspots Finder and its EDMC companion integrate with RhinoSpotter, allowing Commanders to synchronize their discoveries with the Alliance Community Deposits database.

RhinoSpotter 5.1+ is recommended for bookmark synchronization. It is optional for browsing existing deposits and is not bundled with or affiliated with ED Hotspots Finder.

**Note:** RhinoSpotter Standalone is not currently officially supported. Please use the EDMC version of RhinoSpotter for bookmark synchronization.

Read more: [RhinoSpotter Integration Guide](docs/RHINOSPOTTER.md)

## Quick start

### Downloads

| Package | Description |
| --- | --- |
| [Finder EXE](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/download/v1.0.6/ED-Hotspots-Finder-Rings-and-Planets-v1.0.6.exe) | Portable Windows desktop application |
| [EDMC Setup](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/download/v1.0.6/Hotspots-Finder-EDMC-Plugin-Setup-v1.0.6.exe) | Recommended EDMC plugin installation method |
| [EDMC ZIP](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/download/v1.0.6/Hotspots-Finder-EDMC-Plugin-v1.0.6.zip) | Alternative manual installation method |
| [SHA256.txt](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/download/v1.0.6/SHA256.txt) | Download integrity verification |

### Finder

1. Download and run the portable Finder EXE. No installation or separate Python environment is required.
2. Enter your systems or configure the System Filters.
3. Enable Hotspots, Planets and/or Community Deposits.
4. Configure your search filters and click **SCAN**.
5. Explore, filter or export your results.

[Finder Installation Guide](docs/FINDER_INSTALLATION.md)

### EDMC Plugin

1. Download the EDMC Setup.
2. Close EDMarketConnector completely.
3. Run the Setup as your normal Windows user and confirm your active EDMC plugin directory.
4. Restart EDMC.

Previous recognised companion versions are automatically replaced by the Setup. Existing settings and credentials are preserved.

Manual ZIP installation is also available. Follow the [manual installation and upgrade instructions](docs/EDMC_COMPANION.md) if you prefer this method. **You only need one companion package.**

### Community Deposits access

Configure your Commander profile and authorised API key in Finder Settings or EDMC.

To contribute new deposits, install RhinoSpotter, record your discoveries and use **Sync Bookmarks**.

[Community Deposits Guide](docs/COMMUNITY_DEPOSITS.md)

## Documentation

- [Finder Installation Guide](docs/FINDER_INSTALLATION.md)
- [EDMC Plugin Guide](docs/EDMC_COMPANION.md)
- [Community Deposits Guide](docs/COMMUNITY_DEPOSITS.md)
- [RhinoSpotter Integration](docs/RHINOSPOTTER.md)
- [Sync Troubleshooting](docs/SYNC_TROUBLESHOOTING.md)
- [Build from Source](docs/BUILD_FROM_SOURCE.md)
- [Privacy Policy](docs/PRIVACY.md)
- [Changelog](RELEASE_NOTES.md)

## Frontier credits

Elite Dangerous artwork used by the Finder includes the Alliance/Mahon logo.

ED Hotspots Finder – Rings & Planets was created using assets and imagery from Elite Dangerous, with the permission of Frontier Developments plc, for non-commercial purposes. It is not endorsed by nor reflects the views or opinions of Frontier Developments and no employee of Frontier Developments was involved in the making of it.

[Frontier's Elite Dangerous media usage rules](https://forums.frontier.co.uk/threads/elite-dangerous-media-usage-rules.510879/)

Verification of the specific Alliance/Mahon logo permission remains open.

## License

ED Hotspots Finder - Rings & Planets is released under the **GNU General Public License v3.0 (GPL-3.0)**.

See [LICENSE](LICENSE) for the full license text.

[v1.0.6 release notes](docs/RELEASE_v1.0.6.md) · [Previous releases and published checksums](RELEASE_NOTES.md)
