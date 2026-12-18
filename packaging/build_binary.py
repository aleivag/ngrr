"""Build a self-contained ``ngrr`` executable (Python + Textual included).

    pip install -e '.[dev]'
    python packaging/build_binary.py                  # Nuitka (needs a C compiler) -> dist/ngrr
    python packaging/build_binary.py --tool pyinstaller   # faster to build, slower to start

Releases use Nuitka: in CI it started 6-20x faster than PyInstaller (~0.07 s vs 0.4-1.2 s).

Prints the build time. On Windows the output is dist/ngrr.exe.
"""
import argparse
import platform
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENTRY = ROOT / "packaging" / "ngrr_entry.py"
EXE = "ngrr.exe" if sys.platform == "win32" else "ngrr"
VERSION = re.search(r'__version__ = "([^"]+)"', (ROOT / "src/ngrr/__init__.py").read_text()).group(1)


def pyinstaller() -> list[str]:
    return [sys.executable, "-m", "PyInstaller", str(ENTRY), "--onefile", "--name", "ngrr",
            "--distpath", str(ROOT / "dist"),
            "--workpath", str(ROOT / "build" / "pyinstaller"),
            "--specpath", str(ROOT / "build"),
            "--collect-data", "ngrr",          # bundled library, base preset, docs
            "--collect-submodules", "ngrr",
            "--collect-all", "textual",        # textual loads widgets lazily and ships CSS
            "--noconfirm", "--clean"]


def nuitka() -> list[str]:
    return [sys.executable, "-m", "nuitka", str(ENTRY), "--onefile",
            "--output-dir=" + str(ROOT / "build" / "nuitka"),
            "--output-filename=" + EXE,
            "--include-package=ngrr", "--include-package-data=ngrr",
            "--include-package=textual", "--include-package-data=textual",
            "--include-package=rich",
            # unpack once per version into the user cache instead of a new temp dir per run
            "--onefile-tempdir-spec={CACHE_DIR}/ngrr/" + VERSION,
            "--assume-yes-for-downloads", "--remove-output"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tool", choices=["pyinstaller", "nuitka"], default="nuitka")
    args = ap.parse_args()
    (ROOT / "dist").mkdir(exist_ok=True)
    start = time.monotonic()
    subprocess.run(pyinstaller() if args.tool == "pyinstaller" else nuitka(), check=True)
    if args.tool == "nuitka":
        (ROOT / "build" / "nuitka" / EXE).replace(ROOT / "dist" / EXE)
    took = time.monotonic() - start
    print(f"built dist/{EXE} with {args.tool} in {took:.0f}s for {platform.system()} {platform.machine()}")


if __name__ == "__main__":
    main()
