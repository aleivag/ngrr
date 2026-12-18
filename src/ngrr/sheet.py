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


@dataclass
class ComponentDef:
    type: str
    enabled: bool | None = None
    template: str | None = None
    params: dict = field(default_factory=dict)
    note: str = ""

    def as_dict(self) -> dict:
        d: dict = {"type": self.type}
        if self.enabled is not None:
            d["enabled"] = self.enabled
        if self.template:
            d["template"] = self.template
        if self.params:
            d["params"] = dict(self.params)
        if self.note:
            d["note"] = self.note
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


def _component(d, where: str) -> ComponentDef:
    if not isinstance(d, dict):
        raise SheetError(f"{where}: expected a table with a 'type', got {d!r}")
    _unknown(d, COMPONENT_KEYS, where)
    if not d.get("type"):
        raise SheetError(f"{where}: missing 'type' (the Guitar Rig component name)")
    params = d.get("params", {})
    if not isinstance(params, dict):
        raise SheetError(f"{where}: 'params' must be a table of parameter = value")
    enabled = d.get("enabled")
    if enabled is not None and not isinstance(enabled, bool):
        raise SheetError(f"{where}: 'enabled' must be true or false")
    return ComponentDef(type=d["type"], enabled=enabled, template=d.get("template"),
                        params=dict(params), note=d.get("note", ""))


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
