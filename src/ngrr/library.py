"""The component library: everything ngrr knows how to build.

Each Guitar Rig component has its own numeric id, parameter ids and XML
layout, so ngrr can only build components it has *seen* in a real preset.
Learned components are stored one per file::

    <library dir>/
        base.ngrr                   # an empty preset, used as the build base
        components/
            big-fuzz.toml           # name, id, category, notes, setups + the XML block
            ...

Libraries are layered; later layers override earlier ones:

1. the library bundled with ngrr (``ngrr/data``)
2. the user library (``~/.config/ngrr/library``, or ``%APPDATA%\\ngrr\\library``)
3. directories listed in ``$NGRR_LIBRARY`` (separated by ``os.pathsep``)
4. directories passed with ``--library``
"""
from __future__ import annotations

import base64
import difflib
import importlib.resources
import json
import os
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from . import tomlw
from .preset import Preset
from .values import to_python
from .xmlutil import comp_header, nested_blocks, params_of, template_name

# importlib.resources works from a normal install, a zipapp, PyInstaller and Nuitka builds.
# It returns a pathlib.Path or a zipfile.Path; only their common API is used below.
BUILTIN_DIR = importlib.resources.files("ngrr") / "data"


def user_dir() -> Path:
    if os.name == "nt" and os.environ.get("APPDATA"):
        return Path(os.environ["APPDATA"]) / "ngrr" / "library"
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
    return Path(base) / "ngrr" / "library"


def slug(name: str) -> str:
    s = name.lower().replace("+", " plus").replace("&", " and ")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "component"


@dataclass
class Component:
    name: str
    id: str
    xml: str
    source: str = ""
    category: str = ""
    description: str = ""
    edition_tags: list[str] | None = None
    nested: bool = False
    variants: dict[str, dict[str, str]] = field(default_factory=dict)
    notes: dict[str, str] = field(default_factory=dict)       # parameter name -> hint
    origin: Path | None = None

    @property
    def params(self) -> list[dict]:
        return params_of(self.xml)

    def baseline(self, template: str | None = None) -> dict[str, int | float]:
        """Parameter values a build starts from (before the definition's params)."""
        vals = {p["name"]: p["value"] for p in self.params}
        if template:
            vals.update(self.variants.get(template, {}))
        return {k: to_python(v) for k, v in vals.items()}

    # -- persistence
    @classmethod
    def from_toml(cls, path) -> "Component":
        d = tomllib.loads(path.read_bytes().decode("utf-8"))
        return cls(name=d["name"], id=str(d["id"]), xml=d["xml"].strip("\n"),
                   source=d.get("source", ""), category=d.get("category", ""),
                   description=d.get("description", "").strip(),
                   edition_tags=d.get("edition_tags"), nested=d.get("nested", False),
                   variants={k: {pk: str(pv) for pk, pv in v.items()}
                             for k, v in d.get("variants", {}).items()},
                   notes=d.get("notes", {}), origin=path)

    def to_toml(self) -> str:
        head = {"name": self.name, "id": self.id, "category": self.category,
                "description": self.description, "source": self.source}
        if self.edition_tags:
            head["edition_tags"] = self.edition_tags
        if self.nested:
            head["nested"] = True
        out = ["# Guitar Rig component for ngrr. Edit category/description/notes freely;",
               "# the xml block is copied verbatim into built presets.",
               tomlw.dumps(head).rstrip("\n"),
               "xml = '''\n" + self.xml + "\n'''"]
        tables = {}
        if self.notes:
            tables["notes"] = self.notes
        if self.variants:
            tables["variants"] = self.variants
        if tables:
            out.append("\n" + tomlw.dumps(tables).rstrip("\n"))
        return "\n".join(out) + "\n"


