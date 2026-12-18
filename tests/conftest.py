from pathlib import Path

import pytest

from ngrr import Library

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"
LEGACY = Path(__file__).resolve().parent / "fixtures" / "legacy"


@pytest.fixture(scope="session")
def lib():
    return Library.load(user=False)


@pytest.fixture(autouse=True)
def _isolate(monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("APPDATA", str(tmp_path / "config"))
    monkeypatch.delenv("NGRR_LIBRARY", raising=False)
    monkeypatch.setenv("SOURCE_DATE_EPOCH", "1766000000")
