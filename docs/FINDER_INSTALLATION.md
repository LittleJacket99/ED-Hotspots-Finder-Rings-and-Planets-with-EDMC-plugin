# Install the Windows Finder

The Finder is a portable Windows application. No installer or separate Python installation is required.

## Installation

1. Download the [Finder EXE](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/download/v1.0.8/ED-Hotspots-Finder-Rings-and-Planets-v1.0.8.exe) from the [latest stable release](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/tag/v1.0.8).
2. Save it in a folder of your choice and run it.
3. Enter systems or use System Filters, select the desired search categories, and click **SCAN**.

To verify the download, compare the result of `Get-FileHash -Algorithm SHA256 <path-to-exe>` with [SHA256.txt](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/download/v1.0.8/SHA256.txt).

## Updating

Close the Finder and replace the old EXE with the new one. Your settings remain in `%APPDATA%\HotspotsFinder`. If you use **Open Finder** in EDMC, update the configured EXE path if necessary.

## Optional integrations

- [EDMC companion](EDMC_COMPANION.md): installed separately using either the Setup EXE or ZIP.
- [Alliance Community Deposits](COMMUNITY_DEPOSITS.md): shared deposit searches require an authorised API key and verified Mahon pledge.
- [RhinoSpotter](RHINOSPOTTER.md): optional for contributing bookmarks.

[Release notes](../RELEASE_NOTES.md#v1.0.8) · [Privacy policy](PRIVACY.md) · [Back to README](../README.md)
