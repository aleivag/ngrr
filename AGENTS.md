# Working on ngrr

ngrr builds Guitar Rig 7 presets (.ngrr) from TOML sheets. To *use* ngrr to make presets,
read `plugin/skills/guitar-rig-preset/SKILL.md` instead.

## Layout

- `src/ngrr/container.py`: binary container (size fields, rebuild). Touch with care.
- `src/ngrr/xmlutil.py`: text-level XML edits that keep Guitar Rig's exact formatting.
- `src/ngrr/combinator.py`: the Container component's XML (nested components, macros).
- `src/ngrr/preset.py`: reading presets. `builder.py`: building. `export.py`: preset -> sheet.
- `src/ngrr/sheet.py`: the sheet schema and validation. `values.py`: knob/switch values.
- `src/ngrr/library.py`: layered component library. `data/components/*.toml`, `data/base.ngrr`.
- `src/ngrr/reference.py`: docs and AI prompt generated from the library. `data/sheet-format.md`.
- `src/ngrr/tui.py`: Textual viewer (optional dependency; imported lazily by the CLI).
- `plugin/`: Claude Code plugin (skill). `.claude-plugin/marketplace.json` makes this repo a marketplace.

## Rules

- The core (everything except `tui.py`) must stay standard-library only, Python 3.11+.
- Builds must stay byte-for-byte reproducible for the same sheet and `SOURCE_DATE_EPOCH`.
- After changing the library or `reference.py`: `ngrr docs components > docs/components.md`
  (a test checks it is current).
- Keep `sheet-format.md`, the README and the skill in sync when the sheet format changes.
- Run `pytest` before committing.
