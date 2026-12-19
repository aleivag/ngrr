"""Preset definitions ("sheets").

A *sheet* describes one or more presets plus information about them,
typically a song with a preset per part.  Sheets are TOML (preferred:
comments, multi-line text) or JSON.  See ``ngrr docs format``.

The single-preset JSON accepted by the original ngrr.py is still valid::

    {"name": "...", "fixed": {...}, "components": [...]}
"""
from __future__ import annotations

import difflib
import json
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

# Keys with a meaning to ngrr or the preset site; any other top-level key is
# kept in ``Sheet.meta`` untouched, so collections can add their own.
META_KEYS = ("title", "artist", "album", "year", "guitarist", "genre", "tags",
             "author", "description", "links", "guitar_rig")
PRESET_KEYS = {"name", "part", "description", "tags", "fixed", "component", "components"}
COMPONENT_KEYS = {"type", "enabled", "template", "params", "note"}
CONTAINER_KEYS = {"name", "component", "components", "macro", "macros", "collapsed", "macro_slots"}
MACRO_KEYS = {"name", "type", "value", "slot", "target", "targets"}
TARGET_KEYS = {"component", "instance", "param", "min", "max", "enabled"}
MACRO_TYPES = ("knob", "button")


def is_container(type_: str) -> bool:
    """Is this the Guitar Rig Container (the only component that holds others)?"""
    return "".join(ch for ch in str(type_).lower() if ch.isalnum()) == "container"


@dataclass
class TargetDef:
    """One parameter a container macro moves."""
    component: str                  # nested component type, as in its 'type'
    param: str                      # parameter name or id
    instance: int = 1               # which one, when the container holds several of that type
    min: object = 0.0               # macro at its minimum puts the parameter here (0..1, "45%" ...)
    max: object = 1.0
    enabled: bool = True

    def as_dict(self) -> dict:
        d: dict = {"component": self.component}
        if self.instance != 1:
            d["instance"] = self.instance
        d["param"] = self.param
        if self.min not in (0, 0.0, "0%"):
            d["min"] = self.min
        if self.max not in (1, 1.0, "100%"):
            d["max"] = self.max
        if not self.enabled:
            d["enabled"] = False
        return d


@dataclass
class MacroDef:
    """One of a container's 16 macro controls."""
    name: str = ""
    type: str = "knob"              # "knob" or "button"
    value: object = None            # knob position or button state; None = knob 50%, button on
    slot: int | None = None         # 1..16; default: the next free slot
    targets: list[TargetDef] = field(default_factory=list)

    def as_dict(self) -> dict:
        d: dict = {}
        if self.name:
            d["name"] = self.name
        if self.type != "knob":
            d["type"] = self.type
        if self.value is not None:
            d["value"] = self.value
        if self.slot is not None:
            d["slot"] = self.slot
        d["target"] = [t.as_dict() for t in self.targets]
        return d


@dataclass
class ComponentDef:
    type: str
    enabled: bool | None = None
    template: str | None = None
    params: dict = field(default_factory=dict)
    note: str = ""
    # Container only
    name: str = ""
    components: list["ComponentDef"] = field(default_factory=list)
    macros: list[MacroDef] = field(default_factory=list)
    collapsed: bool | None = None
    macro_slots: int | None = None

    def as_dict(self) -> dict:
        d: dict = {"type": self.type}
        if self.name:
            d["name"] = self.name
        if self.enabled is not None:
            d["enabled"] = self.enabled
        if self.template:
            d["template"] = self.template
        if self.collapsed is not None:
            d["collapsed"] = self.collapsed
        if self.macro_slots is not None:
            d["macro_slots"] = self.macro_slots
        if self.params:
            d["params"] = dict(self.params)
        if self.note:
            d["note"] = self.note
        if self.components:
            d["component"] = [c.as_dict() for c in self.components]
        if self.macros:
            d["macro"] = [m.as_dict() for m in self.macros]
        return d


@dataclass
class PresetDef:
    name: str
    components: list[ComponentDef] = field(default_factory=list)
    fixed: dict[str, dict] = field(default_factory=dict)
    part: str = ""
    description: str = ""
    tags: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        d: dict = {"name": self.name}
        if self.part:
            d["part"] = self.part
        if self.description:
            d["description"] = self.description
        if self.tags:
            d["tags"] = list(self.tags)
        if self.fixed:
            d["fixed"] = {k: dict(v) for k, v in self.fixed.items()}
        d["component"] = [c.as_dict() for c in self.components]
        return d


@dataclass
class Sheet:
    meta: dict = field(default_factory=dict)
    presets: list[PresetDef] = field(default_factory=list)
    path: Path | None = None

    @property
    def title(self) -> str:
        return str(self.meta.get("title") or (self.presets[0].name if self.presets else ""))

    @property
    def artist(self) -> str:
        return str(self.meta.get("artist", ""))

    @property
    def description(self) -> str:
        return str(self.meta.get("description", ""))

    def as_dict(self) -> dict:
        d = dict(self.meta)
        d["preset"] = [p.as_dict() for p in self.presets]
        return d


