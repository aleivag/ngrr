"""Building .ngrr presets from definitions."""
from __future__ import annotations

import base64
import copy
import datetime
import difflib
import hashlib
import json
import os
import re
import struct
import xml.etree.ElementTree as ET
from pathlib import Path

from . import combinator
from .container import Container, encode_name, name_span
from .library import Component, Library
from .preset import Preset
from .sheet import ComponentDef, MacroDef, PresetDef, Sheet, TargetDef, is_container
from .values import parse_value
from .xmlutil import (comp_header, fixed_block, params_of, rack_section, reset_remotes, set_params,
                      set_remote, set_template, template_name, xml_escape)

_DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
_MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def gr_time(when: datetime.datetime) -> str:
    """Guitar Rig's timestamp format, independent of the current locale."""
    return (f"{_DAYS[when.weekday()]} {_MONTHS[when.month - 1]} {when.day:02d} "
            f"{when:%H:%M:%S} {when.year}")


def build_time() -> datetime.datetime:
    """``$SOURCE_DATE_EPOCH`` if set (reproducible builds), else now."""
    sde = os.environ.get("SOURCE_DATE_EPOCH")
    if sde:
        return datetime.datetime.fromtimestamp(int(sde), datetime.timezone.utc).replace(tzinfo=None)
    return datetime.datetime.now()


class _Ids:
    """Identity bytes: derived from the definition (default) or random."""

    def __init__(self, seed: bytes | None):
        self.seed, self.n = seed, 0

    def take(self, k: int = 16) -> bytes:
        if self.seed is None:
            return os.urandom(k)
        self.n += 1
        return hashlib.sha256(self.seed + self.n.to_bytes(4, "little")).digest()[:k]

    def uuid(self) -> str:
        return base64.b64encode(self.take(16)).decode()


def clean_name(name: str) -> str:
    name = name.strip()
    if not name:
        raise ValueError("preset needs a non-empty name")
    return name.replace("&", "and").replace("<", "").replace(">", "")


class _Parts:
    """Turns component definitions into XML blocks (rack indent), collecting edition tags."""

    def __init__(self, lib: Library, ids: _Ids):
        self.lib, self.ids = lib, ids
        self.tags: set[str] = set()
        self.unknown_tags = False

    def component(self, comp: ComponentDef, label: str, inside: bool = False) -> tuple[str, Component]:
        entry = self.lib.get(comp.type)
        if is_container(entry.name):
            if inside:
                raise ValueError(f"{label}: a Container can't hold another Container")
            return self.container(comp, entry, label), entry
        if entry.routing:
            raise ValueError(f"{label}: split racks can't be built from a sheet yet")
        if comp.components or comp.macros:
            raise ValueError(f"{label}: only a Container can hold components or macros")
        blk = self._fresh(entry)
        vals: dict = {}
        if comp.template:
            if comp.template not in entry.variants:
                raise ValueError(f"{label}: setup {comp.template!r} not known. Known: "
                                 + (", ".join(sorted(entry.variants)) or "none yet"))
            vals.update(entry.variants[comp.template])
            blk = set_template(blk, "Factory", comp.template)
        elif template_name(blk) not in (None, "", "INIT"):
            blk = set_template(blk, "Factory", "INIT")   # don't claim a setup we didn't load
        vals.update(comp.params)
        if comp.enabled is not None:
            vals["Pwr"] = 1 if comp.enabled else 0
        return set_params(blk, vals, label), entry

    def _fresh(self, entry: Component, xml: str | None = None) -> str:
        """The definition's block with a new uuid; records its edition tags."""
        blk = reset_remotes(xml if xml is not None else entry.xml)   # no leftover macro/LFO ranges
        _cid, _n, old_uuid = comp_header(blk)
        blk = blk.replace(f'uuid="{old_uuid}"', f'uuid="{self.ids.uuid()}"', 1)
        if entry.edition_tags:
            self.tags.update(entry.edition_tags)
        else:
            self.unknown_tags = True
        return blk

    def container(self, comp: ComponentDef, entry: Component, label: str) -> str:
        if comp.template:
            raise ValueError(f"{label}: Containers take a 'name', not a 'template'")
        shell = self._fresh(entry, combinator.skeleton(entry.xml))
        kids: list[list] = []                       # [block, entry, definition, ranged param ids]
        for j, k in enumerate(comp.components):
            blk, kentry = self.component(k, f"{label} / {k.type} (#{j + 1})", inside=True)
            kids.append([blk, kentry, k, set()])
        taken = {m.slot for m in comp.macros if m.slot is not None}
        free = (s for s in range(1, combinator.SLOTS + 1) if s not in taken)
        macros = []
        for i, md in enumerate(comp.macros):
            mlabel = f"{label} / macro #{i + 1}" + (f" ({md.name})" if md.name else "")
            slot = md.slot or next(free)
            macro = combinator.Macro(slot=slot, name=md.name or f"Control {slot}",
                                     button=md.type == "button", value=_macro_value(md, mlabel))
            for j, t in enumerate(md.targets):
                macro.targets.append(self._target(kids, t, macro.value, f"{mlabel} / target #{j + 1}"))
            macros.append(macro)
        out = combinator.render(shell, [k[0] for k in kids], macros, name=comp.name,
                                collapsed=bool(comp.collapsed), shown=comp.macro_slots)
        vals = dict(comp.params)
        if comp.enabled is not None:
            vals["Pwr"] = 1 if comp.enabled else 0
        return set_params(out, vals, label) if vals else out

    def _target(self, kids: list[list], t: TargetDef, macro: float, label: str) -> combinator.Target:
        want = self.lib.get(t.component).name
        same = [k for k in kids if k[1].name == want]
        if not same:
            held = ", ".join(k[1].name for k in kids)
            raise ValueError(f"{label}: no {t.component!r} in this container. It holds: {held}")
        if t.instance > len(same):
            raise ValueError(f"{label}: instance {t.instance} of {want!r}, but the container holds {len(same)}")
        kid = same[t.instance - 1]
        blk, kdef = kid[0], kid[2]
        ps = params_of(blk)
        hits = [q for q in ps if t.param.lower() in (q["id"].lower(), q["name"].lower())]
        if len(hits) != 1:
            hint = difflib.get_close_matches(t.param, [q["name"] for q in ps], n=1, cutoff=0.5)
            raise ValueError(f"{label}: {want} has no parameter {t.param!r}"
                             + (f" (did you mean {hint[0]!r}?)" if hint else "")
                             + f". Known: {', '.join(q['name'] for q in ps)}")
        q = hits[0]
        lo, hi = _position(t.min, f"{label} / min"), _position(t.max, f"{label} / max")
        # Write the value the macro implies, unless the sheet set the parameter itself.
        explicit = {k.lower() for k in kdef.params}
        if q["id"] == "Pwr" and kdef.enabled is not None:
            explicit.add("pwr")
        if t.enabled and combinator.fillable(q["value"], q["id"]) \
                and not explicit & {q["id"].lower(), q["name"].lower()}:
            blk = set_params(blk, {q["id"]: combinator.implied(lo, hi, macro, q["id"], q["value"])}, label)
        # Guitar Rig also stores the macro's range on the parameter (the first macro's, if several)
        if q["id"] not in kid[3]:
            blk = set_remote(blk, q["id"], lo, hi)
            kid[3].add(q["id"])
        kid[0] = blk
        return combinator.Target(component_id=comp_header(blk)[0], number=t.instance, param=q["id"],
                                 min=lo, max=hi, enabled=t.enabled)


