#!/usr/bin/env python3
"""
ngrr.py - read, learn from, and build Guitar Rig 7 presets (.ngrr).

A .ngrr file is a Native Instruments container (nested "hsin" items and
"DSIN" data frames, each storing its own byte size) that wraps two XML
documents plus a UTF-16 copy of the preset name.  This tool edits the XML
and the name, then recomputes every size field that encloses an edit.

It can only build components it has *seen*: each component type has its
own numeric id and parameter ids, so they are learned from real presets
into a library file (ngrr_library.json).

Commands
  learn  FILE.ngrr ...            add components (and a base preset) to the library
  components [--markdown]         list known components and their parameters
  info   FILE.ngrr                print a preset as a definition (JSON)
  build  DEF.json [-o OUT.ngrr]   build a preset from a definition
  check  FILE.ngrr                verify the container structure and XML

Definition format (JSON)
  {
    "name": "My preset",
    "fixed": { "Rack": { "Limiter On/Off": 1 } },          # optional
    "components": [
      { "type": "Tube Compressor", "enabled": true,
        "params": { "Ratio": 0.5, "Output": "55%" } },
      { "type": "Matched Cabinet Pro", "template": "Hot Solo+" },
      ...
    ]
  }
  Values are knob positions 0..1 (or "NN%" strings, or true/false).
  Switches and selectors (stored as whole numbers) take integers.
  Parameters you leave out keep the value from the preset the component
  was learned from (not necessarily the factory default).
  "template" loads a known factory setup of that component (e.g. the
  Matched Cabinet Pro setup for a given amp); "params" are applied on top.

Only the Python standard library is used.  Python 3.8+.
"""
import argparse, base64, datetime, json, os, re, struct, sys
import xml.etree.ElementTree as ET

DEFAULT_LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ngrr_library.json")

# --------------------------------------------------------------------------
# Container layer
# --------------------------------------------------------------------------

class Container:
    """Parses the nested size fields so edits can be applied safely."""

    def __init__(self, data: bytes):
        self.data = bytearray(data)
        self.fields = []          # (offset, fmt, span_start, span_end)
        self._parse_item(0)
        self._find_blobs()
        if self.fields[0][3] != len(self.data):
            raise ValueError("root item size does not match file size")

    # -- low level readers
    def u32(self, o): return struct.unpack_from("<I", self.data, o)[0]
    def u64(self, o): return struct.unpack_from("<Q", self.data, o)[0]

    def _parse_item(self, o):
        size = self.u64(o)
        if self.data[o + 12:o + 16] != b"hsin":
            raise ValueError(f"expected item marker at 0x{o:x}")
        self.fields.append((o, "<Q", o, o + size))
        fsize = self._parse_frame(o + 40)
        c = o + 40 + fsize
        _ver, count = self.u32(c), self.u32(c + 4)
        c += 8
        for _ in range(count):
            c += 12                      # u32 unknown, 4cc domain, u32 id
            c += self._parse_item(c)
        if c != o + size:
            raise ValueError(f"item at 0x{o:x}: children end 0x{c:x}, size says 0x{o+size:x}")
        return size

    def _parse_frame(self, f):
        size = self.u64(f)
        if self.data[f + 8:f + 12] != b"DSIN":
            raise ValueError(f"expected data frame at 0x{f:x}")
        self.fields.append((f, "<Q", f, f + size))
        if self.u32(f + 12) != 1:        # id 1 terminates the base-class chain
            self._parse_frame(f + 20)
        return size

    def _find_blobs(self):
        p = 0
        while True:
            p = self.data.find(b" LMX", p)
            if p < 0:
                break
            blen, xlen = self.u64(p - 8), self.u32(p + 8)
            if blen == xlen + 12 and self.data[p + 12:p + 17] == b"<?xml":
                self.fields.append((p - 8, "<Q", p, p + blen))
                self.fields.append((p + 8, "<I", p + 12, p + 12 + xlen))
            p += 4

    # -- XML access
    def xml_spans(self):
        return sorted((s, e) for (o, fmt, s, e) in self.fields if fmt == "<I")

    def xml_texts(self):
        return [self.data[s:e].decode("utf-8") for s, e in self.xml_spans()]

    # -- rewrite
    def rebuild(self, edits):
        """edits: list of (start, end, new_bytes). Returns new file bytes."""
        edits = sorted(edits)
        for a, b in zip(edits, edits[1:]):
            if a[1] > b[0]:
                raise ValueError("overlapping edits")
        out = bytearray(self.data)
        # size fields: add deltas of every edit they fully enclose
        for (o, fmt, s, e) in self.fields:
            delta = sum(len(n) - (b - a) for a, b, n in edits if s <= a and b <= e)
            if delta:
                for a, b, n in edits:
                    if a <= o < b:
                        raise ValueError("size field inside an edited region")
                struct.pack_into(fmt, out, o, struct.unpack_from(fmt, out, o)[0] + delta)
        for a, b, n in reversed(edits):
            out[a:b] = n
        return bytes(out)