class SheetError(ValueError):
    pass


def _unknown(keys, allowed, where: str):
    for k in keys:
        if k not in allowed:
            hint = difflib.get_close_matches(k, sorted(allowed), n=1)
            raise SheetError(f"{where}: unknown key {k!r}"
                             + (f" (did you mean {hint[0]!r}?)" if hint else "")
                             + f". Allowed: {', '.join(sorted(allowed))}")


def _merge_fixed(base: dict, over: dict) -> dict:
    out = {k: dict(v) for k, v in base.items()}
    for k, v in over.items():
        out.setdefault(k, {}).update(v)
    return out


def _list(d: dict, one: str, many: str, where: str) -> list:
    if one in d and many in d:
        raise SheetError(f"{where}: use either '{one}' or '{many}', not both")
    v = d.get(one, d.get(many, []))
    if isinstance(v, dict):
        v = [v]
    if not isinstance(v, list):
        raise SheetError(f"{where}: '{one}' must be an array of tables")
    return v


def _target(d, where: str) -> TargetDef:
    if not isinstance(d, dict):
        raise SheetError(f"{where}: expected a table like {{ component = \"Big Fuzz\", param = \"Volume\" }}")
    _unknown(d, TARGET_KEYS, where)
    for k in ("component", "param"):
        if not isinstance(d.get(k), str) or not d[k].strip():
            raise SheetError(f"{where}: missing '{k}'")
    inst = d.get("instance", 1)
    if isinstance(inst, bool) or not isinstance(inst, int) or inst < 1:
        raise SheetError(f"{where}: 'instance' must be 1, 2, ... (which {d['component']} in the container)")
    en = d.get("enabled", True)
    if not isinstance(en, bool):
        raise SheetError(f"{where}: 'enabled' must be true or false")
    return TargetDef(component=d["component"], param=d["param"], instance=inst,
                     min=d.get("min", 0.0), max=d.get("max", 1.0), enabled=en)


def _macro(d, where: str) -> MacroDef:
    if not isinstance(d, dict):
        raise SheetError(f"{where}: expected a table")
    _unknown(d, MACRO_KEYS, where)
    kind = d.get("type", "knob")
    if kind not in MACRO_TYPES:
        raise SheetError(f"{where}: 'type' must be \"knob\" or \"button\", got {kind!r}")
    slot = d.get("slot")
    if slot is not None and (isinstance(slot, bool) or not isinstance(slot, int) or not 1 <= slot <= 16):
        raise SheetError(f"{where}: 'slot' must be 1..16")
    name = d.get("name", "")
    if not isinstance(name, str):
        raise SheetError(f"{where}: 'name' must be text")
    targets = _list(d, "target", "targets", where)
    return MacroDef(name=name, type=kind, value=d.get("value"), slot=slot,
                    targets=[_target(t, f"{where} / target #{i + 1}") for i, t in enumerate(targets)])


def _component(d, where: str, depth: int = 0) -> ComponentDef:
    if not isinstance(d, dict):
        raise SheetError(f"{where}: expected a table with a 'type', got {d!r}")
    if not d.get("type"):
        _unknown(d, COMPONENT_KEYS | CONTAINER_KEYS, where)     # suggests 'type' for typos
        raise SheetError(f"{where}: missing 'type' (the Guitar Rig component name)")
    container = is_container(d["type"])
    if not container:
        extra = sorted(k for k in d if k in CONTAINER_KEYS)
        if extra:
            raise SheetError(f"{where}: {', '.join(repr(k) for k in extra)} only make sense on a "
                             f"Container; {d['type']!r} can't hold other components")
    _unknown(d, COMPONENT_KEYS | (CONTAINER_KEYS if container else set()), where)
    params = d.get("params", {})
    if not isinstance(params, dict):
        raise SheetError(f"{where}: 'params' must be a table of parameter = value")
    enabled = d.get("enabled")
    if enabled is not None and not isinstance(enabled, bool):
        raise SheetError(f"{where}: 'enabled' must be true or false")
    if not container:
        return ComponentDef(type=d["type"], enabled=enabled, template=d.get("template"),
                            params=dict(params), note=d.get("note", ""))
    if depth:
        raise SheetError(f"{where}: a Container can't hold another Container "
                         "(Guitar Rig's own presets never nest them; put the components side by side)")
    kids = _list(d, "component", "components", where)
    if not kids:
        raise SheetError(f"{where}: a Container needs at least one [[preset.component.component]]")
    for k in ("collapsed",):
        if k in d and not isinstance(d[k], bool):
            raise SheetError(f"{where}: '{k}' must be true or false")
    shown = d.get("macro_slots")
    if shown is not None and shown not in (4, 8, 16):
        raise SheetError(f"{where}: 'macro_slots' (how many macro knobs Guitar Rig shows) must be 4, 8 or 16")
    name = d.get("name", "")
    if not isinstance(name, str):
        raise SheetError(f"{where}: 'name' must be text")
    comp = ComponentDef(
        type=d["type"], enabled=enabled, template=d.get("template"), params=dict(params),
        note=d.get("note", ""), name=name.strip(), collapsed=d.get("collapsed"), macro_slots=shown,
        components=[_component(c, f"{where} / component #{i + 1}", depth + 1) for i, c in enumerate(kids)],
        macros=[_macro(m, f"{where} / macro #{i + 1}")
                for i, m in enumerate(_list(d, "macro", "macros", where))])
    _check_macros(comp, where)
    return comp


