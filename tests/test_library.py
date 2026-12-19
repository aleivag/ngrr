from conftest import LEGACY
from ngrr import Library, Preset, build_sheet, parse_sheet
from ngrr.library import Component, user_dir
from ngrr.xmlutil import reset_remotes


def test_builtin_matches_legacy_json():
    legacy = Library()
    legacy.add_legacy_json(LEGACY / "ngrr_library.json")
    builtin = Library.load(user=False)
    assert legacy.base == builtin.base
    assert set(legacy.components) <= set(builtin.components)
    for name, c in legacy.components.items():
        # same blocks, minus remote ranges left over from macros/LFOs in the source presets
        assert builtin.components[name].xml == reset_remotes(c.xml)


def test_builtin_has_no_factory_setups_and_all_categorized():
    builtin = Library.load(user=False)
    assert len(builtin.components) >= 140
    assert not any(c.variants for c in builtin.components.values())
    assert all(c.category for c in builtin.components.values())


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


def _preset_with(lib, tmp_path, name, components, version=None):
    from ngrr import build_sheet, parse_sheet
    (_, data), = build_sheet(parse_sheet({"preset": [{"name": name, "component": components}]}), lib)
    if version:
        data = data.replace(b'major-version="7" micro-version="2" minor-version="0"', version)
    # re-encode only if the length is unchanged (version strings have equal length here)
    f = tmp_path / f"{name}.ngrr"
    f.write_bytes(data)
    return f


def test_learn_folder_dry_run_and_routing(lib, tmp_path):
    src = tmp_path / "presets" / "sub"
    src.mkdir(parents=True)
    _preset_with(lib, src, "a", [{"type": "Skreamer"}, {"type": "Big Fuzz"}])
    _preset_with(lib, src.parent, "b", [{"type": "Matched Cabinet Pro", "template": "Hot Solo+"}])
    (src / "broken.ngrr").write_bytes(b"not a preset")
    fresh = Library()
    fresh.base = lib.base
    rep = fresh.learn_many([tmp_path / "presets"], None)
    assert rep.files == 2 and len(rep.failed) == 1
    assert {n for n, *_ in rep.new} == {"Skreamer", "Big Fuzz", "Matched Cabinet Pro"}
    assert fresh.components["Matched Cabinet Pro"].variants.keys() == {"Hot Solo+"}
    assert not (tmp_path / "config").exists()           # dry run wrote nothing
    with __import__("pytest").raises(ValueError, match="split racks"):
        from ngrr.library import Component
        from ngrr import build_sheet, parse_sheet
        fresh.components["Split"] = Component(name="Split", id="1", xml=lib.components["Skreamer"].xml,
                                              routing=True)
        build_sheet(parse_sheet({"preset": [{"name": "x", "component": [{"type": "Split"}]}]}), fresh)


def test_learn_prefers_newest_and_reads_nested():
    from ngrr.library import _reindent, _walk
    inner = '            <component id="15000" name="Skreamer" uuid="u2">\n              <parameter id="Pwr" name="On/Off" value="1"/>\n            </component>'
    outer = ('      <component id="1" name="Container" uuid="u1">\n'
             '        <component-gui>\n          <view component-template-bank="Factory" component-template-name="Big &amp; Loud" stored-view-mode="1" view-mode="1" visible="true"/>\n        </component-gui>\n'
             + inner + '\n      </component>')
    found = list(_walk(outer, top=True))
    assert [(c.name, c.top) for c in found] == [("Container", True), ("Skreamer", False)]
    assert found[0].template == "Big & Loud" and found[0].bank == "Factory"
    assert found[1].xml.startswith('      <component id="15000"')
    assert _reindent("      <x/>") == "      <x/>"


def test_padded_xml_blob(lib):
    """Some factory presets keep stale bytes after the main XML inside its blob."""
    import struct
    from ngrr import Preset, build_sheet, parse_sheet
    from ngrr.container import Container
    (_, data), = build_sheet(parse_sheet({"name": "pad", "components": [{"type": "Skreamer"}]}), lib)
    c = Container(data)
    (ms, me) = c.xml_spans()[1]
    padded = c.rebuild([(me, me, b"   stale tail")])        # grows the blob, not the XML length
    # undo the XML length growth so only the blob carries the padding
    lmx = ms - 12
    xl = struct.unpack_from("<I", padded, lmx + 8)[0]
    padded = bytearray(padded)
    struct.pack_into("<I", padded, lmx + 8, xl - len(b"   stale tail"))
    p = Preset(bytes(padded))
    assert p.units()[0].type == "Skreamer"


def test_layers_merge(tmp_path):
    """A user's learned copy adds setups but keeps the bundled category/description."""
    from ngrr.library import Component, user_dir
    builtin = Library.load(user=False)
    hw = builtin.components["High White"]
    d = user_dir() / "components"
    d.mkdir(parents=True)
    mine = Component(name="High White", id=hw.id, xml=hw.xml, variants={"Mine": {"Bass": "0.100000"}})
    (d / "high-white.toml").write_text(mine.to_toml())
    lib = Library.load()
    got = lib.components["High White"]
    assert got.category == hw.category and got.description == hw.description
    assert "Mine" in got.variants


def test_display_names(lib):
    assert lib.get("Traktor's Beat Masher").name == "Beatmasher"
    assert lib.get("phaser 9").name == "Phaser Nine"
    assert lib.get("Psyche Delay").name == "PsycheDelay"
    assert lib.get("hot solo+").name == "Hot Solo+"
