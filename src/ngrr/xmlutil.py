"""Text-level helpers for Guitar Rig's preset XML.

Everything here works on the raw XML text (not a parsed tree) so that
Guitar Rig's exact formatting is preserved byte for byte.
"""
from __future__ import annotations

import difflib
import re

from .values import parse_value

TAG = re.compile(r"<component[ >]|</component>")
PARAM = re.compile(r'<parameter id="([^"]*)" name="([^"]*)" value="([^"]*)"')
VIEW = re.compile(r'(<view component-template-bank=")([^"]*)(" component-template-name=")([^"]*)(")')
HEADER = re.compile(r'<component id="(\d+)" name="([^"]*)" uuid="([^"]*)"')


def component_blocks(xml: str, start: int, end: int) -> list[tuple[int, int]]:
    """Top-level ``<component>...</component>`` blocks between start and end."""
    blocks, depth, open_at = [], 0, 0
    for m in TAG.finditer(xml, start, end):
        if m.group().startswith("</"):
            depth -= 1
            if depth == 0:
                line_start = xml.rfind("\n", 0, open_at) + 1
                blocks.append((line_start, m.end()))
        else:
            if depth == 0:
                open_at = m.start()
            depth += 1
    return blocks


def rack_section(xml: str) -> tuple[int, int]:
    """(start, end) of the whole ``<non-fix-components>`` element."""
    m = re.search(r"<non-fix-components/>|<non-fix-components>.*?\n    </non-fix-components>", xml, re.S)
    if not m:
        raise ValueError("no <non-fix-components> section found")
    return m.start(), m.end()


def fixed_names(xml: str) -> list[str]:
    return re.findall(r'<fix-component id="\d+" name="([^"]*)">', xml)


def fixed_block(xml: str, name: str) -> tuple[int, int]:
    m = re.search(r'<fix-component id="\d+" name="%s">.*?</fix-component>' % re.escape(name), xml, re.S)
    if not m:
        known = fixed_names(xml)
        hint = difflib.get_close_matches(name, known, n=1)
        raise ValueError(f"fixed component {name!r} not found"
                         + (f" (did you mean {hint[0]!r}?)" if hint else "")
                         + f". Known: {', '.join(known)}")
    return m.start(), m.end()


def nested_blocks(block: str) -> list[tuple[int, int]]:
    """Sub-components inside a component block (e.g. inside a container)."""
    first = TAG.search(block)
    return component_blocks(block, first.end(), len(block)) if first else []


def params_of(block: str) -> list[dict]:
    """Top-level parameters of a component block (skips nested components)."""
    inner = block
    for s, e in reversed(nested_blocks(block)):
        inner = inner[:s] + inner[e:]
    return [{"id": i, "name": n, "value": v} for i, n, v in PARAM.findall(inner)]


def comp_header(block: str) -> tuple[str, str, str]:
    """(numeric id, name, uuid) of a component block. The name is XML-unescaped."""
    m = HEADER.search(block)
    if not m:
        raise ValueError("component block without a header")
    return m.group(1), xml_unescape(m.group(2)), m.group(3)


def set_params(block: str, values: dict, label: str) -> str:
    """Set parameters (matched by name or id, case-insensitive) in one block."""
    nested = nested_blocks(block)
    for key, raw in values.items():
        hits = [m for m in PARAM.finditer(block)
                if key.lower() in (m.group(1).lower(), m.group(2).lower())
                and not any(s <= m.start() < e for s, e in nested)]
        if len(hits) != 1:
            known = [p["name"] for p in params_of(block)]
            hint = difflib.get_close_matches(key, known, n=1, cutoff=0.5)
            what = "not found" if not hits else "is ambiguous"
            raise ValueError(f"{label}: parameter {key!r} {what}"
                             + (f" (did you mean {hint[0]!r}?)" if hint else "")
                             + f". Known: {', '.join(known)}")
        m = hits[0]
        new = parse_value(raw, m.group(3), f"{label} / {m.group(2)}")
        block = block[:m.start(3)] + new + block[m.end(3):]
    return block


def template_name(block: str) -> str | None:
    m = VIEW.search(block)
    return m.group(4) if m else None


def set_template(block: str, bank: str, name: str) -> str:
    return VIEW.sub(lambda m: m.group(1) + xml_escape(bank) + m.group(3) + xml_escape(name) + m.group(5),
                    block, count=1)


def xml_escape(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def xml_unescape(s: str) -> str:
    return (s.replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"')
             .replace("&apos;", "'").replace("&amp;", "&"))