def name_span(c: Container, name: str):
    """Locate the UTF-16 copy of the preset name (u32 char count + text)."""
    pat = struct.pack("<I", len(name)) + name.encode("utf-16-le")
    hits = [m.start() for m in re.finditer(re.escape(pat), bytes(c.data))]
    if len(hits) != 1:
        raise ValueError(f"found {len(hits)} binary copies of the name {name!r}, expected 1")
    return hits[0], hits[0] + len(pat)

# --------------------------------------------------------------------------
# XML helpers (text based, to keep Guitar Rig's exact formatting)
# --------------------------------------------------------------------------

TAG = re.compile(r"<component[ >]|</component>")

def component_blocks(xml: str, start: int, end: int):
    """Top-level <component>...</component> blocks between start and end."""
    blocks, depth, open_at = [], 0, None
    for m in TAG.finditer(xml, start, end):
        if m.group().startswith("</"):
            depth -= 1
            if depth == 0:
                stop = m.end()
                line_start = xml.rfind("\n", 0, open_at) + 1
                blocks.append((line_start, stop))
        else:
            if depth == 0:
                open_at = m.start()
            depth += 1
    return blocks

def rack_section(xml: str):
    """(start, end) of the whole <non-fix-components .../> element."""
    m = re.search(r"<non-fix-components/>|<non-fix-components>.*?\n    </non-fix-components>", xml, re.S)
    if not m:
        raise ValueError("no <non-fix-components> section found")
    return m.start(), m.end()

def fixed_block(xml: str, name: str):
    m = re.search(r'<fix-component id="\d+" name="%s">.*?</fix-component>' % re.escape(name), xml, re.S)
    if not m:
        raise ValueError(f"fixed component {name!r} not found")
    return m.start(), m.end()

PARAM = re.compile(r'<parameter id="([^"]*)" name="([^"]*)" value="([^"]*)"')

def nested_blocks(block: str):
    """Sub-components inside a component block (e.g. inside a container)."""
    first = TAG.search(block)
    return component_blocks(block, first.end(), len(block)) if first else []

def params_of(block: str):
    """Top-level parameters of a component block (skips nested components)."""
    inner = block
    for s, e in reversed(nested_blocks(block)):
        inner = inner[:s] + inner[e:]
    return [{"id": i, "name": n, "value": v} for i, n, v in PARAM.findall(inner)]

def comp_header(block: str):
    m = re.search(r'<component id="(\d+)" name="([^"]*)" uuid="([^"]*)"', block)
    return m.group(1), m.group(2), m.group(3)

def parse_value(raw, old: str, label: str):
    if isinstance(raw, bool):
        raw = int(raw)
    if isinstance(raw, str):
        s = raw.strip()
        raw = float(s[:-1]) / 100.0 if s.endswith("%") else float(s)
    if "." not in old:                         # switch / selector
        if abs(raw - round(raw)) > 1e-9:
            raise ValueError(f"{label}: expects a whole number, got {raw}")
        return str(int(round(raw)))
    if not 0.0 <= raw <= 1.0:
        raise ValueError(f"{label}: knob positions run 0..1 (or 0-100%), got {raw}")
    return f"{raw:.6f}"

