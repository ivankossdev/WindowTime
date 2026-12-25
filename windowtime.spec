# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller build definition for the standalone WindowTime executable."""

import re
import sys
from pathlib import Path

ROOT = Path(SPECPATH).resolve()
SRC = ROOT / "src"
ASSETS = SRC / "windowtime" / "assets"
VERSION = re.search(
    r'__version__ = "([^"]+)"',
    (SRC / "windowtime" / "__init__.py").read_text(encoding="utf-8"),
).group(1)

a = Analysis(
    [str(SRC / "windowtime" / "__main__.py")],
    pathex=[str(SRC)],
    binaries=[],
    datas=[(str(ASSETS), "windowtime/assets")],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["coverage", "pytest", "_pytest", "ruff"],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="WindowTime",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(ASSETS / "icon.ico") if sys.platform == "win32" else None,
)

if sys.platform == "darwin":
    app = BUNDLE(
        exe,
        name="WindowTime.app",
        icon=str(ASSETS / "icon.icns"),
        bundle_identifier="dev.ivankoss.windowtime",
        info_plist={
            "CFBundleShortVersionString": VERSION,
            "CFBundleVersion": VERSION,
            "NSHighResolutionCapable": True,
        },
    )
