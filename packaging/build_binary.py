"""Build a self-contained ``ngrr`` executable (Python + Textual included) with PyInstaller.

    pip install -e '.[dev]'
    python packaging/build_binary.py          # -> dist/ngrr  (dist/ngrr.exe on Windows)
"""
import platform
import sys
from pathlib import Path

import PyInstaller.__main__

ROOT = Path(__file__).resolve().parent.parent

PyInstaller.__main__.run([
    str(ROOT / "packaging" / "ngrr_entry.py"),
    "--onefile",
    "--name", "ngrr",
    "--distpath", str(ROOT / "dist"),
    "--workpath", str(ROOT / "build" / "pyinstaller"),
    "--specpath", str(ROOT / "build"),
    "--collect-data", "ngrr",          # bundled library, base preset, docs
    "--collect-submodules", "ngrr",
    "--collect-all", "textual",        # textual loads widgets lazily and ships CSS
    "--noconfirm",
    "--clean",
])
exe = ROOT / "dist" / ("ngrr.exe" if sys.platform == "win32" else "ngrr")
print(f"built {exe} for {platform.system()} {platform.machine()}")
