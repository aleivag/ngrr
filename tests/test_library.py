from conftest import LEGACY
from ngrr import Library, Preset, build_sheet, parse_sheet
from ngrr.library import Component, user_dir


def test_builtin_matches_legacy_json(lib):
    legacy = Library()
    legacy.add_legacy_json(LEGACY / "ngrr_library.json")
    assert legacy.base == lib.base
    assert set(legacy.components) == set(lib.components)
    for name, c in legacy.components.items():
        assert lib.components[name].xml == c.xml
        assert lib.components[name].variants == c.variants


def test_component_toml_round_trip(lib, tmp_path):
    for c in lib.components.values():
        f = tmp_path / "c.toml"
        f.write_text(c.to_toml())
        c2 = Component.from_toml(f)
        assert (c2.name, c2.id, c2.xml, c2.variants, c2.category, c2.edition_tags) == \
               (c.name, c.id, c.xml, c.variants, c.category, c.edition_tags)


def test_learn_into_user_library(lib, tmp_path):
    sheet = parse_sheet({"preset": [{"name": "src", "component": [
        {"type": "Skreamer"}, {"type": "Matched Cabinet Pro", "template": "High White"}]}]})
    (_, data), = build_sheet(sheet, lib)
    f = tmp_path / "src.ngrr"
    f.write_bytes(data)
    fresh = Library.load(user=False)
    log = fresh.learn(f, user_dir(), replace=True)
    assert any("Skreamer" in line for line in log)
    reloaded = Library.load()                    # builtin + user layer
    assert reloaded.components["Skreamer"].origin.parent.parent == user_dir()
    assert "High White" in reloaded.components["Matched Cabinet Pro"].variants


def test_get_suggests(lib):
    import pytest
    with pytest.raises(ValueError, match="did you mean 'High White'"):
        lib.get("High Whyte")
    assert lib.get("high white").name == "High White"


def test_empty_preset_as_base(lib, tmp_path):
    f = tmp_path / "empty.ngrr"
    f.write_bytes(lib.base)
    new = Library()
    new.learn(f, tmp_path / "lib")
    assert (tmp_path / "lib" / "base.ngrr").read_bytes() == lib.base
    assert Preset(new.base).units() == []
