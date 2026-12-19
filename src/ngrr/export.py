"""Turning presets back into editable sheets (TOML or JSON)."""
from __future__ import annotations

import json

from . import combinator, tomlw
from .library import Library
from .preset import Preset, RackUnit
from .sheet import ComponentDef, MacroDef, PresetDef, Sheet, TargetDef, is_container
from .values import to_python
from .xmlutil import params_of

META_ORDER = ("title", "artist", "album", "year", "guitarist", "genre", "tags", "author",
              "links", "guitar_rig")


def friendly(v):
    """Show round knob values as percentages ("45%"); keep the rest exact."""
    if isinstance(v, float) and not isinstance(v, bool):
        pct = round(v * 100, 1)
        if abs(v * 100 - pct) < 1e-7:
            return f"{pct:g}%"
    return v


def _unit_def(u: RackUnit, lib: Library | None, full: bool, percent: bool,
              issues: list[str], where: str, defaults: dict | None = None) -> ComponentDef:
    """One rack unit as a sheet component.

    ``defaults`` maps parameter names to the values a build would write when the sheet
    leaves them out *other than* the library baseline (macro targets in a container).
    """
    if is_container(u.type):
        return _container_def(u, lib, full, percent, issues, where)
    params = dict(u.params)
    enabled = u.enabled
    if not full:
        base = {}
        if lib is not None and u.type in lib.components:
            base = lib.components[u.type].baseline(u.template)
        base.update(defaults or {})
        params = {k: v for k, v in params.items() if base.get(k) != v}
        if defaults and "On/Off" in defaults and defaults["On/Off"] == u.enabled:
            enabled = None                  # a macro switches it; the build derives it
    if percent:
        params = {k: friendly(v) for k, v in params.items()}
    note = ""
    if u.nested:
        note = f"contains nested components ({', '.join(u.nested)}); not editable through a sheet"
        issues.append(f"{where}: {u.type} {note}")
    elif lib is not None and u.type in lib.components and lib.components[u.type].routing:
        note = "part of a split rack: ngrr can't build split racks yet"
        issues.append(f"{where}: {note}")
    return ComponentDef(type=u.type, enabled=enabled, template=u.template, params=params, note=note)


def _container_def(u: RackUnit, lib: Library | None, full: bool, percent: bool,
                   issues: list[str], where: str) -> ComponentDef:
    info = combinator.read(u.block)
    kids = u.children()
    index = info.child_index()
    lost: list[str] = []
    label = where + (f" ({info.name})" if info.name else "")
    # which nested parameters the macros drive, and the values a build would derive
    derived: list[dict] = [{} for _ in kids]
    macros: list[MacroDef] = []
    for mac in info.macros:
        if not _kept(mac):
            continue                        # an unused, unnamed knob
        md = MacroDef(name="" if mac.default_name else mac.name,
                      type="button" if mac.button else "knob")
        if mac.button:
            md.value = "on" if mac.value >= 0.5 else "off"
        else:
            md.value = friendly(mac.value) if percent else mac.value
        for t in mac.targets:
            at = index.get((t.component_id, t.number))
            if at is None:
                lost.append(f"macro {mac.name!r} targets a component that isn't in the container")
                continue
            kid_ps = {q["id"]: q for q in params_of(kids[at].block)}
            q = kid_ps.get(t.param)
            if q is None:
                lost.append(f"macro {mac.name!r} targets {kids[at].type} parameter {t.param!r}, "
                            "which that component doesn't have; dropped")
                continue
            if t.mode != "0":
                lost.append(f"macro {mac.name!r}: target mode {t.mode} is written back as 0")
            names = [x["name"] for x in kid_ps.values()]
            param = q["name"] if names.count(q["name"]) == 1 else q["id"]
            lo = friendly(t.min) if percent else t.min
            hi = friendly(t.max) if percent else t.max
            md.targets.append(TargetDef(component=kids[at].type, param=param, instance=t.number,
                                        min=lo, max=hi, enabled=t.enabled))
            if t.enabled and combinator.fillable(q["value"], q["id"]):
                stored = combinator.implied(t.min, t.max, mac.value, q["id"], q["value"])
                derived[at][q["name"]] = to_python(stored) if q["id"] != "Pwr" else stored == "1"
        if mac.slot != len(macros) + 1:
            md.slot = mac.slot              # otherwise the build assigns the same slot
        macros.append(md)
    if info.connections:
        lost.append(f"{info.connections} modifier connection(s) inside the container "
                    "(e.g. an LFO moving a knob) are not exported")
    if info.bank not in ("", "User") and info.name:
        lost.append(f"its name comes from the {info.bank!r} bank; a build stores it in 'User'")
    comps = []
    for j, ku in enumerate(kids):
        kw = f"{label} / {ku.type} (#{j + 1})"
        if is_container(ku.type):
            lost.append("it holds another Container, which sheets can't express")
            comps.append(ComponentDef(type=ku.type, enabled=ku.enabled,
                                      note="nested Container: not editable through a sheet"))
            continue
        comps.append(_unit_def(ku, lib, full, percent, issues, kw, derived[j]))
    used = max((m.slot for m in info.macros if _kept(m)), default=0)
    shown = None if info.shown == combinator.default_shown(used) else info.shown
    issues += [f"{label}: {x}" for x in lost]
    return ComponentDef(type=u.type, enabled=u.enabled, name=info.name, components=comps,
                        macros=macros, collapsed=True if info.collapsed else None,
                        macro_slots=shown, note="; ".join(lost))