def _position(raw, label: str) -> float:
    return float(parse_value(raw, "0.0", label))


def _macro_value(md: MacroDef, label: str) -> float:
    if md.type == "button":
        v = 1 if md.value is None else md.value
        return float(parse_value(v, "0", f"{label} / value"))
    return _position(0.5 if md.value is None else md.value, f"{label} / value")


def build(defn: PresetDef, lib: Library, when: datetime.datetime | None = None,
          deterministic: bool = True) -> bytes:
    """Build one preset and return the .ngrr bytes."""
    base = lib.base_preset()
    name = clean_name(defn.name)
    seed = None
    if deterministic:
        canon = json.dumps(defn.as_dict(), sort_keys=True, ensure_ascii=False, default=str)
        seed = hashlib.sha256(canon.encode() + hashlib.sha256(lib.base or b"").digest()).digest()
    ids = _Ids(seed)
    main = base.main

    # 1. rack components
    parts = _Parts(lib, ids)
    blocks, uuids = [], []
    for i, comp in enumerate(defn.components):
        blk, entry = parts.component(comp, f"{comp.type} (#{i + 1})")
        blocks.append(blk)
        uuids.append((comp_header(blk)[2], len(entry.params)))
    tags_needed, unknown_tags = parts.tags, parts.unknown_tags
    s, e = rack_section(main)
    rack_xml = ("<non-fix-components>\n" + "\n".join(blocks) + "\n    </non-fix-components>"
                if blocks else "<non-fix-components/>")
    main = main[:s] + rack_xml + main[e:]

    # 2. fixed components (Rack master, limiter, input gate ...)
    for fname, vals in defn.fixed.items():
        a, b = fixed_block(main, fname)
        main = main[:a] + set_params(main[a:b], vals, fname) + main[b:]

    # 3. host automation entries for the new components
    m = re.search(r'(<host-automationdb num-parameters=")(\d+)(">)(.*?)(\n    </host-automationdb>)', main, re.S)
    if not m:
        raise ValueError("host-automationdb section not found in base")
    used = [int(x) for x in re.findall(r'automation-number="(\d+)"', m.group(4))]
    nxt, extra = 16, ""
    for u, n in uuids:
        while nxt in used:
            nxt += 1
        extra += f'\n      <automatable-parameter automation-number="{nxt}" uuid="{u}"/>'
        used.append(nxt)
        nxt += max(n, 1)
    total = len(used)
    main = main[:m.start()] + m.group(1) + str(total) + m.group(3) + m.group(4) + extra + m.group(5) + main[m.end():]
    main = re.sub(r'<host-automationdb num-parameters="\d+"/>',
                  f'<host-automationdb num-parameters="{total}"/>', main)

    # 4. timestamp
    main = re.sub(r'time="[^"]*"', f'time="{gr_time(when or build_time())}"', main, count=1)

    # 5. header XML: name + edition tags
    header = base.header.replace(f"<name>{base.raw_name}</name>", f"<name>{xml_escape(name)}</name>", 1)
    tags = list(base.edition_tags())
    if unknown_tags and blocks:
        tags_needed.add("Guitar Rig 4 Pro")
    for t in sorted(tags_needed):
        if t not in tags:
            tags.append(t)
    header = re.sub(r"<components>.*?</components>",
                    "<components>" + "".join(f"\n      <component>{t}</component>" for t in tags)
                    + "\n    </components>", header, count=1, flags=re.S)

    for doc in (header, main):                # well-formedness check before writing
        ET.fromstring(doc.split("?>", 1)[1])

    # 6. container rebuild
    c = base.c
    (hs, he), (ms, me) = c.xml_spans()
    ns, ne = name_span(c, base.name)
    out = c.rebuild([(hs, he, header.encode("utf-8")),
                     (ms, me, main.encode("utf-8")),
                     (ns, ne, encode_name(name))])
    # fresh identity: every item carries a 16-byte id that is unique per preset
    fresh = Container(out)
    for o in fresh.items():
        fresh.data[o + 24:o + 40] = ids.take(16)
    out = bytes(fresh.data)
    Preset(out)                               # re-parse: proves every size field is consistent
    return out