def set_params(block: str, values: dict, label: str):
    """Set parameters (matched by name or id, case-insensitive) in one block."""
    nested = nested_blocks(block)
    for key, raw in values.items():
        hits = [m for m in PARAM.finditer(block)
                if key.lower() in (m.group(1).lower(), m.group(2).lower())
                and not any(s <= m.start() < e for s, e in nested)]
        if len(hits) != 1:
            known = ", ".join(p["name"] for p in params_of(block))
            raise ValueError(f"{label}: parameter {key!r} "
                             f"{'not found' if not hits else 'is ambiguous'}. Known: {known}")
        m = hits[0]
        new = parse_value(raw, m.group(3), f"{label} / {m.group(2)}")
        block = block[:m.start(3)] + new + block[m.end(3):]
    return block

VIEW = re.compile(r'(<view component-template-bank=")([^"]*)(" component-template-name=")([^"]*)(")')

def template_name(block: str):
    m = VIEW.search(block)
    return m.group(4) if m else None

def set_template(block: str, bank: str, name: str):
    return VIEW.sub(lambda m: m.group(1) + xml_escape(bank) + m.group(3) + xml_escape(name) + m.group(5), block, count=1)

def new_uuid():
    return base64.b64encode(os.urandom(16)).decode()

def gr_time():
    return datetime.datetime.now().strftime("%a %b %d %H:%M:%S %Y")

def xml_escape(s: str):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")

# --------------------------------------------------------------------------
# Preset model
# --------------------------------------------------------------------------

class Preset:
    def __init__(self, data: bytes):
        self.c = Container(data)
        spans = self.c.xml_spans()
        if len(spans) != 2:
            raise ValueError(f"expected 2 XML documents, found {len(spans)}")
        self.header, self.main = self.c.xml_texts()
        self.name = re.search(r"<name>(.*?)</name>", self.header, re.S).group(1)

    @classmethod
    def load(cls, path):
        with open(path, "rb") as fh:
            return cls(fh.read())

    def rack(self):
        s, e = rack_section(self.main)
        return [self.main[a:b] for a, b in component_blocks(self.main, s, e)]

    def edition_tags(self):
        return re.findall(r"<component>(.*?)</component>", self.header)

    def to_definition(self):
        comps = []
        for blk in self.rack():
            _id, name, _u = comp_header(blk)
            ps = params_of(blk)
            entry = {"type": name}
            tpl = template_name(blk)
            if tpl and tpl != "INIT":
                entry["template"] = tpl
            pwr = next((p for p in ps if p["id"] == "Pwr"), None)
            if pwr:
                entry["enabled"] = pwr["value"] == "1"
            entry["params"] = {p["name"]: (float(p["value"]) if "." in p["value"] else int(p["value"]))
                               for p in ps if p["id"] != "Pwr"}
            if nested_blocks(blk):
                entry["note"] = "contains nested components (not editable via definition)"
            comps.append(entry)
        s, e = fixed_block(self.main, "Rack")
        rk = {p["name"]: (float(p["value"]) if "." in p["value"] else int(p["value"]))
              for p in params_of(self.main[s:e])}
        return {"name": self.name, "fixed": {"Rack": rk}, "components": comps}

# --------------------------------------------------------------------------
# Library
# --------------------------------------------------------------------------