def _kept(mac: combinator.Macro) -> bool:
    return bool(mac.targets or not mac.default_name or mac.button)


def preset_to_def(p: Preset, lib: Library | None = None, full: bool = False,
                  percent: bool = True, issues: list[str] | None = None) -> PresetDef:
    """A preset as a sheet definition. Things a sheet can't express are appended to ``issues``."""
    issues = [] if issues is None else issues
    comps = [_unit_def(u, lib, full, percent, issues, f"{p.name} / {u.type} (#{i + 1})")
             for i, u in enumerate(p.units())]
    rack = p.fixed("Rack")
    if not full and lib is not None and lib.base:
        base_rack = lib.base_preset().fixed("Rack")
        rack = {k: v for k, v in rack.items() if base_rack.get(k) != v}
    if percent:
        rack = {k: friendly(v) for k, v in rack.items()}
    return PresetDef(name=p.name, components=comps, fixed={"Rack": rack} if rack else {})


def presets_to_sheet(presets: list[Preset], lib: Library | None = None, full: bool = False,
                     meta: dict | None = None, percent: bool = True,
                     issues: list[str] | None = None) -> Sheet:
    defs = [preset_to_def(p, lib, full, percent, issues) for p in presets]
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
            out += _component_toml(c, "preset.component", "")
    return "\n".join(out).lstrip("\n") + "\n"


def _component_toml(c: ComponentDef, table: str, pad: str) -> list[str]:
    out = ["", f"{pad}[[{table}]]", f"{pad}type = {tomlw.basic_string(c.type)}"]
    if c.name:
        out.append(f"{pad}name = {tomlw.basic_string(c.name)}")
    if c.enabled is not None:
        out.append(f"{pad}enabled = {tomlw.value(c.enabled)}")
    if c.template:
        out.append(f"{pad}template = {tomlw.basic_string(c.template)}")
    if c.collapsed is not None:
        out.append(f"{pad}collapsed = {tomlw.value(c.collapsed)}")
    if c.macro_slots is not None:
        out.append(f"{pad}macro_slots = {c.macro_slots}")
    if c.note:
        out.append(f"{pad}note = {tomlw.value(c.note)}")
    if c.params:
        inline = tomlw.inline_table(c.params)
        if len(pad) + len(inline) <= 88:
            out.append(f"{pad}params = {inline}")
        else:
            out.append(f"{pad}[{table}.params]")
            out += [f"{pad}{tomlw.key(k)} = {tomlw.value(v)}" for k, v in c.params.items()]
    for k in c.components:
        out += _component_toml(k, f"{table}.component", pad + "  ")
    for m in c.macros:
        out += ["", f"{pad}  [[{table}.macro]]"]
        d = m.as_dict()
        targets = d.pop("target")
        out += [f"{pad}  {tomlw.key(k)} = {tomlw.value(v)}" for k, v in d.items()]
        if not targets:
            out.append(f"{pad}  target = []")
        else:
            out.append(f"{pad}  target = [")
            out += [f"{pad}    {tomlw.inline_table(t)}," for t in targets]
            out.append(f"{pad}  ]")
    return out
