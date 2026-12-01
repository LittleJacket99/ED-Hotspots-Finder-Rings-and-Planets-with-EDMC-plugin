# Community Deposits Sync troubleshooting

Use this guide if a search, bookmark Sync or direct Status Report fails. First check your connection, selected Commander, API key and installed versions.

## Sync and catalog messages shown by the clients

| Problem | What to do |
| --- | --- |
| Missing API key / HTTP 401 | Configure the correct key for your Commander; ask community support if it is invalid or revoked. |
| HTTP 403 / Read-only access | Check that the key belongs to the selected Commander and has the permission needed for the action. Contributions require Write. |
| Commander/profile mismatch | Select the Commander associated with the bookmarks and API key. |
| Commander or system unavailable | Wait for EDMC to receive the relevant journal context. |
| Network error / HTTP 500 or 503 | Check connectivity and retry manually when the service is available. |
| HTTP 429 | Wait at least 60 seconds or the longer delay displayed before retrying. |
| Invalid data / HTTP 400, 413 or 415 | Check the source bookmark and client version. Contact support if normal UI use repeatedly produces the error. |
| Invalid or unexpected response | Retry once with a stable connection; contact support if repeated. |
| Local Sync cache was not saved | Check local folder permissions and free space. A failed local receipt does not prove that the server rejected the contribution. |
| Commander or key changed during Sync | Start a new preview with the correct profile. |
| RhinoSpotter not found / unsupported API | Install or update RhinoSpotter, restart EDMC and check the configured source. |

### Local bookmark and receipt diagnostics

A Sync preview must be confirmed before contributions are sent. If no bookmarks are found, check the selected RhinoSpotter installation and Commander.

- **Synced:** accepted or previously confirmed unchanged.
- **Skipped:** source data is invalid, outdated or unverifiable. Correct the actual observation before resubmitting.
- **Pending:** the contribution is unconfirmed or refused. Review the displayed reason; correct the issue before retrying.

Use **Sync Deposits to Database** (Finder) or **Sync Bookmarks** (EDMC) to retry eligible bookmarks. Successful records are retained; there is no need to reset the entire Sync cache. No automatic resend queue is used.

A network error or invalid receipt can follow a successful server write. Do not assume that an unconfirmed response means nothing was recorded.

## Worker rejection reference

Some Pending items display a specific reason. The most useful categories are:

| Reason | Next step |
| --- | --- |
| Outdated source version | Edit or re-mark the bookmark to record a genuine newer observation. Retrying identical data will not help. |
| Unverified Active transition | Check the deposit and use **Status Report → Report Active** if it is actually active. |
| Incompatible identity or Density | Verify Location, material, Density and the physical deposit. Contact support if the correction is valid but still rejected. |
| Administrative or historical protection | Contact support. Repeated submissions do not remove protections. |
| Missing radius, invalid coordinates or possible collision | Verify the physical location and bookmark. Ask support if the canonical data is the problem. |
| Deposit no longer exists / ambiguous legacy report | Refresh results and check the correct bookmark. Contact support for persistent ambiguity. |
| Report changed concurrently | Refresh and retry once. |

Do not alter source timestamps or clear historical evidence simply to force synchronization.

## Status Report

Direct EDMC Status Reports use a separate pending operation. If the result is not confirmed, use **Status Report → Retry pending Status Report** after resolving any credential, network or rate-limit problem. This preserves the original operation and avoids duplicate events.

| Problem | What to do |
| --- | --- |
| Invalid report or unavailable deposit | Refresh the catalog and verify the selected deposit. |
| Existing pending report | Retry the existing operation before creating another. |
| API key / Write permission error | Correct the matching credentials before retrying. |
| HTTP 429 | Wait the indicated time. |
| Invalid receipt or local cleanup failure | Retry the same pending operation. Check local folder permissions if repeated. |
| Operation conflict or unreadable pending state | Contact support before discarding any pending data. |

A definite rejection may clear a first attempt. If an earlier outcome was uncertain, the original operation can remain pending. A retired deposit is not automatically redirected to a different deposit.

## Getting help

Include the application version, action, visible error, HTTP status if available and relevant deposit ID where safe. Never share API keys, authorization headers, private coordinates or unredacted diagnostic files.

[Community Deposits](COMMUNITY_DEPOSITS.md) · [EDMC guide](EDMC_COMPANION.md) · [RhinoSpotter integration](RHINOSPOTTER.md) · [Back to README](../README.md)
