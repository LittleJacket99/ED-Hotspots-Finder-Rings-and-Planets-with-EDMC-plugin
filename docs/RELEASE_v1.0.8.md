# v1.0.8 stable release

## Changes

This release distributes the Windows Finder and EDMC companion.

- Retains manual System Input priority, combobox focus protection and safe closure during startup.
- Retains official RhinoSpotter Standalone support, shared read-only SQLite loading and validated individual depletion transitions.
- Preserves Windows Credential Manager, shared Sync state and Win32 mutex behavior.

## RhinoSpotter sources

On Windows rs_api has priority. SQLite is used when the API module is absent. API errors or incompatibility stop synchronization. Source caches remain separate and switching sources may cause an initial resend. Stable report identities preserve existing contributions.

## Release verification

Offline regression checks require zero attempted network or real Credential Manager access. Functional integration checks used staging and isolated profiles. Candidate artifact verification is recorded separately during preparation.
