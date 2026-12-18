from pathlib import Path

import pytest

from ngrr import Library

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"
LEGACY = Path(__file__).resolve().parent / "fixtures" / "legacy"


@pytest.fixture(scope="session")
def lib():
    """The bundled library plus the factory setups of the legacy library, the way a
    user's library looks after `ngrr learn` (setups aren't bundled with ngrr)."""
    lib = Library.load(user=False)
    legacy = Library()
    legacy.add_legacy_json(LEGACY / "ngrr_library.json")
    for name, c in legacy.components.items():
        lib.components[name].variants.update(c.variants)
    return lib


@pytest.fixture(autouse=True)
def _isolate(monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("APPDATA", str(tmp_path / "config"))
    monkeypatch.delenv("NGRR_LIBRARY", raising=False)
    monkeypatch.setenv("SOURCE_DATE_EPOCH", "1766000000")
