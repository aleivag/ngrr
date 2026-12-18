"""A small TOML writer (the standard library only ships a reader, ``tomllib``)."""
from __future__ import annotations

import math
import re

_BARE = re.compile(r"^[A-Za-z0-9_-]+$")


def key(k: str) -> str:
    return k if _BARE.match(k) else basic_string(k)


def basic_string(s: str) -> str:
    out = []
    for ch in s:
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\t":
            out.append("\\t")
        elif ord(ch) < 0x20 or ord(ch) == 0x7F:
            out.append(f"\\u{ord(ch):04x}")
        else:
            out.append(ch)
    return '"' + "".join(out) + '"'


def multiline_string(s: str) -> str:
    """A multi-line string; literal ('''...''') when possible so text stays readable."""
    if "'''" not in s and not re.search(r"[\x00-\x08\x0b-\x1f\x7f]", s.replace("\r\n", "\n")):
        return "'''\n" + s + "'''"
    esc = s.replace("\\", "\\\\").replace('"""', '""\\"')
    return '"""\n' + esc + '"""'


def number(v: float) -> str:
    if math.isnan(v) or math.isinf(v):
        raise ValueError("TOML can't hold NaN/inf here")
    r = repr(float(v))
    return r if ("." in r or "e" in r) else r + ".0"


def value(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return number(v)
    if isinstance(v, str):
        return multiline_string(v if v.endswith("\n") else v + "\n") if "\n" in v.strip("\n") else basic_string(v)
    if isinstance(v, (list, tuple)):
        return "[" + ", ".join(value(x) for x in v) + "]"
    if isinstance(v, dict):
        return inline_table(v)
    raise TypeError(f"can't write {type(v).__name__} to TOML")


def inline_table(d: dict) -> str:
    if not d:
        return "{}"
    return "{ " + ", ".join(f"{key(k)} = {value(v)}" for k, v in d.items()) + " }"


def dumps(doc: dict) -> str:
    """Generic writer: scalars first, then tables, then arrays of tables."""
    lines: list[str] = []
    _table(doc, [], lines, header=False)
    return "\n".join(lines).strip("\n") + "\n"


def _is_aot(v) -> bool:
    return isinstance(v, list) and v != [] and all(isinstance(x, dict) for x in v)


def _table(d: dict, path: list[str], lines: list[str], header: bool, aot: bool = False) -> None:
    if header:
        lines.append("")
        name = ".".join(key(p) for p in path)
        lines.append(f"[[{name}]]" if aot else f"[{name}]")
    for k, v in d.items():
        if not isinstance(v, dict) and not _is_aot(v):
            lines.append(f"{key(k)} = {value(v)}")
    for k, v in d.items():
        if isinstance(v, dict):
            _table(v, path + [k], lines, header=True)
    for k, v in d.items():
        if _is_aot(v):
            for item in v:
                _table(item, path + [k], lines, header=True, aot=True)
