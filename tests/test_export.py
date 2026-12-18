import tomllib

import pytest

from conftest import EXAMPLES
from ngrr import Preset, build_sheet, dumps_json, dumps_toml, load_sheet, loads_sheet, presets_to_sheet


@pytest.mark.parametrize("full", [False, True])
def test_round_trip(lib, full):
    sheet = load_sheet(EXAMPLES / "pink-floyd-shine-on-you-crazy-diamond.toml")
    built = [Preset(d) for _, d in build_sheet(sheet, lib)]
    exported = presets_to_sheet(built, lib, full=full, meta={"title": "T", "artist": "A"})
    text = dumps_toml(exported, comment="hello")
    tomllib.loads(text)                                   # valid TOML
    again = [Preset(d) for _, d in build_sheet(loads_sheet(text), lib)]
    for a, b in zip(built, again):
        assert a.name == b.name
        assert [(u.type, u.enabled, u.template, u.params) for u in a.units()] == \
               [(u.type, u.enabled, u.template, u.params) for u in b.units()]
        assert a.fixed() == b.fixed()
    assert loads_sheet(dumps_json(exported), "json").as_dict() == loads_sheet(text).as_dict()


def test_export_is_minimal(lib):
    sheet = load_sheet(EXAMPLES / "santana-europa.toml")
    (_, data), = build_sheet(sheet, lib)
    ex = presets_to_sheet([Preset(data)], lib)
    skreamer = ex.presets[0].components[0]
    assert skreamer.params == {"Volume": "75%", "Tone": "45%", "Drive": "18%"}
    assert ex.presets[0].components[2].template == "Hot Solo+"
    assert ex.presets[0].components[2].params == {}


def test_multiline_and_quotes(lib):
    from ngrr import parse_sheet
    sheet = parse_sheet({
        "title": "It's \"quoted\"",
        "description": "line one\nline 'two' ''' and \"\"\" too\n",
        "preset": [{"name": "x", "description": "a\nb\\c"}],
    })
    text = dumps_toml(sheet)
    assert loads_sheet(text).as_dict() == sheet.as_dict()
