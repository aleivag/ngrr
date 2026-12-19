"""Human- and AI-readable documentation generated from the library."""
from __future__ import annotations

import importlib.resources

from .library import Component, Library
from .sheet import is_container
from .values import is_switch

DATA = importlib.resources.files("ngrr") / "data"


def format_guide() -> str:
    return (DATA / "sheet-format.md").read_text(encoding="utf-8")


def component_markdown(c: Component, level: int = 2) -> str:
    h = "#" * level
    out = [f"{h} {c.name}" + (f" (shown in Guitar Rig as \"{c.display_name}\")" if c.display_name else ""), ""]
    if c.category:
        out.append(f"*{c.category}*" + (f": {c.description}" if c.description else ""))
        out.append("")
    elif c.description:
        out += [c.description, ""]
    if c.variants:
        out += ["Setups in your library (`template = \"...\"`, local only): " + ", ".join(f"`{v}`" for v in sorted(c.variants)), ""]
    if is_container(c.name):
        out += ["Holds other components: write them as `[[preset.component.component]]` tables. "
                "Its parameters are On/Off (`enabled`) and the 16 macro values, which are set "
                "with `[[preset.component.macro]]` (see the sheet format), so none are listed here.", ""]
        return "\n".join(out)
    if c.nested:
        out += ["Contains nested components; only its top-level parameters can be set.", ""]
    out += ["| Parameter | Kind | Baseline |", "|---|---|---|"]
    for p in c.params:
        if p["id"] == "Pwr":
            continue
        kind = "switch" if is_switch(p["value"]) else "knob"
        note = c.notes.get(p["name"])
        name = p["name"] + (f" ({note})" if note else "")
        val = p["value"] if is_switch(p["value"]) else f"{float(p['value']):.3f}"
        out.append(f"| {name} | {kind} | {val} |")
    out.append("")
    return "\n".join(out)


def components_markdown(lib: Library) -> str:
    out = ["# Guitar Rig components available to ngrr", "",
           "Knobs take 0..1, \"NN%\" or a clock position (\"2:00\"; 7:00 = min, 12:00 = half, 5:00 = max). "
           "Switches take whole numbers (0, 1, 2 ...). `enabled = true/false` turns a unit on or off "
           "(the On/Off parameter). Baseline = the value used when a parameter is left out.", ""]
    for cat, comps in lib.categories().items():
        out += [f"Components in **{cat}**: " + ", ".join(c.name for c in comps)]
    out.append("")
    for comp in sorted(lib.components.values(), key=lambda c: c.name.lower()):
        out.append(component_markdown(comp))
    return "\n".join(out)


PROMPT = """\
You are writing a Guitar Rig 7 preset sheet for the `ngrr` tool.

Task: write an ngrr TOML sheet for the guitar tone of **{song}**.

Rules:
- Use ONLY the component names and parameter names listed in the component reference below.
- One `[[preset]]` per distinct sound in the song (e.g. clean verse, crunchy rhythm, lead solo).
  Name presets "<Song> - <Part>". Fill in title, artist, album, year, guitarist, tags.
- Order components as a real signal chain: dynamics/boost/drive -> amp -> cabinet ->
  modulation -> delay -> reverb.
- Every amp needs a cabinet after it: Matched Cabinet Pro with `Cabinet` set to the number its notes list for that amp.
- Write every value explicitly; don't use `template` in sheets meant for sharing.
- Optional: effects that are switched in together (a solo section, say) can be grouped in a
  Container, with macro buttons/knobs for the controls a player reaches for.
- Knobs are positions, not units: 0..1, "NN%" or clock positions like "2:00".
- Use `description` (Markdown) to explain the gear the original guitarist used, how the
  preset approximates it, which guitar/pickup to use and what to tweak by ear.
- Validate with `ngrr check <file>.toml` and fix any error it reports, then `ngrr build`.

Output the complete TOML file.

{format}

{components}
"""


def prompt(lib: Library, song: str = "[song, artist, part]") -> str:
    return PROMPT.format(song=song, format=format_guide(), components=components_markdown(lib))
