import json

import pytest

from conftest import EXAMPLES, LEGACY
from ngrr import Preset, build, build_sheet, load_sheet, parse_sheet
from ngrr.builder import safe_filename


def test_examples_build(lib):
    for f in EXAMPLES.glob("*.toml"):
        sheet = load_sheet(f)
        for pdef, data in build_sheet(sheet, lib):
            p = Preset(data)
            p.verify()
            assert p.name == pdef.name
            assert [u.type for u in p.units()] == [c.type for c in pdef.components]


@pytest.mark.parametrize("f", sorted(LEGACY.glob("*.json"), key=str), ids=lambda f: f.name)
def test_legacy_json_definitions(lib, f):
    if f.name == "ngrr_library.json":
        pytest.skip("library, not a definition")
    (pdef, data), = build_sheet(load_sheet(f), lib)
    raw = json.loads(f.read_text())
    p = Preset(data)
    assert p.name == raw["name"]
    for unit, comp in zip(p.units(), raw["components"]):
        assert unit.enabled == comp["enabled"]


def test_values_applied(lib):
    sheet = parse_sheet({"preset": [{"name": "t", "fixed": {"Rack": {"Master Volume": "40%"}},
                                     "component": [{"type": "Big Fuzz", "enabled": False,
                                                    "params": {"sustain": "2:00", "Tone": 0.25}}]}]})
    (_, data), = build_sheet(sheet, lib)
    p = Preset(data)
    u, = p.units()
    assert u.enabled is False
    assert u.params["Sustain"] == pytest.approx(0.7)
    assert u.params["Tone"] == pytest.approx(0.25)
    assert p.fixed()["Master Volume"] == pytest.approx(0.4)


def test_template(lib):
    sheet = parse_sheet({"preset": [{"name": "t", "component": [
        {"type": "Matched Cabinet Pro", "template": "Hot Solo+", "params": {"Volume": 0.5}}]}]})
    (_, data), = build_sheet(sheet, lib)
    u, = Preset(data).units()
    assert u.template == "Hot Solo+"
    assert u.params["Cabinet"] == 7
    assert u.params["Volume"] == 0.5


def test_deterministic_and_random(lib):
    pdef = load_sheet(EXAMPLES / "santana-europa.toml").presets[0]
    assert build(pdef, lib) == build(pdef, lib)
    assert build(pdef, lib, deterministic=False) != build(pdef, lib, deterministic=False)


def test_ids_differ_between_presets(lib):
    sheet = load_sheet(EXAMPLES / "pink-floyd-shine-on-you-crazy-diamond.toml")
    blobs = [Preset(d) for _, d in build_sheet(sheet, lib)]
    ids = [bytes(p.c.data[p.c.items()[0] + 24:p.c.items()[0] + 40]) for p in blobs]
    assert len(set(ids)) == len(ids)


@pytest.mark.parametrize("name", ["Plain", "Señor Ñandú", "Fire 🔥 lead", 'Say "hi"', "AC/DC & Co"])
def test_names(lib, name):
    sheet = parse_sheet({"preset": [{"name": name, "component": [{"type": "Skreamer"}]}]})
    (_, data), = build_sheet(sheet, lib)
    p = Preset(data)
    p.verify()
    assert p.name == name.replace("&", "and")


def test_empty_rack(lib):
    (_, data), = build_sheet(parse_sheet({"name": "Empty", "components": []}), lib)
    assert Preset(data).units() == []


def test_only_selected_presets(lib):
    sheet = load_sheet(EXAMPLES / "pink-floyd-shine-on-you-crazy-diamond.toml")
    res = build_sheet(sheet, lib, only=["shine on - lead"])
    assert [p.name for p, _ in res] == ["Shine On - Lead"]
    with pytest.raises(ValueError, match="no preset named"):
        build_sheet(sheet, lib, only=["nope"])


def test_safe_filename():
    assert safe_filename("AC/DC: Back in Black") == "ACDC Back in Black.ngrr"
    assert safe_filename("...") == "preset.ngrr"
