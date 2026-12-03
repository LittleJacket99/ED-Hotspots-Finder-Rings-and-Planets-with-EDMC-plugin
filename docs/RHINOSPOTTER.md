# RhinoSpotter integration

[RhinoSpotter](https://github.com/Fumlop/EDRhinoSpotter) is an independent mining tool developed by **Fumlop** for planetary surface mining. It is distributed separately and is not affiliated with ED Hotspots Finder.

RhinoSpotter is needed for bookmark contributions, not for browsing existing deposits, tracking or direct EDMC Status Reports.

## Setup

1. Install RhinoSpotter EDMC 5.1+ or RhinoSpotter Standalone v7.0.0. Restart EDMC after installing plugins.
2. Configure your Commander-specific Community Deposits API key in Finder or EDMC.
3. Record planetary mining deposits with RhinoSpotter.

On Windows, Finder and the companion prefer RhinoSpotter's public rs_api (SCHEMA 1). If the API is absent, both read %LOCALAPPDATA%/RhinoSpotter/db/rhinospotter.db strictly read-only. An incompatible or failing API stops Sync rather than silently selecting SQLite. Finder retains its legacy readers for older installations.

The rs_api and SQLite caches remain separate. Switching sources can cause an initial resend. Stable report_id values preserve report identity and avoid duplicate contributions.

## Sync and credentials

- In Finder, click **Sync Deposits to Database**.
- In EDMC, click **Sync Bookmarks**.

Review the preview, then confirm. The clients share local Sync state and submit eligible new or changed bookmarks, not previously confirmed unchanged content. Timestamp-only changes do not trigger uploads. Deleting a local bookmark does not delete its shared report.

The selected Commander, key and source bookmarks must correspond. Access is limited to verified Mahon agents with an authorised API key.

## Sources and timestamps

RhinoSpotter preserves the original marking time (`marked_at`) and, where available, the time of Edit or Re-mark (`updated_at`). The latter can be absent. Mining amount changes, marking depleted and automatic clearing after 40 days do not necessarily advance it.

The clients preserve source timestamps rather than substituting the current Sync time.

## Depletion and shared state

RhinoSpotter snapshots and shared Community Deposits status are distinct. An old or unverifiable Active transition cannot overwrite newer evidence. A valid newer depletion timestamp may be accepted when other report content is unchanged.

To confirm that a deposit is currently Active or Depleted, use EDMC **Status Report** after checking the deposit. Do not assume the RhinoSpotter automatic 40-day reset is proof of regeneration.

## Troubleshooting

If bookmarks are missing, check that RhinoSpotter is installed and detected, the selected source is correct and the Commander matches. Update RhinoSpotter if its API is unsupported.

For Skipped or Pending results and retry instructions, see [Sync troubleshooting](SYNC_TROUBLESHOOTING.md). For matching, corrections and status rules, see [Community Deposits](COMMUNITY_DEPOSITS.md).

[EDMC companion guide](EDMC_COMPANION.md) · [Back to README](../README.md)
