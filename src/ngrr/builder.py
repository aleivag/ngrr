"""Building .ngrr presets from definitions."""
from __future__ import annotations

import base64
import datetime
import hashlib
import json
import os
import re
import struct
import xml.etree.ElementTree as ET
from pathlib import Path

from .container import Container, encode_name, name_span
from .library import Library
from .preset import Preset
from .sheet import PresetDef, Sheet
from .xmlutil import (comp_header, fixed_block, rack_section, set_params, set_template,
                      template_name, xml_escape)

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
    blocks, uuids, tags_needed, unknown_tags = [], [], set(), False
    for i, comp in enumerate(defn.components):
        label = f"{comp.type} (#{i + 1})"
        entry = lib.get(comp.type)
        if entry.routing:
            raise ValueError(f"{label}: split racks and containers can't be built from a sheet yet")
        blk = entry.xml
        _cid, _n, old_uuid = comp_header(blk)
        u = ids.uuid()
        blk = blk.replace(f'uuid="{old_uuid}"', f'uuid="{u}"', 1)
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
        blk = set_params(blk, vals, label)
        blocks.append(blk)
        uuids.append((u, len(entry.params)))
        if entry.edition_tags:
            tags_needed.update(entry.edition_tags)
        else:
            unknown_tags = True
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


def write_presets(results, out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for p, data in results:
        path = out_dir / safe_filename(p.name)
        path.write_bytes(data)
        paths.append(path)
    return paths
