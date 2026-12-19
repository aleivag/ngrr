---
name: guitar-rig-preset
description: Create, edit, explain or convert Native Instruments Guitar Rig 7 presets (.ngrr) with the ngrr tool, e.g. "make a Guitar Rig preset for Since I've Been Loving You", "what's in this .ngrr?", or "add this song to guitar-rig-presets". Writes a TOML sheet, validates and builds it, and can open a pull request to the aleivag/guitar-rig-presets collection.
---

# Guitar Rig presets with ngrr

`ngrr` turns a TOML **sheet** (song info plus one or more presets) into
Guitar Rig 7 `.ngrr` files, and turns `.ngrr` files back into sheets.
The community collection lives at https://github.com/aleivag/guitar-rig-presets
(site: https://aleivag.github.io/guitar-rig-presets/).

## 1. Get ngrr

Check `ngrr --version` first. If it's missing, use the first option that works:

```bash
uvx --from git+https://github.com/aleivag/ngrr ngrr --version   # no install needed
pipx install git+https://github.com/aleivag/ngrr                 # or: pip install --user git+...
```

Or download a self-contained binary from https://github.com/aleivag/ngrr/releases.
In the commands below, replace `ngrr` with the `uvx ...` form if that's what you used.

## 2. Learn the format and the components (always; don't guess names)

```bash
ngrr docs format          # sheet format
ngrr components --markdown  # every component, parameter, knob/switch kind and known setups
```

Only the components in that list can be built, and parameter names must match.
Each component has a category and, for amps and pedals, the real gear it's modeled on
(for example High White = Hiwatt, Big Fuzz = Big Muff, Skreamer = Tube Screamer).

## 3. Design the tone

1. Work out what the original guitarist used on *that recording*: guitar, amp,
   pedals, effects, and how each part of the song differs. Say when you're unsure.
2. Map the gear to the closest available components. If something has no equivalent,
   pick the nearest one and say so in the description. Never invent a component.
3. Make one `[[preset]]` per distinct sound (clean intro, rhythm, solo ...).
   Name them `"<Song> - <Part>"`. Keep the same rig across presets of one song where
   you can, toggling units with `enabled = true/false`, so switching is seamless.
4. Signal order: compressor/boost/drive/fuzz -> amp -> cabinet -> modulation -> delay -> reverb.
   Every amp needs a cabinet: `Matched Cabinet Pro` with `Cabinet` set to the number listed for that amp in its notes (`ngrr components "Matched Cabinet Pro"`).
   Write all values explicitly; `template` only works where the user learned that setup locally.
5. Values are knob positions, not units: `0.45`, `"45%"` or `"2:00"` (7:00 = min,
   12:00 = half, 5:00 = max). Switches take whole numbers. Set every parameter that
   matters; omitted ones fall back to a baseline that may not suit the song.
6. Optional: group effects that are switched in together (a solo section, say) in a
   `type = "Container"` with its own `[[preset.component.component]]` entries, and give it
   macro knobs/buttons (`[[preset.component.macro]]`) for what a player reaches for.
   Leave macro-driven parameters out of `params`; the macro sets them. See "Containers" in
   `ngrr docs format`. Containers can't be nested.
7. Fill in `title`, `artist`, `album`, `year`, `guitarist`, `genre`, `tags`, and write
   a Markdown `description`: the original gear, how the presets approximate it, which
   guitar/pickup to use, what to tweak by ear (e.g. delay time to the song's tempo).

## 4. Validate and build

```bash
ngrr check song.toml      # fix every error; messages suggest the closest valid names
ngrr build song.toml      # one .ngrr per preset, next to the sheet (or -o DIR)
ngrr build --song song.toml   # plus one preset with every part in its own Container
ngrr info song.toml       # resolved rack, all values
```

`ngrr view song.toml` opens a terminal viewer; suggest it to the user rather than running it yourself (it's interactive).

## 5. Contribute to the collection (only if the user asks)

Sheets go in `presets/<artist-slug>/<song-slug>.toml` (lowercase, hyphens, e.g.
`presets/led-zeppelin/since-ive-been-loving-you.toml`). The repo's `AGENTS.md`
has the full rules. Don't commit built `.ngrr` files; CI builds them.

```bash
# inside a clone of guitar-rig-presets, or:
gh repo fork aleivag/guitar-rig-presets --clone && cd guitar-rig-presets
git checkout -b preset/<artist-slug>-<song-slug>
# write the sheet, then:
ngrr check presets/<artist-slug>/<song-slug>.toml
git add presets/ && git commit -m "Add <Song> by <Artist>"
gh pr create --fill
```

Confirm with the user before forking, pushing or opening the PR.

## Other tasks

- **Explain a preset:** `ngrr info file.ngrr`
- **Preset -> sheet:** `ngrr export a.ngrr b.ngrr --title "..." --artist "..." -o song.toml`
  (lists only parameters that differ from the baseline; `--all-params` for everything).
  Containers and macros are exported; warnings list what a sheet can't express.
- **Missing component:** ngrr learns components from presets saved in Guitar Rig. Ask the
  user to put the component in a rack, save the preset, and run `ngrr learn that.ngrr`.
