"""Command line interface: ``ngrr <command> ...``."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__, combinator
from .builder import build, build_sheet, safe_filename, song_def, write_presets
from .export import dumps_json, dumps_toml, presets_to_sheet
from .library import Library, user_dir
from .preset import Preset
from .reference import component_markdown, components_markdown, format_guide, prompt
from .sheet import SheetError, is_container, load_sheet
from .values import is_switch
from .xmlutil import params_of

DESCRIPTION = """\
Build Native Instruments Guitar Rig 7 presets (.ngrr) from text.

  ngrr new -o song.toml                 start a sheet from a template
  ngrr build song.toml                  write one .ngrr per [[preset]]
  ngrr view song.toml                   see the rack in the terminal (live reload)
  ngrr export "My preset.ngrr"          turn a preset into an editable sheet
  ngrr components                       what can be built
  ngrr prompt "Comfortably Numb solo"   ready-made prompt for an AI assistant
"""

NEW_TEMPLATE = '''\
# ngrr sheet: one song, one or more Guitar Rig presets.
# Build with:  ngrr build {file}
# Format:      ngrr docs format      Components:  ngrr components
title     = "{title}"
artist    = "{artist}"
album     = ""
year      = 0
guitarist = ""
genre     = []
tags      = []
author    = ""
links     = []
description = \'\'\'
What these presets are for, the original gear, which guitar and pickup to use,
and what to tweak by ear. Markdown.
\'\'\'

[defaults.fixed.Rack]
"Limiter On/Off" = 1

[[preset]]
name = "{title} - Clean"
part = "Verse"

[[preset.component]]
type    = "Tube Compressor"
enabled = true
params  = {{ Ratio = "50%", Output = "65%" }}

[[preset.component]]
type    = "High White"
enabled = true
params  = {{ Normal = "35%", Bass = "45%", Mid = "55%", Treble = "55%", Presence = "40%" }}

[[preset.component]]
type    = "Matched Cabinet Pro"
params  = {{ Cabinet = 5, Volume = 0.615, "X-Fade" = 0.47 }}   # Cabinet 5 = the High White's matched cab

[[preset.component]]
type    = "Studio Reverb"
enabled = true
params  = {{ Mix = "18%", Size = "noon" }}

[[preset]]
name = "{title} - Lead"
part = "Solo"

[[preset.component]]
type    = "Big Fuzz"
enabled = true
params  = {{ Sustain = "2:00", Tone = "11:00", Volume = "35%" }}

[[preset.component]]
type    = "High White"
enabled = true
params  = {{ Normal = "40%", Bass = "45%", Mid = "65%", Treble = "50%", Presence = "35%" }}

[[preset.component]]
type    = "Matched Cabinet Pro"
params  = {{ Cabinet = 5, Volume = 0.615, "X-Fade" = 0.47 }}   # Cabinet 5 = the High White's matched cab

[[preset.component]]
type    = "Delay Man"
enabled = true
params  = {{ Feedback = "30%", Mix = "25%" }}
'''


def _lib(args) -> Library:
    return Library.load(extra=args.library or (), user=not args.no_user_library)


def _is_preset_file(path: str) -> bool:
    return Path(path).suffix.lower() == ".ngrr"


def _chain(units) -> str:
    parts = []
    for u in units:
        label = u.type
        if is_container(u.type):
            name = combinator.read(u.block).name
            label += (f" {name!r}" if name else "") + " [" + _chain(u.children()) + "]"
        parts.append(label + ("" if u.enabled in (True, None) else " (off)"))
    return " -> ".join(parts) or "(empty)"


# -- commands ---------------------------------------------------------------

def cmd_build(args):
    lib = _lib(args)
    for f in args.files:
        sheet = load_sheet(f)
        results = [] if args.song_only else build_sheet(sheet, lib, only=args.preset,
                                                            deterministic=not args.random_ids)
        if args.song or args.song_only:
            song, warnings = song_def(sheet)
            for w in warnings:
                print(f"warning: {w}", file=sys.stderr)
            results.append((song, build(song, lib, deterministic=not args.random_ids)))
        out = Path(args.output) if args.output else Path(f).resolve().parent
        if out.suffix.lower() == ".ngrr":
            if len(results) != 1 or len(args.files) != 1:
                raise ValueError("-o FILE.ngrr needs exactly one preset; give a directory instead")
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(results[0][1])
            paths = [out]
        else:
            paths = write_presets(results, out)
        for (p, data), path in zip(results, paths):
            print(f"wrote {path} ({len(data)} bytes, {len(p.components)} components)")


def cmd_check(args):
    lib = None
    failed = False
    for f in args.files:
        try:
            if _is_preset_file(f):
                p = Preset.load(f)
                p.verify()
                print(f"OK  {f}: preset {p.name!r}, {len(p.c.fields)} size fields consistent")
                print(f"    {_chain(p.units())}")
            else:
                lib = lib or _lib(args)
                sheet = load_sheet(f)
                results = build_sheet(sheet, lib)
                print(f"OK  {f}: {sheet.title!r}, {len(results)} preset(s) build cleanly")
                for p, data in results:
                    print(f"    {p.name}: {_chain(Preset(data).units())}")
        except (ValueError, OSError) as ex:
            failed = True
            print(f"ERR {ex}" if str(ex).startswith(f) else f"ERR {f}: {ex}", file=sys.stderr)
    if failed:
        sys.exit(1)


def cmd_export(args):
    lib = None if args.no_library else _lib(args)
    presets = [Preset.load(f) for f in args.files]
    meta = {k: getattr(args, k) for k in ("title", "artist", "album", "guitarist")}
    if args.year:
        meta["year"] = args.year
    issues: list[str] = []
    sheet = presets_to_sheet(presets, lib, full=args.all_params, meta=meta, percent=not args.raw,
                             issues=issues)
    for i in issues:
        print(f"warning: not exported: {i}", file=sys.stderr)
    names = ", ".join(Path(f).name for f in args.files)
    use_json = args.json or (args.output and args.output.lower().endswith(".json"))
    text = dumps_json(sheet) if use_json else dumps_toml(
        sheet, comment=f"Exported by ngrr {__version__} from {names}"
        + ("" if args.all_params else "\nOnly parameters that differ from ngrr's baseline are listed."))
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
        print(f"wrote {args.output}", file=sys.stderr)
    else:
        sys.stdout.write(text)


def cmd_info(args):
    if _is_preset_file(args.file):
        p = Preset.load(args.file)
        print(f"{p.name}  ({args.file})")
        _print_units(p.units(), p.fixed("Rack"))
        return
    lib = _lib(args)
    sheet = load_sheet(args.file)
    head = sheet.title + (f" - {sheet.artist}" if sheet.artist else "")
    print(head)
    for k in ("album", "year", "guitarist"):
        if sheet.meta.get(k):
            print(f"  {k}: {sheet.meta[k]}")
    for pdef, data in build_sheet(sheet, lib):
        p = Preset(data)
        print(f"\n[{pdef.name}]" + (f"  {pdef.part}" if pdef.part else ""))
        _print_units(p.units(), None)


def _target_label(kids, index, t) -> str:
    at = index.get((t.component_id, t.number))
    if at is None:
        return "?"
    names = {q["id"]: q["name"] for q in params_of(kids[at].block)}
    return f"{kids[at].type} {names.get(t.param, t.param)}"


def _print_units(units, rack, pad: str = ""):
    for i, u in enumerate(units, 1):
        state = {True: "on ", False: "off", None: "   "}[u.enabled]
        tpl = f"  [{u.template}]" if u.template else ""
        if is_container(u.type):
            info = combinator.read(u.block)
            print(f"{pad}  {i:2}. {state} Container" + (f" {info.name!r}" if info.name else ""))
            kids = u.children()
            index = info.child_index()
            for m in info.macros:
                if not (m.targets or not m.default_name or m.button):
                    continue
                val = ("on" if m.value >= 0.5 else "off") if m.button else f"{m.value:.3f}"
                to = ", ".join(_target_label(kids, index, t) for t in m.targets)
                print(f"{pad}         macro {m.slot}: {m.name} = {val}" + (f" -> {to}" if to else ""))
            _print_units(kids, None, pad + "       ")
            continue
        print(f"{pad}  {i:2}. {state} {u.type}{tpl}")
        for k, v in u.params.items():
            print(f"{pad}         {k:<22} {v if isinstance(v, int) else f'{v:.3f}'}")
    if rack:
        print("  Rack: " + ", ".join(f"{k}={v}" for k, v in rack.items()))


def cmd_components(args):
    lib = _lib(args)
    if args.names:
        for n in args.names:
            print(component_markdown(lib.get(n), level=1))
        return
    if args.markdown:
        print(components_markdown(lib))
        return
    for cat, comps in lib.categories().items():
        print(f"{cat}:")
        for c in comps:
            knobs = [p["name"] for p in c.params if p["id"] != "Pwr"]
            print(f"  {c.name}")
            print(f"      {', '.join(knobs)}")
            if c.variants:
                print(f"      setups: {', '.join(sorted(c.variants))}")
    print(f"\n{len(lib.components)} components from: " + ", ".join(str(d) for d in lib.dirs))


def cmd_docs(args):
    if args.topic == "format":
        print(format_guide())
    elif args.topic == "components":
        print(components_markdown(_lib(args)))
    else:
        print(format_guide() + "\n\n" + components_markdown(_lib(args)))


def cmd_prompt(args):
    song = " ".join(args.song) if args.song else "[song, artist, part]"
    print(prompt(_lib(args), song))


def cmd_new(args):
    file = args.output or "song.toml"
    text = NEW_TEMPLATE.format(title=args.title, artist=args.artist, file=file)
    if args.output:
        path = Path(args.output)
        if path.exists() and not args.force:
            raise ValueError(f"{path} exists (use --force to overwrite)")
        path.write_text(text, encoding="utf-8")
        print(f"wrote {path}", file=sys.stderr)
    else:
        sys.stdout.write(text)


def cmd_learn(args):
    lib = _lib(args)
    into = None if args.dry_run else (Path(args.into) if args.into else user_dir())
    before = set(lib.components)
    rep = lib.learn_many([Path(f) for f in args.files], into, replace=args.replace,
                         replace_base=args.replace_base)
    if args.verbose or rep.files <= 5:
        for line in rep.log:
            print(line)
    for f, why in rep.failed[:20]:
        print(f"  ! {f}: {why}", file=sys.stderr)
    if len(rep.failed) > 20:
        print(f"  ! ... and {len(rep.failed) - 20} more unreadable files", file=sys.stderr)
    new = sorted(set(lib.components) - before)
    routing = [n for n in new if lib.components[n].routing]
    print(f"read {rep.files} presets ({len(rep.failed)} unreadable): {len(new)} new components"
          + (f" ({len(routing)} split rack parts)" if routing else "")
          + f", {sum(a for _, a in rep.updated)} new setups for known components")
    if lib.base is None:
        print("note: no empty preset learned yet; 'build' needs one (save an empty rack and learn it)")
    print(f"library: {len(lib.components)} components; "
          + ("dry run, nothing written" if into is None else f"written to {into}"))


def cmd_view(args):
    try:
        from .tui import run, self_test
    except ImportError as ex:          # textual is an optional dependency
        raise ValueError(f"the viewer needs Textual ({ex.name or ex}). "
                         "Install it with: pip install 'ngrr[tui]'") from None
    if args.self_test:
        n = self_test(args.file, _lib(args))
        if n == 0:
            raise ValueError("viewer self-test rendered nothing")
        print(f"viewer OK: rendered {n} rack units")
        return
    run(args.file, _lib(args), watch=not args.no_watch)


# -- parser -----------------------------------------------------------------

def parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="ngrr", description=DESCRIPTION,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", action="version", version=f"ngrr {__version__}")
    ap.add_argument("--library", action="append", metavar="DIR",
                    help="extra library directory (or legacy ngrr_library.json); repeatable")
    ap.add_argument("--no-user-library", action="store_true",
                    help=f"ignore the user library ({user_dir()})")
    sub = ap.add_subparsers(dest="cmd", required=True, metavar="COMMAND")

    p = sub.add_parser("build", help="build .ngrr presets from sheets (TOML/JSON)")
    p.add_argument("files", nargs="+", metavar="SHEET")
    p.add_argument("-o", "--output", help="output directory (default: next to the sheet) or FILE.ngrr")
    p.add_argument("-p", "--preset", action="append", help="only build this preset (repeatable)")
    p.add_argument("--song", action="store_true",
                   help="also build one preset with every part in its own Container (first part on)")
    p.add_argument("--song-only", action="store_true", help="build only that whole-song preset")
    p.add_argument("--random-ids", action="store_true",
                   help="random internal ids instead of ids derived from the definition")
    p.set_defaults(fn=cmd_build)

    p = sub.add_parser("check", help="validate sheets (by building in memory) or .ngrr files")
    p.add_argument("files", nargs="+", metavar="FILE")
    p.set_defaults(fn=cmd_check)

    p = sub.add_parser("export", help="turn .ngrr presets into a sheet (TOML, or JSON)")
    p.add_argument("files", nargs="+", metavar="PRESET.ngrr")
    p.add_argument("-o", "--output", help="write to a file instead of stdout")
    p.add_argument("--json", action="store_true", help="write JSON instead of TOML")
    p.add_argument("--all-params", action="store_true",
                   help="list every parameter, not just those that differ from the baseline")
    p.add_argument("--raw", action="store_true", help="write knobs as 0..1 numbers, never as percentages")
    p.add_argument("--no-library", action="store_true", help="don't compare against the library")
    for k in ("title", "artist", "album", "guitarist"):
        p.add_argument(f"--{k}", default="")
    p.add_argument("--year", type=int)
    p.set_defaults(fn=cmd_export)

    p = sub.add_parser("info", help="summarise a .ngrr preset or a sheet")
    p.add_argument("file")
    p.set_defaults(fn=cmd_info)

    p = sub.add_parser("components", help="list components that can be built")
    p.add_argument("names", nargs="*", metavar="NAME", help="show details for these components")
    p.add_argument("--markdown", action="store_true", help="full reference as Markdown")
    p.set_defaults(fn=cmd_components)

    p = sub.add_parser("docs", help="print documentation (sheet format, component reference)")
    p.add_argument("topic", nargs="?", choices=["format", "components", "all"], default="all")
    p.set_defaults(fn=cmd_docs)

    p = sub.add_parser("prompt", help="print a prompt that teaches an AI to write sheets")
    p.add_argument("song", nargs="*", help="song / artist / part to put in the prompt")
    p.set_defaults(fn=cmd_prompt)

    p = sub.add_parser("new", help="start a new sheet from a template")
    p.add_argument("-o", "--output", help="file to write (default: stdout)")
    p.add_argument("--title", default="My Song")
    p.add_argument("--artist", default="")
    p.add_argument("-f", "--force", action="store_true")
    p.set_defaults(fn=cmd_new)

    p = sub.add_parser("learn", help="learn new components from presets saved in Guitar Rig")
    p.add_argument("files", nargs="+", metavar="PRESET_OR_DIR", help=".ngrr files or folders (scanned recursively)")
    p.add_argument("--into", metavar="DIR", help=f"library directory to write (default: {user_dir()})")
    p.add_argument("--replace", action="store_true", help="overwrite components already known")
    p.add_argument("--replace-base", action="store_true", help="overwrite the stored empty base")
    p.add_argument("-n", "--dry-run", action="store_true", help="report what would be learned, write nothing")
    p.add_argument("-v", "--verbose", action="store_true", help="list every component")
    p.set_defaults(fn=cmd_learn)

    p = sub.add_parser("view", help="interactive terminal viewer (needs ngrr[tui])")
    p.add_argument("file", metavar="SHEET_OR_PRESET")
    p.add_argument("--no-watch", action="store_true", help="don't reload when the file changes")
    p.add_argument("--self-test", action="store_true", help=argparse.SUPPRESS)
    p.set_defaults(fn=cmd_view)
    return ap


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        args.fn(args)
    except (ValueError, KeyError, OSError) as ex:
        sys.exit(f"error: {ex}")
    except BrokenPipeError:
        pass
