# ngrr

Build **Native Instruments Guitar Rig 7** presets (`.ngrr`) from plain text, and turn
presets back into text.

Write (or have an AI write) a short TOML *sheet* describing a song's tones, and
`ngrr` produces presets you can load in Guitar Rig:

```toml
title  = "Shine On You Crazy Diamond"
artist = "Pink Floyd"
description = "Gilmour's tone across Parts I–V. Use the bridge pickup."

[[preset]]
name = "Shine On - Lead"

[[preset.component]]
type   = "Big Fuzz"
params = { Sustain = "2:00", Tone = "42%", Volume = "35%" }   # clock positions work too

[[preset.component]]
type   = "High White"
params = { Normal = "40%", Bass = "45%", Mid = "65%", Treble = "50%" }

[[preset.component]]
type   = "Matched Cabinet Pro"
params = { Cabinet = 5 }      # the cab matched to the High White

[[preset]]
name = "Shine On - Verse"
# ...
```

```console
$ ngrr build examples/pink-floyd-shine-on-you-crazy-diamond.toml
wrote examples/Shine On - Intro.ngrr (47107 bytes, 8 components)
wrote examples/Shine On - Verse.ngrr (51460 bytes, 9 components)
wrote examples/Shine On - Lead.ngrr (51457 bytes, 9 components)
```

