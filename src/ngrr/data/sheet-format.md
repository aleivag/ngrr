# ngrr sheet format

A **sheet** is a TOML file describing one or more Guitar Rig presets, usually
the presets for one song (one per part: intro, verse, solo ...), plus
information about them. `ngrr build song.toml` writes one `.ngrr` per preset.

TOML is used because it allows `# comments` and multi-line text, so a sheet
can explain *how* to play with the presets, not just what is in them.
JSON with the same structure also works.

## Example

```toml
# Everything after a # is a comment.
title     = "Shine On You Crazy Diamond"
artist    = "Pink Floyd"
album     = "Wish You Were Here"
year      = 1975
guitarist = "David Gilmour"
genre     = ["progressive rock"]
tags      = ["fuzz", "delay", "hiwatt"]
author    = "your-github-handle"
links     = ["https://en.wikipedia.org/wiki/Shine_On_You_Crazy_Diamond"]
description = '''
Markdown text shown on the preset site and in `ngrr view`.
Explain the presets, which pickup to use, when to switch ...
'''

# Applied to every preset below (a preset's own values win).
[defaults.fixed.Rack]
"Limiter On/Off" = 1
"Master Volume"  = 0.52

[[preset]]
name = "Shine On - Lead"          # preset name inside Guitar Rig (unique in the sheet)
part = "Parts I-V, lead"          # optional: which part of the song
description = "Neck pickup, roll the tone back a little."

[[preset.component]]               # components in signal order, top to bottom
type    = "Big Fuzz"
enabled = true
params  = { Sustain = "68%", Tone = "42%", Volume = "35%" }

[[preset.component]]
type   = "Matched Cabinet Pro"
params = { Cabinet = 5 }           # cab 5 = the one matched to the High White

[[preset.component]]
type = "Tape Echo"
[preset.component.params]          # long parameter lists read better as a table
Feedback      = "38%"
"Echo Volume" = "30%"

[[preset]]
name = "Shine On - Verse"
# ...
```

## Top-level keys

All optional except that a sheet needs at least one `[[preset]]`.

| Key | Meaning |
|---|---|
| `title` | Song (or sheet) title |
| `artist` | Band or artist |
| `album`, `year` | Where the song comes from |
| `guitarist` | Whose tone this is |
| `genre`, `tags` | Strings or lists of strings, used for search |
| `author` | Who wrote the sheet |
| `links` | List of URLs (reference recordings, rig rundowns ...) |
| `guitar_rig` | Guitar Rig version the sheet was made for, e.g. `"7"` |
| `description` | Markdown |
| `defaults.fixed` | `fixed` values applied to every preset |

Other top-level keys are kept and ignored by ngrr, so collections can add their own.

## `[[preset]]`

| Key | Meaning |
|---|---|
| `name` | **Required.** Preset name shown in Guitar Rig, unique within the sheet |
| `part` | Which part of the song it is for |
| `description` | Markdown |
| `tags` | List of strings |
| `fixed` | Guitar Rig's built-in modules, by name. `Rack` holds `Input Gain`, `Gate On/Off`, `Gate Threshold`, `Master Volume`, `Limiter On/Off` |
| `component` | The rack, as `[[preset.component]]` entries in signal order |

## `[[preset.component]]`

| Key | Meaning |
|---|---|
| `type` | **Required.** Component name exactly as listed by `ngrr components` |
| `enabled` | `true` / `false`. Disabled units stay in the rack, ready to switch on |
| `template` | A factory setup from your own library (collected by `ngrr learn` from your Guitar Rig presets; not shipped with ngrr). Avoid it in sheets you share: they won't build elsewhere |
| `params` | Table of parameter name = value |
| `note` | Free text, ignored by the builder |

A `Container` also takes the keys in the next section.

## Containers

A **Container** groups components so they can be switched on and off, and tweaked,
as one unit in Guitar Rig: for example a solo section inside an otherwise clean rack.
The components it holds are written as `[[preset.component.component]]` tables, in
signal order, with the same keys and values as top-level components. Its *macros*
(up to 16 knobs or buttons on the container) can each move parameters of the
components inside it.

