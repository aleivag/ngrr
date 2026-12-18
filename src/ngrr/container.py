"""Binary container layer of a .ngrr file.

A .ngrr file is a Native Instruments container: nested ``hsin`` items and
``DSIN`` data frames, each storing its own byte size, wrapping two XML
documents plus a UTF-16 copy of the preset name.  :class:`Container` records
every size field so that edits can be applied and all enclosing sizes fixed.
"""
from __future__ import annotations

import re
import struct

__all__ = ["Container", "name_span", "encode_name"]


class Container:
    """Parses the nested size fields so edits can be applied safely."""

    def __init__(self, data: bytes):
        self.data = bytearray(data)
        self.fields: list[tuple[int, str, int, int]] = []   # (offset, fmt, span_start, span_end)
        if len(self.data) < 56:
            raise ValueError("file is too small to be a Guitar Rig preset")
        self._parse_item(0)
        self._find_blobs()
        if self.fields[0][3] != len(self.data):
            raise ValueError("root item size does not match file size")

    # -- low level readers
    def u32(self, o: int) -> int:
        return struct.unpack_from("<I", self.data, o)[0]

    def u64(self, o: int) -> int:
        return struct.unpack_from("<Q", self.data, o)[0]

    def _parse_item(self, o: int) -> int:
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
            raise ValueError(f"item at 0x{o:x}: children end 0x{c:x}, size says 0x{o + size:x}")
        return size

    def _parse_frame(self, f: int) -> int:
        size = self.u64(f)
        if self.data[f + 8:f + 12] != b"DSIN":
            raise ValueError(f"expected data frame at 0x{f:x}")
        self.fields.append((f, "<Q", f, f + size))
        if self.u32(f + 12) != 1:        # id 1 terminates the base-class chain
            self._parse_frame(f + 20)
        return size

    def _find_blobs(self) -> None:
        # An XML blob is: u64 blob size, " LMX", u32 version, u32 XML length, XML text.
        # The blob can be larger than the XML: when Guitar Rig rewrites a preset with a
        # shorter XML it may keep the old blob size, leaving stale bytes after the text.
        p = 0
        while True:
            p = self.data.find(b" LMX", p)
            if p < 0:
                break
            blen, xlen = self.u64(p - 8), self.u32(p + 8)
            if blen >= xlen + 12 and self.data[p + 12:p + 17] == b"<?xml":
                self.fields.append((p - 8, "<Q", p, p + blen))
                self.fields.append((p + 8, "<I", p + 12, p + 12 + xlen))
            p += 4

    # -- XML access
    def xml_spans(self) -> list[tuple[int, int]]:
        return sorted((s, e) for (_o, fmt, s, e) in self.fields if fmt == "<I")

    def xml_texts(self) -> list[str]:
        return [self.data[s:e].decode("utf-8") for s, e in self.xml_spans()]

    def items(self):
        """Offsets of every ``hsin`` item (each carries a 16-byte identity at +24)."""
        return [o for (o, fmt, _s, _e) in self.fields
                if fmt == "<Q" and self.data[o + 12:o + 16] == b"hsin"]

    # -- rewrite
    def rebuild(self, edits: list[tuple[int, int, bytes]]) -> bytes:
        """Apply ``(start, end, new_bytes)`` edits and fix every enclosing size field."""
        edits = sorted(edits)
        for a, b in zip(edits, edits[1:]):
            if a[1] > b[0]:
                raise ValueError("overlapping edits")
        out = bytearray(self.data)
        for (o, fmt, s, e) in self.fields:
            delta = sum(len(n) - (b - a) for a, b, n in edits if s <= a and b <= e)
            if delta:
                for a, b, _n in edits:
                    if a <= o < b:
                        raise ValueError("size field inside an edited region")
                struct.pack_into(fmt, out, o, struct.unpack_from(fmt, out, o)[0] + delta)
        for a, b, n in reversed(edits):
            out[a:b] = n
        return bytes(out)


def encode_name(name: str) -> bytes:
    """Binary form of the preset name: u32 UTF-16 code-unit count + UTF-16LE text."""
    raw = name.encode("utf-16-le")
    return struct.pack("<I", len(raw) // 2) + raw


def name_span(c: Container, name: str) -> tuple[int, int]:
    """Locate the UTF-16 copy of the preset name."""
    pat = encode_name(name)
    hits = [m.start() for m in re.finditer(re.escape(pat), bytes(c.data))]
    if len(hits) != 1:
        raise ValueError(f"found {len(hits)} binary copies of the name {name!r}, expected 1")
    return hits[0], hits[0] + len(pat)