def safe_filename(name: str) -> str:
    s = re.sub(r"[^\w .,()'\-]", "", name, flags=re.UNICODE).strip().strip(".")
    return (s or "preset") + ".ngrr"


def build_sheet(sheet: Sheet, lib: Library, only: list[str] | None = None,
                **kw) -> list[tuple[PresetDef, bytes]]:
    presets = sheet.presets
    if only:
        wanted = {n.lower() for n in only}
        presets = [p for p in presets if p.name.lower() in wanted]
        missing = wanted - {p.name.lower() for p in presets}
        if missing:
            raise ValueError(f"no preset named {', '.join(sorted(missing))}. "
                             f"Presets: {', '.join(p.name for p in sheet.presets)}")
    out = []
    for p in presets:
        try:
            out.append((p, build(p, lib, **kw)))
        except ValueError as ex:
            raise ValueError(f"preset {p.name!r}: {ex}") from None
    return out


def song_def(sheet: Sheet, name: str | None = None) -> tuple[PresetDef, list[str]]:
    """One preset holding every preset of the sheet, each in its own Container.

    The first part's container is switched on and the others off, so the whole song
    lives in one preset and a part is picked by switching containers in Guitar Rig.
    ``fixed`` values are kept where every part agrees; the rest is reported.
    """
    if not sheet.presets:
        raise ValueError("the sheet has no presets")
    warnings: list[str] = []
    parts = []
    for i, p in enumerate(sheet.presets):
        if any(is_container(c.type) for c in p.components):
            raise ValueError(f"preset {p.name!r} already uses a Container, and containers can't be "
                             "nested; build its parts separately")
        if not p.components:
            warnings.append(f"preset {p.name!r} has an empty rack; left out of the song preset")
            continue
        parts.append(ComponentDef(type="Container", name=p.name, enabled=not parts,
                                  components=copy.deepcopy(p.components)))
    fixed: dict[str, dict] = {}
    for mod in sorted({m for p in sheet.presets for m in p.fixed}):
        vals = [p.fixed.get(mod, {}) for p in sheet.presets]
        for k in sorted({k for v in vals for k in v}):
            seen = {json.dumps(v.get(k), default=str) for v in vals}
            if len(seen) == 1:
                fixed.setdefault(mod, {})[k] = vals[0][k]
            else:
                warnings.append(f"{mod} / {k} differs between parts; the song preset keeps the base value")
    title = sheet.title or sheet.presets[0].name
    return PresetDef(name=name or f"{title} (all parts)", components=parts, fixed=fixed,
                     description=f"Every part of {title}, one Container each."), warnings


def write_presets(results, out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for p, data in results:
        path = out_dir / safe_filename(p.name)
        path.write_bytes(data)
        paths.append(path)
    return paths
