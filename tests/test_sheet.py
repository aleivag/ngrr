import pytest

from ngrr import SheetError, loads_sheet, parse_sheet

GOOD = '''
title = "Song"
artist = "Band"
custom_field = "kept"
[defaults.fixed.Rack]
"Limiter On/Off" = 1
"Master Volume" = 0.5
[[preset]]
name = "A"
[preset.fixed.Rack]
"Master Volume" = 0.4
[[preset.component]]
type = "Skreamer"
params = { Drive = "20%" }
[[preset]]
name = "B"
'''


def test_parse():
    s = loads_sheet(GOOD)
    assert s.title == "Song" and s.artist == "Band"
    assert s.meta["custom_field"] == "kept"
    a, b = s.presets
    assert a.fixed["Rack"] == {"Limiter On/Off": 1, "Master Volume": 0.4}
    assert b.fixed["Rack"] == {"Limiter On/Off": 1, "Master Volume": 0.5}
    assert a.components[0].params == {"Drive": "20%"}


@pytest.mark.parametrize("doc,msg", [
    ({}, "no presets"),
    ({"preset": [{"component": []}]}, "non-empty 'name'"),
    ({"preset": [{"name": "a", "colour": 1}]}, "unknown key 'colour'"),
    ({"preset": [{"name": "a", "component": [{"tipe": "x"}]}]}, "did you mean 'type'"),
    ({"preset": [{"name": "a", "component": [{"type": "x", "enabled": "yes"}]}]}, "true or false"),
    ({"preset": [{"name": "a"}, {"name": "a"}]}, "unique"),
    ({"preset": [{"name": "a", "fixed": {"Rack": 1}}]}, "fixed"),
])
def test_errors(doc, msg):
    with pytest.raises(SheetError, match=msg):
        parse_sheet(doc)


def test_toml_syntax_error():
    with pytest.raises(SheetError):
        loads_sheet("title = ")


def test_json():
    s = loads_sheet('{"title": "x", "preset": [{"name": "p", "component": [{"type": "Skreamer"}]}]}', "json")
    assert s.presets[0].components[0].type == "Skreamer"


def test_legacy():
    s = parse_sheet({"name": "Old", "components": [{"type": "Skreamer", "enabled": True}]})
    assert s.title == "Old" and s.presets[0].name == "Old"
