# Install the Windows Finder

The current stable release is [v1.0.6](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/tag/v1.0.6). Download [ED-Hotspots-Finder-Rings-and-Planets-v1.0.6.exe](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/download/v1.0.6/ED-Hotspots-Finder-Rings-and-Planets-v1.0.6.exe) and [SHA256.txt](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/download/v1.0.6/SHA256.txt); the [v1.0.6 notes](RELEASE_v1.0.6.md#final-artifacts) also list the verified hashes.

Download the versioned **ED-Hotspots-Finder-Rings-and-Planets** EXE and compare its SHA256 with the release's **SHA256.txt** using `Get-FileHash -Algorithm SHA256`. Run the portable EXE from a folder you control. It includes its Python runtime. Keep the previous executable if you want to switch back and preserve your Finder settings under `%APPDATA%\HotspotsFinder`.

The Finder is portable: it needs no setup or separate Python installation. The EDMC companion is optional and installed separately. Choose either **Hotspots-Finder-EDMC-Plugin-Setup-v1.0.6.exe** or **Hotspots-Finder-EDMC-Plugin-v1.0.6.zip**; these are alternative ways to install the same companion, not installers for Finder. If you use the companion's Open Finder command, update its configured path to the new Finder EXE.

See the [EDMC installation guide](EDMC_COMPANION.md), [release notes](RELEASE_v1.0.6.md) and [privacy policy](PRIVACY.md).
