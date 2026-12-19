"""Guitar Rig's Container component (``<component name="Container">``).

A Container groups components so they can be switched and tweaked as one unit.
Its XML, learned from Guitar Rig 7's factory presets, looks like this
(parameters abbreviated)::

    <component id="90000" name="Container" uuid="...">
      <component-gui><view component-template-bank="User" component-template-name="Solo" .../></component-gui>
      <component-audio version="2">
        <parameters ... num-parameters="17">       On/Off + 16 macro values (MC1..MC16)
      </component-audio>
      <combinator-audio num-macrocontrols="4"/>    macro slots shown: 4, 8 or 16
      <component-container content-visibility="1" num-components="2">
        <component-data component-id="37000">       one per nested component, in order,
          <component id="37000" ...>...</component>  holding an ordinary component block
        </component-data>
      </component-container>
      <modulationdb .../>                           modifier wiring inside the container
      <aelayer num-controller="16">                 the 16 macro slots
        <controltarget name="Fuzz" slot="0" togglemode="1" version="3">
          <controlparam component-id="37000" enable="1" max-value="1.000000"
                        min-value="0.000000" mode="0" target-name="Pwr" target-number="1"/>
        </controltarget>
        ...
      </aelayer>
      <combinator controllermode0="1" .../>         per slot: 0 = knob, 1 = button
    </component>

A macro target names a nested component by its numeric type id plus
``target-number``, the 1-based instance among nested components of that type,
and a parameter by its id. ``min-value``/``max-value`` are positions on the
parameter's normalized 0..1 scale; the target sits at ``min + macro * (max - min)``.
Nested components are not listed in the preset's host-automation table; only
the container is.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .xmlutil import (comp_header, nested_blocks, params_of, set_params, set_template,
                      xml_escape, xml_unescape)

SLOTS = 16
SHOWN = (4, 8, 16)
DEFAULT_MACRO = 0.5          # value Guitar Rig stores for an unassigned macro
EMPTY_MODULATION = '<modulationdb inner-version="4" num-connections="0" num-matrix-rows="0" version="2"/>'


def default_shown(n_slots: int) -> int:
    return next(s for s in SHOWN if s >= n_slots) if n_slots else SHOWN[0]


# -- reading -------------------------------------------------------------------

@dataclass
class Target:
    component_id: str
    number: int                 # 1-based instance among nested components with this id
    param: str                  # parameter id
    min: float = 0.0
    max: float = 1.0
    enabled: bool = True
    mode: str = "0"


@dataclass
class Macro:
    slot: int                   # 1..16
    name: str
    button: bool
    value: float
    targets: list[Target] = field(default_factory=list)
    togglemode: str = "1"
    version: str = "3"

    @property
    def default_name(self) -> bool:
        return self.name == f"Control {self.slot}"


@dataclass
class ContainerInfo:
    name: str                   # component-template-name ("" if none)
    bank: str
    collapsed: bool
    shown: int                  # num-macrocontrols
    macros: list[Macro]         # all 16 slots
    children: list[str]         # nested component blocks, in order
    connections: int            # modulationdb connections (modifier wiring)

    def child_index(self) -> dict[tuple[str, int], int]:
        """(component id, instance number) -> position in ``children``."""
        out, seen = {}, {}
        for i, blk in enumerate(self.children):
            cid = comp_header(blk)[0]
            seen[cid] = seen.get(cid, 0) + 1
            out[(cid, seen[cid])] = i
        return out


def _attrs(text: str) -> dict[str, str]:
    return dict(re.findall(r'([\w-]+)="([^"]*)"', text))


def _own(blk: str) -> str:
    """The container block with its nested component blocks cut out."""
    for a, b in reversed(nested_blocks(blk)):
        blk = blk[:a] + blk[b:]
    return blk


def read(blk: str) -> ContainerInfo:
    own = _own(blk)
    view = re.search(r'<view component-template-bank="([^"]*)" component-template-name="([^"]*)"', own)
    vis = re.search(r'content-visibility="(\d+)"', own)
    shown = re.search(r'num-macrocontrols="(\d+)"', own)
    conns = re.search(r'<modulationdb[^>]*num-connections="(\d+)"', own)
    comb = re.search(r"<combinator ([^>]*)/>", own)
    modes = _attrs(comb.group(1)) if comb else {}
    values = {p["id"]: float(p["value"]) for p in params_of(blk) if p["id"].startswith("MC")}
    macros = []
    for slot in range(SLOTS):
        macros.append(Macro(slot=slot + 1, name=f"Control {slot + 1}",
                            button=modes.get(f"controllermode{slot}") == "1",
                            value=values.get(f"MC{slot + 1}", DEFAULT_MACRO)))
    for m in re.finditer(r"<controltarget ([^>]*?)(/>|>(.*?)</controltarget>)", own, re.S):
        a = _attrs(m.group(1))
        mac = macros[int(a["slot"])]
        mac.name, mac.togglemode, mac.version = xml_unescape(a["name"]), a.get("togglemode", "1"), a.get("version", "3")
        for cp in re.findall(r"<controlparam ([^>]*)/>", m.group(3) or ""):
            c = _attrs(cp)
            mac.targets.append(Target(component_id=c["component-id"], number=int(c["target-number"]),
                                      param=xml_unescape(c["target-name"]),
                                      min=float(c["min-value"]), max=float(c["max-value"]),
                                      enabled=c.get("enable", "1") == "1", mode=c.get("mode", "0")))
    return ContainerInfo(
        name=xml_unescape(view.group(2)) if view else "", bank=view.group(1) if view else "",
        collapsed=bool(vis) and vis.group(1) == "0", shown=int(shown.group(1)) if shown else 4,
        macros=macros, children=[blk[a:b] for a, b in nested_blocks(blk)],
        connections=int(conns.group(1)) if conns else 0)


# -- macro arithmetic ----------------------------------------------------------

def fillable(stored: str, param_id: str) -> bool:
    """Can ngrr compute a macro target's value? Yes for On/Off and for 0..1 knobs.

    Other parameters (selectors, or knobs stored in their own units such as dB)
    map the macro onto a range ngrr doesn't know, so they are left as written.
    """
    if param_id == "Pwr":
        return True
    if "." not in stored:
        return False
    try:
        return 0.0 <= float(stored) <= 1.0
    except ValueError:
        return False


def implied(t_min: float, t_max: float, macro: float, param_id: str, stored: str) -> str:
    """XML value a fillable target takes when its macro sits at ``macro``."""
    v = t_min + macro * (t_max - t_min)
    if param_id == "Pwr" or "." not in stored:
        return "1" if v >= 0.5 else "0"
    return f"{min(max(v, 0.0), 1.0):.6f}"


# -- building ------------------------------------------------------------------

def indent(blk: str, by: int) -> str:
    pad = " " * by
    return "\n".join(pad + line if line else line for line in blk.split("\n"))


def skeleton(xml: str) -> str:
    """A container block emptied of everything a preset put in it.

    Nested components, macro assignments and names, modifier wiring, the loaded
    setup name and macro values are all reset, so neither ``learn`` nor ``build``
    carries content from the preset the definition was learned from.
    """
    m = re.search(r"\n([ \t]*)<component-container [^>]*?(/>|>.*?</component-container>)", xml, re.S)
    if not m:
        raise ValueError("Container definition has no <component-container> section")
    pad = m.group(1)
    xml = (xml[:m.start()] + f'\n{pad}<component-container content-visibility="1" num-components="0">\n'
           f'{pad}</component-container>' + xml[m.end():])
    xml = re.sub(r"<modulationdb[^>]*?(/>|>.*?</modulationdb>)", EMPTY_MODULATION, xml, count=1, flags=re.S)
    xml = re.sub(r"<aelayer[^>]*?(/>|>.*?</aelayer>)", lambda _m: _aelayer([], pad), xml, count=1, flags=re.S)
    xml = re.sub(r"<combinator [^>]*/>", _combinator([]), xml, count=1)
    xml = re.sub(r'num-macrocontrols="\d+"', 'num-macrocontrols="4"', xml, count=1)
    xml = set_template(xml, "", "")
    xml = set_params(xml, {f"MC{i}": DEFAULT_MACRO for i in range(1, SLOTS + 1)} | {"Pwr": 1},
                     "Container")
    return xml


def _aelayer(macros: list[Macro], pad: str) -> str:
    by_slot = {m.slot: m for m in macros}
    lines = [f'<aelayer num-controller="{SLOTS}">']
    for slot in range(1, SLOTS + 1):
        m = by_slot.get(slot)
        name = xml_escape(m.name) if m else f"Control {slot}"
        head = f'{pad}  <controltarget name="{name}" slot="{slot - 1}" togglemode="1" version="3"'
        if not m or not m.targets:
            lines.append(head + "/>")
            continue
        lines.append(head + ">")
        for t in m.targets:
            lines.append(f'{pad}    <controlparam component-id="{t.component_id}" enable="{int(t.enabled)}" '
                         f'max-value="{t.max:.6f}" min-value="{t.min:.6f}" mode="0" '
                         f'target-name="{xml_escape(t.param)}" target-number="{t.number}"/>')
        lines.append(f"{pad}  </controltarget>")
    lines.append(f"{pad}</aelayer>")
    return "\n".join(lines)


def _combinator(macros: list[Macro]) -> str:
    buttons = {m.slot for m in macros if m.button}
    attrs = sorted(f"controllermode{i}" for i in range(SLOTS))      # Guitar Rig writes them sorted as text
    return "<combinator " + " ".join(f'{a}="{int(int(a[14:]) + 1 in buttons)}"' for a in attrs) + "/>"


def render(skel: str, children: list[str], macros: list[Macro], name: str = "",
           collapsed: bool = False, shown: int | None = None) -> str:
    """Fill a :func:`skeleton` with nested component blocks (each at rack indent) and macros."""
    m = re.search(r'\n([ \t]*)<component-container content-visibility="1" num-components="0">\n'
                  r'[ \t]*</component-container>', skel)
    if not m:
        raise ValueError("not a container skeleton")
    pad = m.group(1)
    body = [f'\n{pad}<component-container content-visibility="{0 if collapsed else 1}" '
            f'num-components="{len(children)}">']
    for blk in children:
        cid = comp_header(blk)[0]
        body.append(f'{pad}  <component-data component-id="{cid}">')
        body.append(indent(blk.strip("\n"), len(pad) - 2))
        body.append(f"{pad}  </component-data>")
    body.append(f"{pad}</component-container>")
    out = skel[:m.start()] + "\n".join(body) + skel[m.end():]
    out = re.sub(r"<aelayer[^>]*?(/>|>.*?</aelayer>)", lambda _m: _aelayer(macros, pad), out, count=1, flags=re.S)
    out = re.sub(r"<combinator [^>]*/>", _combinator(macros), out, count=1)
    used = max((mc.slot for mc in macros), default=0)
    out = re.sub(r'num-macrocontrols="\d+"', f'num-macrocontrols="{shown or default_shown(used)}"', out, count=1)
    if name:
        out = set_template(out, "User", name)
    vals = {f"MC{mc.slot}": mc.value for mc in macros}
    return set_params(out, vals, "Container") if vals else out

