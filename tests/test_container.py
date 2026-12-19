"""Containers: grouped components with macro controls."""
import re

import pytest

from conftest import EXAMPLES
from ngrr import Library, Preset, build, load_sheet, loads_sheet, parse_sheet
from ngrr import combinator
from ngrr.builder import build_sheet, song_def
from ngrr.cli import main
from ngrr.export import dumps_toml, preset_to_def, presets_to_sheet
from ngrr.preset import RackUnit
from ngrr.sheet import SheetError
from ngrr.xmlutil import params_of

SOLO = '''
title = "Container test"

[[preset]]
name = "Grouped Solo"

[[preset.component]]
type = "Twang Reverb"
params = { Volume = "45%" }

[[preset.component]]
type = "Container"
name = "Solo"

  [[preset.component.component]]
  type = "Big Fuzz"
  params = { Sustain = "2:00", Tone = "42%", Volume = "35%" }

  [[preset.component.component]]
  type = "Phaser Nine"
  enabled = true
  params = { Rate = "20%" }

  [[preset.component.macro]]
  name = "Fuzz"
  type = "button"
  value = "off"
  target = [ { component = "Big Fuzz", param = "On/Off" } ]

  [[preset.component.macro]]
  name = "Phase"
  value = "50%"
  target = [ { component = "Phaser Nine", param = "Mix", min = "20%", max = "60%" } ]

[[preset.component]]
type = "Matched Cabinet Pro"
params = { Cabinet = 13 }
'''


def one(lib, text=SOLO):
    (pdef, data), = build_sheet(loads_sheet(text), lib)
    return pdef, Preset(data)


def container_unit(p: Preset) -> RackUnit:
    u, = [u for u in p.units() if u.type == "Container"]
    return u


def kid_param(u: RackUnit, kid: int, pid: str) -> str:
    return {q["id"]: q["value"] for q in params_of(u.children()[kid].block)}[pid]


def test_build_structure(lib):
    _, p = one(lib)
    p.verify()
    assert [u.type for u in p.units()] == ["Twang Reverb", "Container", "Matched Cabinet Pro"]
    u = container_unit(p)
    assert [k.type for k in u.children()] == ["Big Fuzz", "Phaser Nine"]
    info = combinator.read(u.block)
    assert (info.name, info.bank, info.collapsed, info.shown) == ("Solo", "User", False, 4)
    assert re.search(r'num-components="2"', u.block)
    fuzz, phase = info.macros[0], info.macros[1]
    assert (fuzz.name, fuzz.button, fuzz.value) == ("Fuzz", True, 0.0)
    assert [(t.param, t.number, t.min, t.max) for t in fuzz.targets] == [("Pwr", 1, 0.0, 1.0)]
    assert (phase.name, phase.button, phase.value) == ("Phase", False, 0.5)
    assert [(t.param, t.min, t.max) for t in phase.targets] == [("x", 0.2, 0.6)]
    assert all(m.default_name and not m.targets for m in info.macros[2:])
    assert 'controllermode0="1"' in u.block and 'controllermode1="0"' in u.block
    assert info.connections == 0


def test_macros_set_their_targets(lib):
    _, p = one(lib)
    u = container_unit(p)
    assert kid_param(u, 0, "Pwr") == "0"                  # the Fuzz button is off
    assert float(kid_param(u, 1, "x")) == pytest.approx(0.4)   # 20% + 50% * (60% - 20%)
    assert u.children()[0].params["Sustain"] == pytest.approx(0.7)


def test_explicit_param_wins_over_macro(lib):
    text = SOLO.replace('params = { Rate = "20%" }', 'params = { Rate = "20%", Mix = "90%" }')
    _, p = one(lib, text)
    assert float(kid_param(container_unit(p), 1, "x")) == pytest.approx(0.9)


def test_only_top_level_components_are_automated(lib):
    _, p = one(lib)
    db = re.search(r"<host-automationdb num-parameters=\"\d+\">(.*?)</host-automationdb>", p.main, re.S)
    automated = set(re.findall(r'uuid="([^"]*)"', db.group(1)))
    u = container_unit(p)
    assert re.search(r'uuid="([^"]*)"', u.block).group(1) in automated
    for k in u.children():
        assert re.search(r'uuid="([^"]*)"', k.block).group(1) not in automated


def test_reproducible(lib):
    a = build(loads_sheet(SOLO).presets[0], lib)
    assert a == build(loads_sheet(SOLO).presets[0], lib)
    b = build(loads_sheet(SOLO.replace('value = "50%"', 'value = "60%"')).presets[0], lib)
    assert a != b