def load_library(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    return {"format": 1, "base": None, "components": {}}

def save_library(lib, path):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(lib, fh, indent=1, ensure_ascii=False)

def cmd_learn(args):
    lib = load_library(args.library)
    for path in args.files:
        p = Preset.load(path)
        src = os.path.basename(path)
        rack = p.rack()
        tags = p.edition_tags()
        if not rack and (lib["base"] is None or args.replace_base):
            with open(path, "rb") as fh:
                lib["base"] = {"source": src, "data_b64": base64.b64encode(fh.read()).decode()}
            print(f"[base] {src}: empty preset stored as the build base")
        for blk in rack:
            cid, name, _ = comp_header(blk)
            tpl = template_name(blk)
            if tpl and tpl != "INIT":
                entry = lib["components"].get(name)
                var = {p["name"]: p["value"] for p in params_of(blk) if p["id"] != "Pwr"}
                if entry is not None:
                    entry.setdefault("variants", {})
                    if tpl not in entry["variants"]:
                        entry["variants"][tpl] = var
                        print(f"  + {name}: setup '{tpl}' from {src}")
            if name in lib["components"] and not args.replace:
                print(f"  = {name} (already known, kept)")
                continue
            lib["components"][name] = {
                "id": cid, "source": src, "xml": blk,
                "edition_tags": tags if len(rack) == 1 else None,
                "params": params_of(blk),
                "nested": bool(nested_blocks(blk)),
                "variants": ({tpl: {p["name"]: p["value"] for p in params_of(blk) if p["id"] != "Pwr"}}
                             if tpl and tpl != "INIT" else {}),
            }
            print(f"  + {name} (id {cid}, {len(params_of(blk))} parameters) from {src}")
    if lib["base"] is None:
        print("note: no empty preset learned yet; 'build' needs one (save an empty rack and learn it)")
    save_library(lib, args.library)
    print(f"library: {len(lib['components'])} components -> {args.library}")

def cmd_components(args):
    lib = load_library(args.library)
    comps = lib["components"]
    if args.markdown:
        print("# Guitar Rig components available to ngrr.py\n")
        print("Values are knob positions from 0 to 1 (0.5 = 12 o'clock) unless the default is a "
              "whole number, which means a switch or selector (0, 1, 2 ...).\n")
    for name in sorted(comps):
        c = comps[name]
        variants = sorted(c.get("variants") or {})
        if args.markdown:
            print(f"## {name}\n")
            if variants:
                print("Known setups (use `\"template\": \"<name>\"`): " + ", ".join(variants) + "\n")
            print("| Parameter | Example value |\n|---|---|")
            for p in c["params"]:
                kind = " (switch/selector)" if "." not in p["value"] else ""
                print(f"| {p['name']}{kind} | {p['value']} |")
            print()
        else:
            print(f"{name}  [id {c['id']}]")
            print("    " + ", ".join(p["name"] for p in c["params"]))
            if variants:
                print("    setups: " + ", ".join(variants))

def cmd_info(args):
    print(json.dumps(Preset.load(args.file).to_definition(), indent=2, ensure_ascii=False))

# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------

def build(defn: dict, lib: dict) -> bytes:
    if not lib.get("base"):
        raise ValueError("library has no base preset; run: ngrr.py learn <empty preset>.ngrr")
    base = Preset(base64.b64decode(lib["base"]["data_b64"]))
    name = defn.get("name", "").strip()
    if not name:
        raise ValueError("definition needs a non-empty \"name\"")
    if "<" in name or "&" in name:
        name = name.replace("&", "and").replace("<", "")

    main = base.main
    # 1. rack components
    blocks, uuids, tags_needed, unknown_tags = [], [], set(), False
    for i, comp in enumerate(defn.get("components", [])):
        t = comp.get("type")
        if t not in lib["components"]:
            raise ValueError(f"component #{i+1} {t!r} is not in the library. Known: "
                             + ", ".join(sorted(lib["components"])))
        entry = lib["components"][t]
        blk = entry["xml"]
        _cid, _n, old_uuid = comp_header(blk)
        u = new_uuid()
        blk = blk.replace(f'uuid="{old_uuid}"', f'uuid="{u}"', 1)
        vals = {}
        if comp.get("template"):
            variants = entry.get("variants") or {}
            tpl = comp["template"]
            if tpl not in variants:
                raise ValueError(f"{t} (#{i+1}): setup {tpl!r} not known. Known: "
                                 + (", ".join(sorted(variants)) or "none yet"))
            vals.update(variants[tpl])
            blk = set_template(blk, "Factory", tpl)
        elif template_name(blk) not in (None, "", "INIT"):
            blk = set_template(blk, "Factory", "INIT")   # don't claim a setup we didn't load
        vals.update(comp.get("params", {}))
        if "enabled" in comp:
            vals["Pwr"] = 1 if comp["enabled"] else 0
        blk = set_params(blk, vals, f"{t} (#{i+1})")
        blocks.append(blk)
        uuids.append((u, len(entry["params"])))
        if entry.get("edition_tags"):
            tags_needed.update(entry["edition_tags"])
        else:
            unknown_tags = True
    s, e = rack_section(main)
    rack_xml = ("<non-fix-components>\n" + "\n".join(blocks) + "\n    </non-fix-components>"
                if blocks else "<non-fix-components/>")
    main = main[:s] + rack_xml + main[e:]

    # 2. fixed components (Rack master, limiter, Audio In gate ...)
    for fname, vals in (defn.get("fixed") or {}).items():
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
    main = re.sub(r'time="[^"]*"', f'time="{gr_time()}"', main, count=1)

    # 5. header XML: name + edition tags
    header = base.header.replace(f"<name>{base.name}</name>", f"<name>{xml_escape(name)}</name>", 1)
    tags = list(base.edition_tags())
    if unknown_tags and blocks:
        tags_needed.add("Guitar Rig 4 Pro")
    for t in sorted(tags_needed):
        if t not in tags:
            tags.append(t)
    header = re.sub(r"<components>.*?</components>",
                    "<components>" + "".join(f"\n      <component>{t}</component>" for t in tags) + "\n    </components>",
                    header, count=1, flags=re.S)

    # well-formedness check before writing
    for doc in (header, main):
        ET.fromstring(doc.split("?>", 1)[1])

    # 6. container rebuild
    c = base.c
    (hs, he), (ms, me) = c.xml_spans()
    ns, ne = name_span(c, base.name)
    edits = [(hs, he, header.encode("utf-8")),
             (ms, me, main.encode("utf-8")),
             (ns, ne, struct.pack("<I", len(name)) + name.encode("utf-16-le"))]
    out = c.rebuild(edits)
    # fresh identity: every item carries a 16-byte id that is unique per preset
    fresh = Container(out)
    for (o, fmt, s, e) in fresh.fields:
        if fmt == "<Q" and fresh.data[o + 12:o + 16] == b"hsin":
            fresh.data[o + 24:o + 40] = os.urandom(16)
    out = bytes(fresh.data)
    Preset(out)                      # re-parse: proves every size field is consistent
    return out

def safe_filename(name):
    s = re.sub(r"[^\w .\-]", "", name, flags=re.UNICODE).strip()
    return (s or "preset") + ".ngrr"

def cmd_build(args):
    lib = load_library(args.library)
    with open(args.definition, encoding="utf-8") as fh:
        defn = json.load(fh)
    out = build(defn, lib)
    path = args.output or os.path.join(os.path.dirname(os.path.abspath(args.definition)),
                                       safe_filename(defn["name"]))
    with open(path, "wb") as fh:
        fh.write(out)
    print(f"wrote {path} ({len(out)} bytes, {len(defn.get('components', []))} components)")

def cmd_check(args):
    p = Preset.load(args.file)
    for doc in (p.header, p.main):
        ET.fromstring(doc.split("?>", 1)[1])
    name_span(p.c, p.name)
    print(f"OK: {args.file}")
    print(f"  name: {p.name}")
    print(f"  size fields: {len(p.c.fields)} consistent")
    print(f"  rack: " + (" -> ".join(comp_header(b)[1] for b in p.rack()) or "(empty)"))

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--library", default=DEFAULT_LIB, help="library file (default: next to this script)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("learn"); p.add_argument("files", nargs="+")
    p.add_argument("--replace", action="store_true", help="overwrite components already known")
    p.add_argument("--replace-base", action="store_true", help="overwrite the stored empty base")
    p.set_defaults(fn=cmd_learn)
    p = sub.add_parser("components"); p.add_argument("--markdown", action="store_true"); p.set_defaults(fn=cmd_components)
    p = sub.add_parser("info"); p.add_argument("file"); p.set_defaults(fn=cmd_info)
    p = sub.add_parser("build"); p.add_argument("definition"); p.add_argument("-o", "--output"); p.set_defaults(fn=cmd_build)
    p = sub.add_parser("check"); p.add_argument("file"); p.set_defaults(fn=cmd_check)
    args = ap.parse_args(argv)
    try:
        args.fn(args)
    except (ValueError, KeyError, OSError) as ex:
        sys.exit(f"error: {ex}")

if __name__ == "__main__":
    main()
