# v1.0.7 stable release

## Changes

- Manually entered System Input takes priority over all System Filters, while Hotspots and Planets filters remain available. Clearing System Input restores the retained filter values.
- Fixed intermittent Tkinter combobox popdown focus errors.
- Finder closes cleanly when its window is destroyed during initialization.
- Official support for RhinoSpotter Standalone v7.0.0 in Finder and the EDMC companion through a read-only SQLite reader.
- Preserved report identities, source timestamps, Sync Preview confirmation checks and backend validation of depletion transitions.

## RhinoSpotter sources

On Windows, rs_api has priority when installed. SQLite is used when the API is absent. An incompatible or failing API produces an error and does not silently select SQLite. Source caches remain separate. Switching between EDMC and Standalone can cause an initial resend, with stable report identities preserving existing contributions.

A newer valid individual Active observation and the shared deposit state have separate rules. Automatic reset and an absent depletion field do not establish regeneration. Use Status Report after observing the deposit.

## Downloads

The release contains the portable Finder EXE, the companion ZIP, the companion Setup EXE and SHA256.txt. ZIP and Setup install the same companion. Verify the SHA256 hashes before installation. Windows remains the officially supported platform.

## Publication status

v1.0.7 was published and subsequently superseded by v1.0.8. Its tag and original artifacts remain available in the [v1.0.7 release](https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin/releases/tag/v1.0.7).

## Release verification

Offline regression checks require zero attempted network or real Credential Manager access. Functional integration checks used staging and isolated profiles. Final artifact checks are recorded locally during release preparation.
