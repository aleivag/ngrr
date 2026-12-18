"""Parameter value parsing and formatting.

Guitar Rig stores two kinds of parameter values:

* **knobs**: a position from ``0.000000`` to ``1.000000`` (written with a dot)
* **switches / selectors**: whole numbers (``0``, ``1``, ``5`` ...)

In a definition a knob can be written as:

* a number from 0 to 1: ``0.45``
* a percentage: ``"45%"``
* a clock position, the way guitarists describe knobs: ``"2:00"``,
  ``"2 o'clock"``, ``"noon"``.  The sweep runs from 7:00 (fully left, 0)
  through 12:00 (0.5) to 5:00 (fully right, 1)
* ``"min"`` or ``"max"``

A switch takes an integer, ``true``/``false`` or ``"on"``/``"off"``.
"""
from __future__ import annotations

import re

__all__ = ["parse_value", "is_switch", "to_python", "knob_to_clock", "parse_clock"]

_CLOCK = re.compile(r"^\s*(\d{1,2})(?::(\d{2}))?\s*(?:o'?\s*clock)?\s*$", re.I)
_WORDS = {"noon": 0.5, "min": 0.0, "max": 1.0, "full": 1.0}
_SWITCH_WORDS = {"on": 1, "off": 0, "true": 1, "false": 0, "yes": 1, "no": 0}


def is_switch(stored: str) -> bool:
    """True when a stored XML value is a whole number (switch or selector)."""
    return "." not in stored


def to_python(stored: str) -> int | float:
    return int(stored) if is_switch(stored) else float(stored)


def parse_clock(text: str) -> float | None:
    """Knob position for a clock reading like ``"2:30"``; None if not a clock."""
    m = _CLOCK.match(text)
    if not m or (":" not in text and "clock" not in text.lower()):
        return None
    h, mins = int(m.group(1)), int(m.group(2) or 0)
    if not (1 <= h <= 12 and 0 <= mins < 60):
        raise ValueError(f"{text!r} is not a clock position")
    hours = h if h >= 7 else h + 12            # 7..12 then 1..5 -> 13..17
    pos = (hours + mins / 60 - 7) / 10
    if not -1e-9 <= pos <= 1 + 1e-9:
        raise ValueError(f"{text!r}: knobs turn from 7:00 (min) to 5:00 (max)")
    return min(max(pos, 0.0), 1.0)


def knob_to_clock(v: float) -> str:
    """Clock reading of a knob position (0 -> 7:00, 0.5 -> 12:00, 1 -> 5:00)."""
    total = round((7 + v * 10) * 60)
    h, m = divmod(total, 60)
    h = h - 12 if h > 12 else h
    return f"{h}:{m:02d}"


def _number(raw, label: str) -> float:
    if isinstance(raw, bool):
        return float(raw)
    if isinstance(raw, (int, float)):
        return float(raw)
    if not isinstance(raw, str):
        raise ValueError(f"{label}: unsupported value {raw!r}")
    s = raw.strip().lower()
    if s in _WORDS:
        return _WORDS[s]
    if s in _SWITCH_WORDS:
        return float(_SWITCH_WORDS[s])
    if s.endswith("%"):
        try:
            return float(s[:-1]) / 100.0
        except ValueError:
            raise ValueError(f"{label}: bad percentage {raw!r}") from None
    clock = parse_clock(s)
    if clock is not None:
        return clock
    try:
        return float(s)
    except ValueError:
        raise ValueError(f"{label}: can't read {raw!r} (use 0..1, \"45%\", \"2:00\" or \"noon\")") from None


def parse_value(raw, stored: str, label: str) -> str:
    """Convert a definition value to the XML text for a parameter whose current value is ``stored``."""
    num = _number(raw, label)
    if is_switch(stored):
        if abs(num - round(num)) > 1e-9:
            raise ValueError(f"{label}: is a switch/selector and expects a whole number, got {raw!r}")
        return str(int(round(num)))
    if not -1e-9 <= num <= 1.0 + 1e-9:
        raise ValueError(f"{label}: knob positions run 0..1 (or 0-100%), got {raw!r}")
    return f"{min(max(num, 0.0), 1.0):.6f}"
