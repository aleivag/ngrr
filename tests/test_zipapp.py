import importlib.util
import subprocess
import sys
from pathlib import Path

from conftest import EXAMPLES, ROOT


def test_zipapp_runs(tmp_path):
    spec = importlib.util.spec_from_file_location("build_zipapp", ROOT / "packaging" / "build_zipapp.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    pyz = mod.build(tmp_path / "ngrr.pyz")
    # -I: isolated, so it can't import the ngrr installed in this environment
    run = lambda *a: subprocess.run([sys.executable, "-I", str(pyz), *a], capture_output=True,
                                    text=True, check=True, cwd=tmp_path)
    assert run("--version").stdout.startswith("ngrr ")
    run("build", str(EXAMPLES / "santana-europa.toml"), "-o", str(tmp_path / "out"))
    assert "Europa" in run("check", str(tmp_path / "out" / "Europa.ngrr")).stdout
    assert "## High White" in run("docs", "components").stdout
    assert pyz.stat().st_size < 200_000
