"""Turning presets back into editable sheets (TOML or JSON)."""
from __future__ import annotations

import json

from . import tomlw
from .library import Library
from .preset import Preset
from .sheet import ComponentDef, PresetDef, Sheet

META_ORDER = ("title", "artist", "album", "year", "guitarist", "genre", "tags", "author",
              "links", "guitar_rig")


def friendly(v):
    """Show round knob values as percentages ("45%"); keep the rest exact."""
    if isinstance(v, float) and not isinstance(v, bool):
        pct = round(v * 100, 1)
        if abs(v * 100 - pct) < 1e-7:
            return f"{pct:g}%"
    return v


def preset_to_def(p: Preset, lib: Library | None = None, full: bool = False,
                  percent: bool = True) -> PresetDef:
    comps = []
    for u in p.units():
        params = dict(u.params)
        if not full and lib is not None and u.type in lib.components:
            base = lib.components[u.type].baseline(u.template)
            params = {k: v for k, v in params.items() if base.get(k) != v}
        if percent:
            params = {k: friendly(v) for k, v in params.items()}
        note = (f"contains nested components ({', '.join(u.nested)}); not editable through a sheet"
                if u.nested else "")
        comps.append(ComponentDef(type=u.type, enabled=u.enabled, template=u.template,
                                  params=params, note=note))
    rack = p.fixed("Rack")
    if not full and lib is not None and lib.base:
        base_rack = lib.base_preset().fixed("Rack")
        rack = {k: v for k, v in rack.items() if base_rack.get(k) != v}
    if percent:
        rack = {k: friendly(v) for k, v in rack.items()}
    return PresetDef(name=p.name, components=comps, fixed={"Rack": rack} if rack else {})


def presets_to_sheet(presets: list[Preset], lib: Library | None = None, full: bool = False,
                     meta: dict | None = None, percent: bool = True) -> Sheet:
    defs = [preset_to_def(p, lib, full, percent) for p in presets]
    m = {"title": defs[0].name if len(defs) == 1 else ""}
    m.update({k: v for k, v in (meta or {}).items() if v not in (None, "")})
    return Sheet(meta=m, presets=defs)


def dumps_json(sheet: Sheet) -> str:
    return json.dumps(sheet.as_dict(), indent=2, ensure_ascii=False) + "\n"


def dumps_toml(sheet: Sheet, comment: str | None = None) -> str:
    out: list[str] = []
    if comment:
        out += [f"# {line}" if line else "#" for line in comment.splitlines()]
    meta = dict(sheet.meta)
    desc = meta.pop("description", "")
    ordered = {k: meta.pop(k) for k in META_ORDER if k in meta}
    ordered.update(meta)
    for k, v in ordered.items():
        out.append(f"{tomlw.key(k)} = {tomlw.value(v)}")
    if desc:
        out.append("description = " + tomlw.multiline_string(desc.rstrip("\n") + "\n"))
    for p in sheet.presets:
        out += ["", "[[preset]]", f"name = {tomlw.basic_string(p.name)}"]
        if p.part:
            out.append(f"part = {tomlw.basic_string(p.part)}")
        if p.tags:
            out.append(f"tags = {tomlw.value(p.tags)}")
        if p.description:
            out.append("description = " + tomlw.multiline_string(p.description.rstrip("\n") + "\n"))
        for fname, vals in p.fixed.items():
            if vals:
                out += ["", f"[preset.fixed.{tomlw.key(fname)}]"]
                out += [f"{tomlw.key(k)} = {tomlw.value(v)}" for k, v in vals.items()]
        for c in p.components:
            out += ["", "[[preset.component]]", f"type = {tomlw.basic_string(c.type)}"]
            if c.enabled is not None:
                out.append(f"enabled = {tomlw.value(c.enabled)}")
            if c.template:
                out.append(f"template = {tomlw.basic_string(c.template)}")
            if c.note:
                out.append(f"note = {tomlw.value(c.note)}")
            if c.params:
                inline = tomlw.inline_table(c.params)
                if len(inline) <= 88:
                    out.append(f"params = {inline}")
                else:
                    out.append("[preset.component.params]")
                    out += [f"{tomlw.key(k)} = {tomlw.value(v)}" for k, v in c.params.items()]
    return "\n".join(out).lstrip("\n") + "\n"
