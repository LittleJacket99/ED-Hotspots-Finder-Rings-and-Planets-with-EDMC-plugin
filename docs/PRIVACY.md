# Privacy and network access

Finder sends search parameters to Spansh for system and body queries. The clients may contact GitHub Releases to check for updates. RhinoSpotter bookmark access uses the local installation.

Authenticated Community Deposits requests send the configured API key as a bearer credential. A confirmed bookmark Sync can send the Commander and source report identifiers, system and body names and identifiers, Location, material, coordinates, radius, Rigs, Amount, Density and available source timestamps and depletion information. Direct EDMC Status Reports send the selected deposit ID, state and retry UUID. The service stores contributor reports and shared deposit data. Deleting a local bookmark does not request server-side deletion.

API keys are stored in Windows Credential Manager. Finder preferences and the shared Sync-state file are stored under `%APPDATA%\HotspotsFinder`. They include saved Commander names and Sync metadata. Pending direct reports retain identifiers and retry information locally. Protect local profiles, exports, backups and diagnostic output before sharing them.

See [Community Deposits](COMMUNITY_DEPOSITS.md) and [Sync troubleshooting](../SYNC_TROUBLESHOOTING.md).