def test_round_trip(lib):
    pdef, p = one(lib)
    sheet1 = presets_to_sheet([p], lib)
    text1 = dumps_toml(sheet1)
    rebuilt = Preset(build(loads_sheet(text1).presets[0], lib))
    assert dumps_toml(presets_to_sheet([rebuilt], lib)) == text1
    c = preset_to_def(p, lib).components[1]
    assert (c.type, c.name) == ("Container", "Solo")
    assert [k.type for k in c.components] == ["Big Fuzz", "Phaser Nine"]
    assert c.components[0].enabled is None                # derived from the Fuzz button
    assert "Mix" not in c.components[1].params            # derived from the Phase knob
    assert [m.as_dict() for m in c.macros] == [m.as_dict() for m in pdef.components[1].macros]


def test_round_trip_keeps_values_that_disagree_with_a_macro(lib):
    text = SOLO.replace('params = { Rate = "20%" }', 'params = { Rate = "20%", Mix = "90%" }')
    _, p = one(lib, text)
    c = preset_to_def(p, lib).components[1]
    assert c.components[1].params["Mix"] == "90%"


def test_container_without_macros(lib):
    sheet = parse_sheet({"preset": [{"name": "plain", "component": [
        {"type": "Skreamer"},
        {"type": "Container", "component": [{"type": "Tape Echo"}, {"type": "Studio Reverb"}]},
        {"type": "Matched Cabinet Pro"}]}]})
    (_, data), = build_sheet(sheet, lib)
    p = Preset(data)
    p.verify()
    u = container_unit(p)
    info = combinator.read(u.block)
    assert info.name == "" and not any(m.targets for m in info.macros)
    assert [k.type for k in u.children()] == ["Tape Echo", "Studio Reverb"]
    c = preset_to_def(p, lib).components[1]
    assert c.macros == [] and c.name == ""


def test_same_component_twice_uses_instances(lib):
    sheet = parse_sheet({"preset": [{"name": "two", "component": [{"type": "Container", "component": [
        {"type": "Tape Echo"}, {"type": "Tape Echo"}],
        "macro": [{"name": "Echo 2", "target": [{"component": "Tape Echo", "instance": 2,
                                                  "param": "Feedback", "max": "70%"}]}]}]}]})
    (_, data), = build_sheet(sheet, lib)
    u = container_unit(Preset(data))
    t, = combinator.read(u.block).macros[0].targets
    assert t.number == 2
    c = preset_to_def(Preset(data), lib).components[0]
    assert c.macros[0].targets[0].instance == 2


def test_collapsed_slots_and_disabled_container(lib):
    text = SOLO.replace('name = "Solo"', 'name = "Solo"\nenabled = false\ncollapsed = true\nmacro_slots = 16')
    _, p = one(lib, text)
    u = container_unit(p)
    info = combinator.read(u.block)
    assert u.enabled is False and info.collapsed and info.shown == 16
    c = preset_to_def(p, lib).components[1]
    assert (c.enabled, c.collapsed, c.macro_slots) == (False, True, 16)


@pytest.mark.parametrize("comp, msg", [
    ({"type": "Container", "component": [{"type": "Container", "component": [{"type": "Skreamer"}]}]},
     "can't hold another Container"),
    ({"type": "Skreamer", "component": [{"type": "Big Fuzz"}]}, "only make sense on a Container"),
    ({"type": "Container"}, "at least one"),
    ({"type": "Container", "component": [{"type": "Skreamer"}],
      "macro": [{"slot": 2, "target": []}, {"slot": 2, "target": []}]}, "slot 2 is used twice"),
    ({"type": "Container", "component": [{"type": "Skreamer"}], "macro_slots": 5}, "4, 8 or 16"),
    ({"type": "Container", "component": [{"type": "Skreamer"}], "macro": [{"type": "fader"}]},
     "knob\" or \"button"),
    ({"type": "Container", "component": [{"type": "Skreamer"}],
      "macro": [{"target": [{"component": "Skreamer"}]}]}, "missing 'param'"),
])
def test_invalid_sheets(comp, msg):
    with pytest.raises(SheetError, match=re.escape(msg)):
        parse_sheet({"preset": [{"name": "x", "component": [comp]}]})


@pytest.mark.parametrize("macro, msg", [
    ({"target": [{"component": "Big Fuzz", "param": "Drive"}]}, "no 'Big Fuzz' in this container"),
    ({"target": [{"component": "Skreamer", "param": "Tonee"}]}, "did you mean 'Tone'"),
    ({"target": [{"component": "Skreamer", "param": "Tone", "instance": 2}]}, "holds 1"),
    ({"value": "120%", "target": []}, "0..1"),
])
def test_invalid_macros(lib, macro, msg):
    sheet = parse_sheet({"preset": [{"name": "x", "component": [
        {"type": "Container", "component": [{"type": "Skreamer"}], "macro": [macro]}]}]})
    with pytest.raises(ValueError, match=re.escape(msg)):
        build_sheet(sheet, lib)