A collection of presets built with ngrr, with a searchable site, lives at
**[aleivag/guitar-rig-presets](https://github.com/aleivag/guitar-rig-presets)**.

## Install

The core is pure Python (3.11+, standard library only). The terminal viewer needs
[Textual](https://textual.textualize.io/), an optional extra.

```bash
pipx install "ngrr[tui] @ git+https://github.com/aleivag/ngrr"   # or: pip install ...
uvx --from git+https://github.com/aleivag/ngrr ngrr --help        # run without installing
```

From the [releases page](https://github.com/aleivag/ngrr/releases) you can also download:

- **`ngrr.pyz`**: the whole tool in one ~50 KB file. Runs with any Python 3.11+:
  `python3 ngrr.pyz build song.toml`. (`ngrr view` works if Textual is installed in that Python.)
- **A self-contained binary** for macOS, Linux or Windows: no Python needed, viewer included,
  about 20 MB, compiled with [Nuitka](https://nuitka.net). The first run unpacks it into your
  cache folder; later runs start instantly. On macOS, clear the quarantine flag the first time:
  `xattr -d com.apple.quarantine ngrr-macos-arm64`.

## Commands

| Command | What it does |
|---|---|
| `ngrr new -o song.toml` | Start a sheet from a template that builds as-is |
| `ngrr build song.toml [-o DIR]` | Write one `.ngrr` per `[[preset]]` (next to the sheet by default) |
| `ngrr check FILE...` | Validate sheets (by building them in memory) or `.ngrr` files |
| `ngrr view FILE` | Interactive terminal view of a sheet or preset; reloads when the file changes |
| `ngrr info FILE` | Print the full rack of a sheet or preset |
| `ngrr export A.ngrr B.ngrr -o song.toml` | Turn presets into an editable sheet (`--json`, `--all-params`) |
| `ngrr components [NAME]` | What can be built: components, parameters, known setups |
| `ngrr docs [format\|components]` | The sheet format guide and component reference |
| `ngrr prompt "song, artist, part"` | A ready-to-paste prompt that teaches any AI chat to write sheets |
| `ngrr learn PRESET.ngrr` | Teach ngrr new components from presets saved in Guitar Rig |

## Sheets

See **[the sheet format](https://github.com/aleivag/ngrr/blob/main/src/ngrr/data/sheet-format.md)** (also `ngrr docs format`).
In short:

- Top-level keys describe the song (`title`, `artist`, `album`, `year`, `guitarist`,
  `tags`, a Markdown `description` ...). A collection site can index on them.
- Each `[[preset]]` is one `.ngrr`. Its `[[preset.component]]` entries are the rack, top to bottom.
- Knobs take `0.45`, `"45%"` or a clock position (`"2:00"`, `"noon"`). Switches take whole numbers.
- `template` loads a factory setup from *your* library (`ngrr learn` collects them from your Guitar Rig
  presets; they aren't shipped with ngrr). Sheets meant for sharing should spell values out instead.
- `[defaults.fixed.Rack]` sets master volume, limiter etc. for every preset in the sheet.
- A `type = "Container"` component groups others (`[[preset.component.component]]`) with
  optional macro knobs and buttons; see [examples/grouped-solo.toml](https://github.com/aleivag/ngrr/blob/main/examples/grouped-solo.toml).
  `ngrr build --song` also writes one preset holding every part of the song, each in its own
  Container.
- JSON works too, including the single-preset JSON of the original `ngrr.py`.

The view shows each unit with its knobs as bars, percentages and clock positions:

```text
╭─ Big Fuzz ─────────────────────────────────────────── Distortion  ● ON ╮
│ Volume             ━━━━━━━━──────────────    35% 10:30                  │
│ Sustain            ━━━━━━━━━━━━━━━───────    68%  1:48                  │
│ Tone               ━━━━━━━━━─────────────    42% 11:12                  │
╰─────────────────────────────────────────────────────────────────────────╯
```

## Using it with AI assistants

- **Claude Code**: install the plugin from this repo; it adds a `guitar-rig-preset` skill:
  ```
  /plugin marketplace add aleivag/ngrr
  /plugin install guitar-rig@ngrr
  ```
  Then ask: *"Make a Guitar Rig preset for Since I've Been Loving You and open a PR to guitar-rig-presets."*
- **Any other agent** (Codex, Cursor, Gemini CLI ...): point it at
  [`plugin/skills/guitar-rig-preset/SKILL.md`](https://github.com/aleivag/ngrr/blob/main/plugin/skills/guitar-rig-preset/SKILL.md);
  it's plain Markdown instructions.
- **Chat-only AIs**: run `ngrr prompt "Since I've Been Loving You, Led Zeppelin"` and paste
  the output; it includes the format and the full component reference.

## The component library

ngrr can only build components it has seen in a real preset: each has its own numeric id,
parameter ids and XML layout. The bundled library is in
[`src/ngrr/data/components/`](https://github.com/aleivag/ngrr/tree/main/src/ngrr/data/components), one TOML file per component
(category, description, parameter notes, known setups, and the XML block).
The full reference is in [docs/components.md](https://github.com/aleivag/ngrr/blob/main/docs/components.md).

To add components, put them in a rack in Guitar Rig (any settings), save the preset, and:

```bash
ngrr learn "my preset.ngrr"                       # into your user library (~/.config/ngrr/library)
ngrr learn "my preset.ngrr" --into src/ngrr/data  # into the bundled library (for a pull request)
ngrr learn -n ~/path/to/presets/                  # a whole folder, recursively; -n = report only
```

Learning from a folder of presets (for example Guitar Rig's factory library) picks, for each
component, the copy saved by the newest Guitar Rig version, reads components nested in
containers and split racks, and collects every factory setup (`template`) it finds into your
library. ngrr ships component definitions only; factory setups stay on your machine.
A learned Container is stored as an empty shell (what it held is learned as separate
components). Split-rack parts are recorded but can't be built from a sheet yet.

Libraries are layered: bundled, then the user library, then `$NGRR_LIBRARY`, then `--library DIR`.

## Python API

```python
import ngrr

lib = ngrr.Library.load()
sheet = ngrr.load_sheet("song.toml")
for preset, data in ngrr.build_sheet(sheet, lib):
    open(ngrr.safe_filename(preset.name), "wb").write(data)

p = ngrr.Preset.load("some.ngrr")
print(ngrr.dumps_toml(ngrr.presets_to_sheet([p], lib)))
```

## How it works and limits

A `.ngrr` file is a Native Instruments container (nested `hsin` items and `DSIN` frames,
each storing its byte size) wrapping two XML documents and a UTF-16 copy of the preset
name. ngrr edits the XML text and recomputes every size field that encloses an edit.

- **Builds are reproducible.** Internal ids are derived from the sheet, and the timestamp
  honours `SOURCE_DATE_EPOCH`, so rebuilding an unchanged sheet gives the same file.
  Use `--random-ids` for random ids.
- **No real-world units.** The file stores knob positions, not milliseconds or decibels.
- **Containers** can be built and exported, with their macros (knobs and buttons that
  move parameters of the components inside). Not supported: containers inside containers,
  split racks (top-level or inside a container), and modifiers wired to parameters inside
  a container; `ngrr export` reports these instead of dropping them silently. Macro
  slots are written the way Guitar Rig 7 writes them, so older presets' slot format
  flags (`togglemode`, `version`) aren't kept, and unused unnamed knobs aren't exported.
- **Split racks** in a preset are read but can't be built from a sheet.
- Parameters you leave out keep the value of the preset the component was learned from,
  not necessarily Guitar Rig's factory default.
- Not affiliated with Native Instruments. The format was worked out from saved presets.
  Keep backups, and report anything that won't load.

## Development

```bash
python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"
.venv/bin/pytest
.venv/bin/ngrr docs components > docs/components.md   # after changing the library
python packaging/build_binary.py                      # self-contained binary in dist/ (Nuitka)
python packaging/build_zipapp.py                      # dist/ngrr.pyz
```

### Releasing

1. Bump `__version__` in `src/ngrr/__init__.py` (CI refuses a tag that doesn't match).
2. `git tag -a vX.Y.Z -m "ngrr X.Y.Z" && git push origin vX.Y.Z`

GitHub Actions builds the binaries, `ngrr.pyz`, the wheel and sdist, and attaches them to a
GitHub release. To also publish to PyPI (one-time setup):

1. On pypi.org, under *Your projects > Publishing*, add a pending trusted publisher:
   project `ngrr`, owner `aleivag`, repository `ngrr`, workflow `release.yml`, environment `pypi`.
2. In this repository's settings, add the Actions variable `PUBLISH_PYPI` = `true`.

The *Compare binaries* workflow (run it by hand) builds with PyInstaller and Nuitka on every
OS and reports size and startup time.

## License

MIT
