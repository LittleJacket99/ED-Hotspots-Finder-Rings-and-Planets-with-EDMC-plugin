# -*- mode: python ; coding: utf-8 -*-
import json
from pathlib import Path

release_root = Path(SPECPATH).resolve().parent
release_manifest = json.loads((release_root / 'release_manifest.json').read_text(encoding='utf-8'))
for source in release_manifest['finder_sources']:
    if not (release_root / source).is_file():
        raise FileNotFoundError(source)
for source in release_manifest['finder_shared_sources']:
    if not (release_root / 'edmc_plugin' / release_manifest['plugin_package'] / source).is_file():
        raise FileNotFoundError(source)

a = Analysis(
    [str(release_root / 'finder' / 'hotspots_finder_gui_v8_final.py')],
    pathex=[str(release_root / 'finder'), str(release_root)],
    binaries=[],
    datas=[(str(release_root / resource), '.') for resource in release_manifest['resources']],
    hiddenimports=[Path(source).stem for source in release_manifest['finder_sources']
                   if Path(source).name != 'hotspots_finder_gui_v8_final.py'] + [
        f"edmc_plugin.{release_manifest['plugin_package']}.{Path(source).stem}"
        for source in release_manifest['finder_shared_sources']
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'google',
        'googleapiclient',
        'google_auth_oauthlib',
    ],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='ED Hotspots Finder - Rings & Planets',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=[str(release_root / 'assets' / 'EDHF_logo.ico')],
    version=str(Path(SPECPATH) / 'version_info_v8.txt'),
)
