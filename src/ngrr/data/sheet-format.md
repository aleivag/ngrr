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

## Legacy JSON

The single-preset JSON of the original `ngrr.py` is still accepted:

```json
{ "name": "Europa", "fixed": {"Rack": {}}, "components": [ {"type": "Skreamer", "params": {}} ] }
```