```toml
[[preset.component]]
type    = "Container"
name    = "Solo"                   # shown as the container's setup name
enabled = false                    # the container's own power switch

  [[preset.component.component]]
  type   = "Big Fuzz"
  params = { Tone = "42%", Volume = "35%" }

  [[preset.component.component]]
  type    = "Phaser Nine"
  enabled = true
  params  = { Rate = "20%" }

  [[preset.component.macro]]       # optional: macro controls
  name   = "Fuzz"
  type   = "button"
  value  = "on"
  target = [ { component = "Big Fuzz", param = "On/Off" } ]

  [[preset.component.macro]]
  name   = "Gain"
  value  = "70%"
  target = [
    { component = "Big Fuzz", param = "Sustain", min = "35%", max = "85%" },
  ]
```

Container keys (besides `type` and `enabled`):

| Key | Meaning |
|---|---|
| `name` | Label for the container (stored as its setup name in Guitar Rig) |
| `component` | **Required.** The components inside, as `[[preset.component.component]]` entries |
| `macro` | Macro controls, as `[[preset.component.macro]]` entries |
| `collapsed` | `true` to show the container folded in the rack |
| `macro_slots` | How many macro controls Guitar Rig shows: 4, 8 or 16 (default: enough for the macros) |

`[[preset.component.macro]]`:

| Key | Meaning |
|---|---|
| `name` | Label on the control (default `"Control N"`) |
| `type` | `"knob"` (default) or `"button"` |
| `value` | Knob position, or button `"on"`/`"off"` (default: knob 50%, button on) |
| `slot` | 1..16 (default: the next free slot) |
| `target` | The parameters it moves: a list of tables, below. May be empty |

A target is `{ component = "...", param = "...", min = ..., max = ... }`:

| Key | Meaning |
|---|---|
| `component` | A component in the container, by its `type` |
| `instance` | Which one, when the container holds several of that type (default 1) |
| `param` | Parameter name (or `"On/Off"`) |
| `min`, `max` | Where the parameter goes with the macro at its minimum and maximum, as knob positions (default 0 and 1; `min` may be above `max` to invert) |
| `enabled` | `false` to keep the assignment but switch it off |

**A macro sets the parameters it moves.** Leave those parameters out of the
component's `params`: ngrr writes `min + value × (max − min)`, so the knob and the
parameter agree. A value you do write wins. ngrr can only compute this for On/Off
and ordinary knobs; selectors keep the value you give.

Containers can't hold other containers or split-rack parts, and modifiers inside
a container (an LFO moving a knob) can't be wired from a sheet.

### Whole-song presets

`ngrr build --song song.toml` also writes `<title> (all parts).ngrr`: every preset
of the sheet in its own Container, named after the preset, with only the first
one switched on. Switch containers to move between parts of the song without
loading another preset. `--song-only` writes just that file. `fixed` values are
kept where every preset agrees. Presets that already use a Container can't be
wrapped this way.

## Values

Parameters are stored by Guitar Rig as **knob positions** or **switches**.

| Kind | Write it as | Examples |
|---|---|---|
| Knob | number 0..1 | `0.45` |
| | percentage | `"45%"` |
| | clock position (7:00 = min, 12:00 = half, 5:00 = max) | `"2:00"`, `"2 o'clock"`, `"noon"` |
| | words | `"min"`, `"max"` |
| Switch / selector | whole number | `0`, `1`, `5` |
| | boolean / words | `true`, `false`, `"on"`, `"off"` |

`ngrr components` marks switches and selectors. Parameter names are
case-insensitive; a typo is reported with the closest valid name.

Values are *knob positions*, not real-world units: "430 ms" or "-6 dB" can't be
set directly. Pick a position and fine-tune by ear in Guitar Rig.

**Parameters you leave out** keep the value from the preset the component was
learned from (or from the `template`), not necessarily Guitar Rig's factory
default. Set every parameter that matters for the sound.

## Exporting

`ngrr export preset.ngrr` writes the same format back, Containers and macros included,
listing only parameters that differ from what a build would write. Anything a
sheet can't express (split racks, modifier wiring inside a container ...) is
reported as a warning and in the component's `note`.

## Legacy JSON

The single-preset JSON of the original `ngrr.py` is still accepted:

```json
{ "name": "Europa", "fixed": {"Rack": {}}, "components": [ {"type": "Skreamer", "params": {}} ] }
```
