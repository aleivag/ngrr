# ngrr.py: build Guitar Rig 7 presets from a text definition

Write (or have an AI write) a short JSON description of a rig, and `ngrr.py`
turns it into a `.ngrr` preset you can load in Guitar Rig 7.

Needs Python 3.8 or newer. No extra packages.

## Files

| File | What it is |
|---|---|
| `ngrr.py` | The script |
| `ngrr_library.json` | Components the script knows, learned from your presets. Keep it next to the script. |
| `COMPONENTS.md` | Reference list of every known component and parameter. Give this to the AI. |
| `examples/` | Example definitions |

## Commands

```bash
# Create a preset from a definition
python3 ngrr.py build "examples/shine on you crazy diamond.json"
python3 ngrr.py build mysong.json -o "My Song.ngrr"

# See what's inside an existing preset (prints a definition you can edit and rebuild)
python3 ngrr.py info "some preset.ngrr"

# See which components the script can build
python3 ngrr.py components
python3 ngrr.py components --markdown > COMPONENTS.md   # refresh the AI reference

# Teach it new components from presets saved in Guitar Rig
python3 ngrr.py learn "preset with new stuff.ngrr" "another.ngrr"

# Check that a file's structure is valid
python3 ngrr.py check "My Song.ngrr"
```

On Windows, use `py` instead of `python3`.

## Definition format

```json
{
  "name": "Comfortably Numb solo",
  "fixed": { "Rack": { "Limiter On/Off": 1 } },
  "components": [
    { "type": "Tube Compressor", "enabled": true, "params": { "Ratio": 0.5 } },
    { "type": "Big Fuzz",        "enabled": true, "params": { "Sustain": "60%", "Tone": "50%" } },
    { "type": "High White",      "enabled": true, "params": { "Bass": 0.45, "Mid": 0.6 } },
    { "type": "Matched Cabinet Pro", "enabled": true },
    { "type": "Delay Man",       "enabled": true, "params": { "Mix": "25%", "Feedback": "30%" } }
  ]
}
```

- **Order** of `components` is the order of the rack, top to bottom.
- **Values** are knob positions: `0` to `1`, or a string like `"45%"`.
  Switches and selectors (shown as whole numbers in `COMPONENTS.md`) take `0`, `1`, `2` ...
- **Parameters you leave out** keep the value from the preset the component was
  learned from. These are not necessarily Guitar Rig's factory defaults.
- **`fixed`** adjusts Guitar Rig's built-in modules by name, for example `"Rack"`
  for Master Volume, Limiter, Input Gain and Noise Gate.
- Parameter names are matched case-insensitively. A typo gives an error listing the valid names.

## Using it with an AI

Paste `COMPONENTS.md` and this prompt into the chat:

> Using only the components and parameter names in the attached COMPONENTS.md,
> write an ngrr.py definition (JSON) for the guitar tone of **[song, artist, part]**.
> Values are knob positions 0–1 or "NN%"; whole-number parameters are switches/selectors.
> Order the components as a real signal chain. Briefly explain each choice, then give the JSON.

Save the JSON as a file, then run `build`.

## Limits

- **Only learned components can be built.** To add more, put them in a rack in
  Guitar Rig (any settings), save the preset, and run `learn` on it.
- **No real-world units.** The file stores knob positions, not milliseconds or
  decibels. "430 ms" can't be set directly until the knob mapping is known.
  Fine-tune those settings by ear in Guitar Rig.
- **Containers and split racks** inside a preset are read but can't be edited
  through a definition.
- Not affiliated with Native Instruments. The format was worked out from your own
  presets. Keep backups, and report anything that won't load.
