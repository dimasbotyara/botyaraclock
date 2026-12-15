# PyInstaller one-file build for Linux, macOS, and Windows.
from pathlib import Path

from PyInstaller.utils.hooks import collect_submodules


# PyInstaller exposes SPECPATH while executing a spec file.  The fallback
# keeps the spec usable with tools that execute it as a regular Python file.
ROOT = Path(globals().get("SPECPATH", Path.cwd())).resolve()

analysis = Analysis(
    [str(ROOT / "main.py")],
    pathex=[str(ROOT)],
    binaries=[],
    datas=[(str(ROOT / "resources"), "resources")],
    hiddenimports=collect_submodules("pages") + collect_submodules("widgets"),
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(analysis.pure)

executable = EXE(
    pyz,
    analysis.scripts,
    analysis.binaries,
    analysis.datas,
    [],
    name="botyaraclock",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
)
