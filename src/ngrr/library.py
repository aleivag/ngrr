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

from . import combinator, tomlw
from .preset import Preset
from .sheet import is_container
from .values import to_python
from .xmlutil import (VIEW, comp_header, nested_blocks, params_of, reset_remotes, template_name,
                      xml_unescape)

# importlib.resources works from a normal install, a zipapp, PyInstaller and Nuitka builds.
# It returns a pathlib.Path or a zipfile.Path; only their common API is used below.
BUILTIN_DIR = importlib.resources.files("ngrr") / "data"


def user_dir() -> Path:
    if os.name == "nt" and os.environ.get("APPDATA"):
        return Path(os.environ["APPDATA"]) / "ngrr" / "library"
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
    return Path(base) / "ngrr" / "library"


# Parts of split racks: they only make sense around other components, which sheets
# can't express yet, so they are learned but not buildable. (Containers are buildable:
# their nested components are written in the sheet.)
ROUTING = {"Split", "Split B", "Split Mix", "CrossOver", "CrossOver B", "CrossOver Mix",
           "SplitMS", "SplitMS B", "SplitMS Mix"}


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
    gr_version: str = ""        # Guitar Rig version that saved the learned copy
    seen: int = 0               # how many learned presets use it (a popularity hint)
    routing: bool = False       # split rack part: not buildable on its own
    display_name: str = ""      # name shown in Guitar Rig when it differs (e.g. "Traktor's Beat Masher")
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
                   notes=d.get("notes", {}), gr_version=d.get("gr_version", ""),
                   seen=d.get("seen", 0), routing=d.get("routing", False),
                   display_name=d.get("display_name", ""), origin=path)

    def to_toml(self) -> str:
        head = {"name": self.name, **({"display_name": self.display_name} if self.display_name else {}),
                "id": self.id, "category": self.category,
                "description": self.description, "source": self.source}
        if self.edition_tags:
            head["edition_tags"] = self.edition_tags
        if self.nested:
            head["nested"] = True
        if self.gr_version:
            head["gr_version"] = self.gr_version
        if self.seen:
            head["seen"] = self.seen
        if self.routing:
            head["routing"] = True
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
                self.components[c.name] = _merge(self.components.get(c.name), c)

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
        key = re.sub(r"[^a-z0-9+]", "", str(name).lower())
        for c in self.components.values():          # case/punctuation-insensitive, or Guitar Rig's display name
            if key in (re.sub(r"[^a-z0-9+]", "", c.name.lower()),
                       re.sub(r"[^a-z0-9+]", "", c.display_name.lower()) or None):
                return c
        names = list(self.components) + [c.display_name for c in self.components.values() if c.display_name]
        hint = difflib.get_close_matches(str(name), names, n=1, cutoff=0.5)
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
        """Learn components (and maybe the empty base) from one preset; write them to ``into``."""
        return self.learn_many([Path(path)], into, replace=replace, replace_base=replace_base).log

    def learn_many(self, paths, into: Path | None, replace: bool = False,
                   replace_base: bool = False) -> "LearnReport":
        """Learn from many presets (directories are scanned recursively).

        For every component the best copy wins: saved by the newest Guitar Rig version,
        then a top-level (not nested) copy, then one without a factory setup applied.
        Factory setups are collected when their parameters match that copy's layout.
        ``into=None`` is a dry run: the report is produced, nothing is written.
        """
        rep = LearnReport()
        if into is not None:
            (into / "components").mkdir(parents=True, exist_ok=True)
        cands: dict[str, list[_Candidate]] = {}
        for f in _expand(paths):
            try:
                data = f.read_bytes()
                p = Preset(data)
            except (OSError, ValueError) as ex:
                rep.failed.append((f, str(ex)))
                continue
            rep.files += 1
            rack, tags, ver = p.rack(), set(p.edition_tags()), _gr_version(p.main)
            if not rack and (self.base is None or replace_base) and into is not None:
                (into / "base.ngrr").write_bytes(data)
                self.base, self.base_source = data, str(into / "base.ngrr")
                rep.log.append(f"[base] {f.name}: empty preset stored as the build base")
            for blk in rack:
                for c in _walk(blk, top=True):
                    c.file, c.version, c.tags, c.alone = f.name, ver, tags, len(rack) == 1
                    cands.setdefault(c.name, []).append(c)

        for name, cs in sorted(cands.items()):
            best = max(cs, key=lambda c: (c.version, c.top, c.template is None, len(c.params)))
            layout = [q["name"] for q in best.params]
            setups: dict[str, tuple] = {}
            for c in cs:
                if c.template and c.bank == "Factory" and [q["name"] for q in c.params] == layout:
                    if c.template not in setups or c.version > setups[c.template][0]:
                        setups[c.template] = (c.version, {q["name"]: q["value"] for q in c.params
                                                          if q["id"] != "Pwr"})
            setups_ = {k: v for k, (_ver, v) in sorted(setups.items())}
            alone = [c.tags for c in cs if c.alone]
            tagsets = alone or ([c.tags for c in cs] if len(cs) >= 5 else [])
            ed = sorted(set.intersection(*tagsets)) if tagsets else None
            known = self.components.get(name)
            if known is not None and not replace:
                k_layout = [q["name"] for q in known.params]
                added = [t for t, v in setups_.items()
                         if t not in known.variants and list(v) == [n for n in k_layout if n != "On/Off"]]
                for t in added:
                    known.variants[t] = setups_[t]
                known.seen = max(known.seen, len(cs))
                known.gr_version = known.gr_version or _fmt(best.version)
                if added or into is not None:
                    rep.updated.append((name, len(added)))
                if into is not None:
                    self._save(known, into)
                continue
            xml = best.xml
            if is_container(name):
                xml = combinator.skeleton(xml)      # keep the shell, not the factory content
            comp = Component(
                name=name, id=best.cid, xml=xml, source=best.file,
                category=known.category if known else ("Routing" if name in ROUTING or is_container(name) else ""),
                description=known.description if known else "",
                notes=known.notes if known else {},
                edition_tags=ed or None, nested=bool(nested_blocks(xml)),
                variants={**(known.variants if known else {}), **setups_},
                gr_version=_fmt(best.version), seen=len(cs), routing=name in ROUTING)
            self.components[name] = comp
            rep.new.append((name, len(comp.params), len(setups_), _fmt(best.version)))
            if into is not None:
                self._save(comp, into)
        rep.log += [f"  + {n} ({k} parameters, {v} setups, GR {ver})" for n, k, v, ver in rep.new]
        rep.log += [f"  = {n} (known; {a} new setups)" for n, a in rep.updated]
        return rep

    def _save(self, comp: Component, into: Path) -> None:
        path = into / "components" / f"{slug(comp.name)}.toml"
        path.write_text(comp.to_toml(), encoding="utf-8")
        comp.origin = path


