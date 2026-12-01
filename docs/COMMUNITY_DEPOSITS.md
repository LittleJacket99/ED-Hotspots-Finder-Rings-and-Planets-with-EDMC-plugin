# Alliance Community Deposits

A shared database of planetary surface mining deposits, built by and for verified Edmund Mahon agents.

## Access

Access is exclusive to **verified Edmund Mahon pledged CMDRs** with an authorised API key. Configure your Commander in Finder Settings > Community Deposits or use **Configure Community API Keys** in EDMC. Both clients use Windows Credential Manager.

Read permits browsing and tracking; Write permits bookmark contributions and direct Status Reports. Standard Finder searches through Spansh do not require a Community Deposits key.

## Finder

Enable **Alliance Community Deposits**, enter systems or configure System Filters, and click **SCAN**. The Community Deposits results show system, body, location, commodity, rigs, density, status, coordinates and reports.

The distance filter starts from the Default Max LY in Settings and supports values up to **100 LY**. System and distance are displayed once per consecutive system group; sorting and filtering still use the full underlying data.

## EDMC

Use **Scan System** to see deposits in the current system, **Start Tracking** for navigation, and **Status Report** to confirm a deposit's current state. Direct Status Reports do not require RhinoSpotter.

See the [EDMC companion guide](EDMC_COMPANION.md).

## Contribution and outcomes

1. Discover a surface mining deposit and record it with [RhinoSpotter](RHINOSPOTTER.md).
2. Use **Sync Deposits to Database** in Finder or **Sync Bookmarks** in EDMC.
3. Review the preview and confirm the contribution.

Only eligible new or modified bookmarks are submitted; deleting a local bookmark does not delete the shared contribution.

| Result | Meaning |
| --- | --- |
| **Synced** | Confirmed contribution or unchanged previously confirmed record. |
| **Skipped** | Invalid, outdated or unverifiable source record. Correct the source rather than repeating the same submission. |
| **Pending** | Temporary, uncertain or rejected contribution requiring review or a manual retry. |

Successful items are retained even if others fail. There is no automatic resend queue. Use the same Sync command to retry eligible bookmarks; for pending direct reports use the dedicated Status Report retry option.

See [Sync troubleshooting](SYNC_TROUBLESHOOTING.md).

## Individual snapshots and shared Active/Depleted

Individual Commander reports are retained separately. Shared status is based on verified depletion evidence and explicit direct Status Reports, not simply the most recent Sync time.

- A confirmed newer Active observation can supersede depletion; a newer valid depletion observation can supersede Active.
- Conflicting observations with equal timestamps resolve to Depleted.
- An Active RhinoSpotter bookmark or its automatic 40-day depletion reset does not establish a new shared Active observation.
- There is **no automatic regeneration** in Community Deposits.

Depleted status displays age in UTC calendar days when a precise timestamp exists, or the original date for partial historical records. This is not a guarantee of how long a deposit has physically remained depleted.

## Geographic matching and tracking

Compatible reports within **150 metres**, inclusive, can match an existing deposit. Tracking uses the shared deposit's canonical coordinates and a valid planet radius. The database retains protections against conflicting or duplicate reports.

## Coordinated backend release

The current production service supports:

- **Rigs consensus:** eligible Commander reports vote on the shared Rigs value; reviewed administrative corrections can protect a value.
- **Corrections:** eligible newer reports can correct Location, mineral or Density when ownership, compatibility and collision checks permit.
- **Reassociation:** an eligible report may move to another compatible deposit; an empty source deposit can be retired.
- **Protected history:** incompatible changes or changes that would compromise depletion evidence or protected metadata are rejected.

These rules preserve the consistency of shared observations without allowing arbitrary overwrites. Sync Pending may show a reason for a rejected contribution.

[RhinoSpotter integration](RHINOSPOTTER.md) · [Privacy policy](PRIVACY.md) · [Back to README](../README.md)
