# Internal experimental Linux reference

Windows remains the official platform. Experimental configurations are available on request.

## Verified environment

Ubuntu 24.04 WSL2 with WSLg, Windows Finder, EDMC Windows 6.1.2 and RhinoSpotter Windows in an isolated Wine prefix were tested. Native Python EDMC 6.1.2 was also tested with the companion and a RhinoSpotter Standalone v7.0.0 database in that prefix. All credentials and data were synthetic and writes used staging.

The outsidefactor setup with native EDMC, Elite via Lutris and RhinoSpotter in the Elite prefix has not been tested on the user's actual Linux installation. Distribution, desktop keyring and Lutris launcher behavior require user verification.

## Native companion configuration

Install libsecret-tools and provide an unlocked Secret Service desktop keyring and session D-Bus. There is no plaintext credential fallback. Missing or locked services produce an error.

Use two keys for the same Commander. Finder under Wine receives Read Only. Native companion receives Read & Write and performs all Sync Bookmarks and Status Reports.

Native state is independent under $XDG_STATE_HOME/HotspotsFinder, defaulting to ~/.local/state/HotspotsFinder. Pending reports retain their operation UUID across retries. Native locks use flock. Windows and Wine retain their own Credential Manager, state and mutex.

In Configure Community Deposits, browse to the absolute Linux path of drive_c/users/<wine-user>/AppData/Local/RhinoSpotter/db/rhinospotter.db inside the intended prefix. The companion reads it read-only and rechecks the source on preview confirmation. Native mode uses this explicit SQLite path.

Open Finder may select an executable local launcher script. The operator configures WINEPREFIX and wine or Lutris invocation in that script. Specific Lutris instructions are provided privately. Launcher dispatch was verified, the user's actual Lutris launcher remains untested.

## Limits

WSL2 verification does not certify other Linux installations. Cache and credentials are independent across native and Wine clients. Keep the companion as the sole writer through key permissions. No cross-platform state bridge is required.