@dataclass
class _Candidate:
    name: str
    cid: str
    xml: str
    top: bool
    template: str | None
    bank: str
    params: list
    file: str = ""
    version: tuple = ()
    tags: set = field(default_factory=set)
    alone: bool = False


@dataclass
class LearnReport:
    files: int = 0
    failed: list = field(default_factory=list)       # (path, reason)
    new: list = field(default_factory=list)          # (name, n params, n setups, version)
    updated: list = field(default_factory=list)      # (name, n setups added)
    log: list = field(default_factory=list)


def _merge(below: Component | None, above: Component) -> Component:
    """Layer ``above`` over ``below``: setups and notes are combined, and metadata the
    upper layer leaves empty (category, description ...) comes from below. So a user's
    learned copy keeps the setups it found while picking up ngrr's newer docs."""
    if below is None:
        return above
    above.variants = {**below.variants, **above.variants}
    above.notes = {**below.notes, **above.notes}
    for attr in ("category", "description", "gr_version", "display_name"):
        if not getattr(above, attr):
            setattr(above, attr, getattr(below, attr))
    above.seen = max(above.seen, below.seen)
    return above


def _expand(paths):
    for p in paths:
        p = Path(p)
        if p.is_dir():
            yield from sorted(x for x in p.rglob("*.ngrr") if x.is_file())
        else:
            yield p


def _gr_version(main_xml: str) -> tuple:
    m = re.search(r'major-version="(\d+)" micro-version="(\d+)" minor-version="(\d+)"', main_xml)
    return (int(m.group(1)), int(m.group(3)), int(m.group(2))) if m else (0, 0, 0)


def _fmt(v: tuple) -> str:
    return ".".join(map(str, v)) if v and any(v) else ""


def _reindent(blk: str, indent: int = 6) -> str:
    """Shift a (possibly nested) component block so it starts at rack level."""
    lines = blk.split("\n")
    have = len(lines[0]) - len(lines[0].lstrip(" "))
    d = have - indent
    if d <= 0:
        return blk
    return "\n".join(line[d:] if line.startswith(" " * d) else line for line in lines)


def _walk(blk: str, top: bool):
    """The component and every component nested in it."""
    cid, raw_name, _ = comp_header(blk)
    m = VIEW.search(blk)
    tpl = m.group(4) if m else None
    yield _Candidate(name=xml_unescape(raw_name), cid=cid, xml=reset_remotes(_reindent(blk)), top=top,
                     template=None if tpl in (None, "", "INIT") else xml_unescape(tpl),
                     bank=m.group(2) if m else "", params=params_of(blk))
    for a, b in nested_blocks(blk):
        yield from _walk(blk[a:b], top=False)
