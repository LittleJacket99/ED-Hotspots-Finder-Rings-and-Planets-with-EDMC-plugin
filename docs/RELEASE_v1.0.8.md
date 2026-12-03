# v1.0.8 stable release

## Changes

This release distributes the Windows Finder and EDMC companion.

- Retains manual System Input priority, combobox focus protection and safe closure during startup.
- Retains official RhinoSpotter Standalone support, shared read-only SQLite loading and validated individual depletion transitions.
- Preserves Windows Credential Manager, shared Sync state and Win32 mutex behavior.

## RhinoSpotter sources

On Windows rs_api has priority. SQLite is used when the API module is absent. API errors or incompatibility stop synchronization. Source caches remain separate and switching sources may cause an initial resend. Stable report identities preserve existing contributions.

## Release verification

Offline regression checks require zero attempted network or real Credential Manager access. Functional integration checks used staging and isolated profiles. The complete Windows regression suite passed 248/248 tests, with zero failures and zero skipped tests. The user approved manual Finder and companion checks and reported a Microsoft Defender scan with zero threats detected for the v1.0.8 installer.

v1.0.8 was published as the stable Latest release. Published artifact SHA256 hashes were verified, and both update checkers confirmed the stable version.

This release removes the experimental Linux compatibility components introduced in v1.0.7, which have triggered a false-positive detection by Microsoft Defender.