def test_split_rack_inside_container_is_refused(lib):
    sheet = parse_sheet({"preset": [{"name": "x", "component": [
        {"type": "Container", "component": [{"type": "Split"}, {"type": "Skreamer"}]}]}]})
    with pytest.raises(ValueError, match="split racks can't be built"):
        build_sheet(sheet, lib)


def test_export_reports_what_it_cannot_express(lib):
    _, p = one(lib)
    u = container_unit(p)
    blk = u.block.replace('num-connections="0"', 'num-connections="2"')
    blk = blk.replace('target-name="x"', 'target-name="nope"')
    from ngrr.export import _unit_def
    issues = []
    c = _unit_def(RackUnit.from_block(blk), lib, False, True, issues, "p / Container (#1)")
    assert any("2 modifier connection(s)" in i for i in issues)
    assert any("'nope'" in i for i in issues)
    assert "modifier connection" in c.note
    assert [len(m.targets) for m in c.macros] == [1, 0]


def test_cli_export_warns(lib, tmp_path, capsys):
    sheet = tmp_path / "s.toml"
    sheet.write_text(SOLO, encoding="utf-8")
    assert main(["--no-user-library", "build", str(sheet), "-o", str(tmp_path)]) is None
    capsys.readouterr()
    main(["--no-user-library", "export", str(tmp_path / "Grouped Solo.ngrr")])
    out = capsys.readouterr()
    assert "[[preset.component.component]]" in out.out and "[[preset.component.macro]]" in out.out
    assert "warning" not in out.err


def test_bundled_container_is_an_empty_shell():
    c = Library.load(user=False).get("Container")
    assert not c.routing
    info = combinator.read(c.xml)
    assert info.children == [] and info.name == ""
    assert not any(m.targets or not m.default_name for m in info.macros)


def test_learn_keeps_the_shell_and_the_nested_components(lib, tmp_path):
    _, p = one(lib)
    src = tmp_path / "grouped.ngrr"
    src.write_bytes(p.data)
    fresh = Library()
    fresh.base = lib.base
    fresh.learn_many([src], tmp_path / "lib")
    names = {f.stem for f in (tmp_path / "lib" / "components").iterdir()}
    assert {"container", "big-fuzz", "phaser-nine", "twang-reverb"} <= names
    learned = fresh.components["Container"]
    assert combinator.read(learned.xml).children == [] and "Solo" not in learned.xml
    assert not learned.routing and learned.category == "Routing"


def test_example_sheet_uses_a_container(lib):
    sheet = load_sheet(EXAMPLES / "grouped-solo.toml")
    results = build_sheet(sheet, lib)
    assert any(c.type == "Container" for p, _ in results for c in p.components)


def test_song_preset(lib):
    sheet = load_sheet(EXAMPLES / "pink-floyd-shine-on-you-crazy-diamond.toml")
    song, warnings = song_def(sheet)
    p = Preset(build(song, lib))
    p.verify()
    units = p.units()
    assert [combinator.read(u.block).name for u in units] == [x.name for x in sheet.presets]
    assert [u.enabled for u in units] == [True] + [False] * (len(units) - 1)
    for u, pdef in zip(units, sheet.presets):
        assert [k.type for k in u.children()] == [c.type for c in pdef.components]


def test_song_preset_refuses_nested_containers(lib):
    with pytest.raises(ValueError, match="already uses a Container"):
        song_def(loads_sheet(SOLO))


def test_cli_song(tmp_path, capsys):
    src = EXAMPLES / "santana-europa.toml"
    main(["--no-user-library", "build", "--song", str(src), "-o", str(tmp_path)])
    out = capsys.readouterr().out
    assert "(all parts).ngrr" in out
    assert len(list(tmp_path.glob("*.ngrr"))) == len(load_sheet(src).presets) + 1


def test_macro_range_is_stored_on_the_target(lib):
    _, p = one(lib)
    phaser = container_unit(p).children()[1].block
    m = re.search(r'<parameter id="x" [^>]*>\s*<base-parameters remote-max="([^"]*)" remote-min="([^"]*)"', phaser)
    assert (m.group(2), m.group(1)) == ("0.200000", "0.600000")


def test_leftover_remote_ranges_are_reset(lib):
    from ngrr.xmlutil import REMOTE
    sheet = parse_sheet({"preset": [{"name": "x", "component": [{"type": "Hot Solo+"}]}]})
    (_, data), = build_sheet(sheet, lib)
    blk = Preset(data).rack()[0]
    assert all((float(a), float(b)) == (1, 0) for a, b in REMOTE.findall(blk))


def test_json_round_trip(lib):
    from ngrr.export import dumps_json
    _, p = one(lib)
    sheet = presets_to_sheet([p], lib)
    again = loads_sheet(dumps_json(sheet), fmt="json")
    assert again.as_dict()["preset"] == sheet.as_dict()["preset"]
