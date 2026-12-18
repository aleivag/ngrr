"""Build ``dist/ngrr.pyz``: the whole tool in one small file, runnable by any Python 3.11+.

    python packaging/build_zipapp.py
    python dist/ngrr.pyz build song.toml       # or ./ngrr.pyz on macOS/Linux

The core is standard-library only, so nothing else is needed. ``ngrr view``
works too if Textual is installed in the Python that runs it.
"""
import shutil
import sys
import tempfile
import zipapp
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def build(out: Path = ROOT / "dist" / "ngrr.pyz") -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        shutil.copytree(ROOT / "src" / "ngrr", stage / "ngrr",
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        (stage / "__main__.py").write_text(
            "import sys\n"
            "if sys.version_info < (3, 11):\n"
            "    sys.exit('ngrr needs Python 3.11 or newer')\n"
            "from ngrr.cli import main\n"
            "main()\n")
        zipapp.create_archive(stage, out, interpreter="/usr/bin/env python3", compressed=True)
    return out


if __name__ == "__main__":
    path = build(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist" / "ngrr.pyz")
    print(f"built {path} ({path.stat().st_size // 1024} KB)")