def _check_macros(comp: ComponentDef, where: str) -> None:
    """Slot checks; target references are resolved by the builder (it knows the library)."""
    taken = [m.slot for m in comp.macros if m.slot is not None]
    dupes = sorted({s for s in taken if taken.count(s) > 1})
    if dupes:
        raise SheetError(f"{where}: macro slot {dupes[0]} is used twice")
    if len(comp.macros) > 16:
        raise SheetError(f"{where}: a Container has 16 macro slots, got {len(comp.macros)} macros")


def _preset(d, where: str, default_fixed: dict) -> PresetDef:
    if not isinstance(d, dict):
        raise SheetError(f"{where}: expected a table")
    _unknown(d, PRESET_KEYS, where)
    name = str(d.get("name", "")).strip()
    if not name:
        raise SheetError(f"{where}: every preset needs a non-empty 'name'")
    if "component" in d and "components" in d:
        raise SheetError(f"{where}: use either 'component' or 'components', not both")
    comps = d.get("component", d.get("components", []))
    if not isinstance(comps, list):
        raise SheetError(f"{where}: 'component' must be an array ([[preset.component]])")
    fixed = d.get("fixed", {})
    if not isinstance(fixed, dict) or not all(isinstance(v, dict) for v in fixed.values()):
        raise SheetError(f"{where}: 'fixed' must look like {{ Rack = {{ \"Master Volume\" = 0.5 }} }}")
    tags = d.get("tags", [])
    return PresetDef(
        name=name,
        components=[_component(c, f"{where} / component #{i + 1}") for i, c in enumerate(comps)],
        fixed=_merge_fixed(default_fixed, fixed),
        part=str(d.get("part", "")), description=str(d.get("description", "")).strip(),
        tags=[tags] if isinstance(tags, str) else list(tags))


def parse_sheet(data: dict, path: Path | None = None) -> Sheet:
    """Turn a decoded TOML/JSON document into a :class:`Sheet`."""
    if not isinstance(data, dict):
        raise SheetError("a definition must be a table/object at the top level")
    if "preset" not in data and "presets" not in data and ("components" in data or "name" in data):
        # legacy single-preset definition
        fixed = data.get("fixed", {})
        rest = {k: v for k, v in data.items() if k not in ("name", "fixed", "components")}
        p = _preset({"name": data.get("name", ""), "fixed": fixed,
                     "components": data.get("components", [])}, "preset", {})
        meta = {"title": p.name, **{k: v for k, v in rest.items() if k in META_KEYS}}
        return Sheet(meta=meta, presets=[p], path=path)
    if "preset" in data and "presets" in data:
        raise SheetError("use either [[preset]] or 'presets', not both")
    raw = data.get("preset", data.get("presets"))
    if isinstance(raw, dict):
        raw = [raw]
    if not isinstance(raw, list) or not raw:
        raise SheetError("no presets: add at least one [[preset]] section")
    defaults = data.get("defaults", {})
    if not isinstance(defaults, dict):
        raise SheetError("'defaults' must be a table")
    _unknown(defaults, {"fixed"}, "defaults")
    default_fixed = defaults.get("fixed", {})
    presets = [_preset(p, f"preset #{i + 1}", default_fixed) for i, p in enumerate(raw)]
    names = [p.name for p in presets]
    dupes = sorted({n for n in names if names.count(n) > 1})
    if dupes:
        raise SheetError(f"preset names must be unique within a sheet: {', '.join(dupes)}")
    meta = {k: v for k, v in data.items() if k not in ("preset", "presets", "defaults")}
    if isinstance(meta.get("description"), str):
        meta["description"] = meta["description"].strip()
    return Sheet(meta=meta, presets=presets, path=path)


def loads_sheet(text: str, fmt: str = "toml", path: Path | None = None) -> Sheet:
    try:
        data = tomllib.loads(text) if fmt == "toml" else json.loads(text)
    except tomllib.TOMLDecodeError as ex:
        raise SheetError(f"{path or 'TOML'}: {ex}") from None
    except json.JSONDecodeError as ex:
        raise SheetError(f"{path or 'JSON'}: {ex}") from None
    return parse_sheet(data, path)


def load_sheet(path) -> Sheet:
    path = Path(path)
    fmt = "json" if path.suffix.lower() == ".json" else "toml"
    try:
        return loads_sheet(path.read_text(encoding="utf-8"), fmt, path)
    except SheetError as ex:
        msg = str(ex)
        raise SheetError(msg if msg.startswith(str(path)) else f"{path}: {msg}") from None
