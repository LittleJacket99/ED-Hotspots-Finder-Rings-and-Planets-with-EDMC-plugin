# Build from source

Run the following commands from the repository root. With the requirements installed, run `python finder/hotspots_finder_gui_v8_final.py` from this checkout, or pass the absolute script path from another directory. For direct test discovery, add the checkout and its `finder/` directory to `PYTHONPATH`.

These steps are for developers and release maintainers.

1. Install Python on Windows.
2. Clone or download this repository.
3. Install runtime requirements:

```powershell
python -m pip install -r requirements.txt
```

4. Install PyInstaller:

```powershell
python -m pip install pyinstaller
```

5. Run:

```text
scripts\build_windows_v8.bat
```

The internal build files still use **v8** in their filenames because that was the final development iteration before the first public release. Public versioning started at **v1.0.0**; the current stable release is **v1.0.8**.

The build uses `scripts/HotspotsFinder-v8.spec`, bundles `assets/EDHF_logo.ico`, `assets/ED_Hotspots_Finder.png` and the original transparent `assets/Mahon_logo.png`, and uses `finder/hotspots_finder_gui_v8_final.py` as the entry point. The Windows icon includes transparent 32-bit variants at 16, 24, 32, 48, 64 and 256 pixels. The GitHub Release publishes the standalone executable with the public version in its filename.

The verified v1.0.8 release files have been published. Run `scripts/build_companion_release.ps1 -IncludeInstaller` with Inno Setup 7 for the two companion packages. The same staged payload goes into both formats.

```text
release\v1.0.8\ED-Hotspots-Finder-Rings-and-Planets-v1.0.8.exe
release\v1.0.8\Hotspots-Finder-EDMC-Plugin-v1.0.8.zip
release\v1.0.8\Hotspots-Finder-EDMC-Plugin-Setup-v1.0.8.exe
release\v1.0.8\SHA256.txt
```

`build-v1.0.8` and `dist-v1.0.8` are isolated build intermediates. `release_manifest.json` lists 24 Finder modules, 12 shared modules, 21 EDMC modules and three graphics resources. Packaging excludes tests, smoke fixtures, credentials and personal data. The displayed version is v1.0.8; Windows numeric metadata is 1.0.8.0, string version is 1.0.8 and the prerelease flag is cleared. For repeated release builds, run the BAT from a separate checkout or source snapshot to preserve previous outputs. The approved artifacts are built, verified and published. These instructions describe how to reproduce the build.

The backend legacy cartel importer and standalone uploader have been removed; the active Finder RhinoSpotter modules remain required. Backend migration and deploy verification are separate from client packaging.

**Project structure**


| Component | Role |
| --- | --- |
| `finder/hotspots_finder_gui_v8_final.py` | Final desktop entry point and application-level behaviour |
| `finder/hotspots_finder_gui_v8_*.py` | Modular GUI layers used by the final interface |
| `finder/finder_engine.py` | Shared scan/filter helpers |
| `finder/local_scan.py` | Local scan orchestration |
| `finder/system_filter_search.py` | Faction/Power/Reference System resolution and system-name canonicalization |
| `finder/community_deposits.py` | Community Deposits API client |
| `finder/rhinospotter_sync.py` | RhinoSpotter record normalization and upload logic |
| `finder/rhinospotter_sync_service.py` | GUI-friendly RhinoSpotter sync wrapper |
| `finder/results_export.py` | CSV/XLSX export helpers |
| `finder/app_settings.py` | Persistent local settings |
| `finder/startup_splash.py` | Startup splash and first-window reveal handling |
| `scripts/HotspotsFinder-v8.spec` | PyInstaller configuration used by the current Windows build |
| `assets/` | Windows icon, splash/logo and header graphics |
| `edmc_plugin/EDHF_Alliance_Community_Deposits/` | Companion package and shared client modules |
| `docs/` and `tests/` | Guides and automatic regression tests |

[Return to README](../README.md)