class Library:
    def __init__(self):
        self.base: bytes | None = None
        self.base_source: str = ""
        self.components: dict[str, Component] = {}
        self.dirs: list[Path] = []

    # -- loading
    @classmethod
    def load(cls, extra=(), builtin: bool = True, user: bool = True) -> "Library":
        lib = cls()
        if builtin:
            lib.add_dir(BUILTIN_DIR)
        layers: list[Path] = []
        if user:
            layers.append(user_dir())
        layers += [Path(p) for p in os.environ.get("NGRR_LIBRARY", "").split(os.pathsep) if p]
        layers += [Path(p) for p in extra]
        for p in layers:
            if p.suffix == ".json" and p.is_file():
                lib.add_legacy_json(p)
            elif p.is_dir():
                lib.add_dir(p)
            elif p in [Path(x) for x in extra]:
                raise ValueError(f"library {p} not found")
        return lib

    def add_dir(self, path) -> None:
        self.dirs.append(path)
        base = path / "base.ngrr"
        if base.is_file():
            self.base, self.base_source = base.read_bytes(), str(base)
        cdir = path / "components"
        if cdir.is_dir():
            for f in sorted((f for f in cdir.iterdir() if f.name.endswith(".toml")), key=lambda f: f.name):
                try:
                    c = Component.from_toml(f)
                except (tomllib.TOMLDecodeError, KeyError) as ex:
                    raise ValueError(f"{f}: broken component file: {ex}") from None
                self.components[c.name] = c

    def add_legacy_json(self, path: Path) -> None:
        """Read the library format of the original single-file ngrr.py."""
        with open(path, encoding="utf-8") as fh:
            d = json.load(fh)
        if d.get("base"):
            self.base, self.base_source = base64.b64decode(d["base"]["data_b64"]), str(path)
        for name, c in d.get("components", {}).items():
            self.components[name] = Component(
                name=name, id=c["id"], xml=c["xml"], source=c.get("source", ""),
                edition_tags=c.get("edition_tags"), nested=c.get("nested", False),
                variants=c.get("variants") or {}, origin=path)
        self.dirs.append(path)

    # -- lookup
    def get(self, name: str) -> Component:
        if name in self.components:
            return self.components[name]
        folded = {k.lower(): v for k, v in self.components.items()}
        if isinstance(name, str) and name.lower() in folded:
            return folded[name.lower()]
        hint = difflib.get_close_matches(str(name), list(self.components), n=1, cutoff=0.5)
        raise ValueError(f"component {name!r} is not in the library"
                         + (f" (did you mean {hint[0]!r}?)" if hint else "")
                         + ". Known: " + ", ".join(sorted(self.components)))

    def base_preset(self) -> Preset:
        if not self.base:
            raise ValueError("library has no base preset; save an empty rack in Guitar Rig "
                             "and run: ngrr learn <empty preset>.ngrr")
        return Preset(self.base)

    def categories(self) -> dict[str, list[Component]]:
        out: dict[str, list[Component]] = {}
        for c in sorted(self.components.values(), key=lambda c: c.name.lower()):
            out.setdefault(c.category or "Other", []).append(c)
        return dict(sorted(out.items()))

    # -- learning
    def learn(self, path: Path, into: Path, replace: bool = False,
              replace_base: bool = False) -> list[str]:
        """Learn components (and maybe the empty base) from a preset; write them to ``into``."""
        log: list[str] = []
        data = Path(path).read_bytes()
        p = Preset(data)
        src = Path(path).name
        rack = p.rack()
        tags = p.edition_tags()
        (into / "components").mkdir(parents=True, exist_ok=True)
        if not rack and (self.base is None or replace_base):
            (into / "base.ngrr").write_bytes(data)
            self.base, self.base_source = data, str(into / "base.ngrr")
            log.append(f"[base] {src}: empty preset stored as the build base")
        for blk in rack:
            cid, name, _ = comp_header(blk)
            tpl = template_name(blk)
            setup = ({p_["name"]: p_["value"] for p_ in params_of(blk) if p_["id"] != "Pwr"}
                     if tpl and tpl != "INIT" else None)
            known = self.components.get(name)
            if known is not None and not replace:
                if setup is not None and tpl not in known.variants:
                    known.variants[tpl] = setup
                    self._save(known, into)
                    log.append(f"  + {name}: setup '{tpl}' from {src}")
                else:
                    log.append(f"  = {name} (already known, kept)")
                continue
            comp = Component(
                name=name, id=cid, xml=blk, source=src,
                category=known.category if known else "",
                description=known.description if known else "",
                notes=known.notes if known else {},
                edition_tags=tags if len(rack) == 1 else None,
                nested=bool(nested_blocks(blk)),
                variants={**(known.variants if known else {}), **({tpl: setup} if setup else {})})
            self.components[name] = comp
            self._save(comp, into)
            log.append(f"  + {name} (id {cid}, {len(comp.params)} parameters) from {src}")
        return log

    def _save(self, comp: Component, into: Path) -> None:
        path = into / "components" / f"{slug(comp.name)}.toml"
        path.write_text(comp.to_toml(), encoding="utf-8")
        comp.origin = path
