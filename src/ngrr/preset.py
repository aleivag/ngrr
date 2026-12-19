"""Reading .ngrr presets."""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

from .container import Container, name_span
from .values import to_python
from .xmlutil import (comp_header, component_blocks, fixed_block, fixed_names, nested_blocks,
                      params_of, rack_section, template_name, xml_unescape)


@dataclass
class RackUnit:
    """One component as found in a preset."""
    type: str
    enabled: bool | None
    template: str | None
    params: dict[str, int | float]          # every top-level parameter except On/Off
    nested: list[str] = field(default_factory=list)
    block: str = field(default="", repr=False)       # the component's XML, for export

    @classmethod
    def from_block(cls, blk: str) -> "RackUnit":
        _id, name, _u = comp_header(blk)
        ps = params_of(blk)
        pwr = next((p for p in ps if p["id"] == "Pwr"), None)
        tpl = template_name(blk)
        return cls(type=name,
                   enabled=(pwr["value"] == "1") if pwr else None,
                   template=tpl if tpl and tpl != "INIT" else None,
                   params={p["name"]: to_python(p["value"]) for p in ps if p["id"] != "Pwr"},
                   nested=[comp_header(blk[a:b])[1] for a, b in nested_blocks(blk)],
                   block=blk)

    def children(self) -> list["RackUnit"]:
        return [RackUnit.from_block(self.block[a:b]) for a, b in nested_blocks(self.block)]


class Preset:
    def __init__(self, data: bytes):
        self.data = bytes(data)
        self.c = Container(data)
        spans = self.c.xml_spans()
        if len(spans) != 2:
            raise ValueError(f"expected 2 XML documents, found {len(spans)}")
        self.header, self.main = self.c.xml_texts()
        m = re.search(r"<name>(.*?)</name>", self.header, re.S)
        if not m:
            raise ValueError("preset header has no <name>")
        self.raw_name = m.group(1)
        self.name = xml_unescape(self.raw_name)

    @classmethod
    def load(cls, path) -> "Preset":
        return cls(Path(path).read_bytes())

    def rack(self) -> list[str]:
        s, e = rack_section(self.main)
        return [self.main[a:b] for a, b in component_blocks(self.main, s, e)]

    def edition_tags(self) -> list[str]:
        return re.findall(r"<component>(.*?)</component>", self.header)

    def units(self) -> list[RackUnit]:
        return [RackUnit.from_block(blk) for blk in self.rack()]

    def fixed(self, name: str = "Rack") -> dict[str, int | float]:
        s, e = fixed_block(self.main, name)
        return {p["name"]: to_python(p["value"]) for p in params_of(self.main[s:e])}

    def fixed_names(self) -> list[str]:
        return fixed_names(self.main)

    def verify(self) -> None:
        """Raise if the XML is not well formed or the binary name copy is missing."""
        for doc in (self.header, self.main):
            ET.fromstring(doc.split("?>", 1)[1])
        name_span(self.c, self.name)
