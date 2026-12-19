"""``ngrr view``: a terminal viewer for sheets and presets (needs Textual)."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from rich.table import Table
from rich.text import Text
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import (Footer, Header, Label, ListItem, ListView, Markdown, Static,
                             TabbedContent, TabPane)

from .builder import build_sheet, write_presets
from .export import preset_to_def
from .library import Library
from .preset import Preset, RackUnit
from . import combinator
from .sheet import is_container, load_sheet
from .values import knob_to_clock
from .xmlutil import params_of

CATEGORY_COLORS = {
    "Amplifiers": "#e06c4f",
    "Cabinets & Mics": "#c8a464",
    "Distortion": "#f0a030",
    "Dynamics": "#5fb3b3",
    "Modulation": "#7ccf6a",
    "Delay": "#5c9ded",
    "Reverb": "#b48ead",
}


@dataclass
class ViewPreset:
    name: str
    part: str = ""
    description: str = ""
    units: list[RackUnit] = field(default_factory=list)
    defs: list = field(default_factory=list)      # ComponentDefs: which params the sheet sets
    rack: dict = field(default_factory=dict)


@dataclass
class ViewDoc:
    meta: dict
    presets: list[ViewPreset]


def load_view(path: Path, lib: Library) -> ViewDoc:
    if path.suffix.lower() == ".ngrr":
        p = Preset.load(path)
        d = preset_to_def(p, lib, percent=False)
        vp = ViewPreset(name=p.name, units=p.units(), defs=d.components,
                        rack=p.fixed("Rack"))
        return ViewDoc(meta={"title": p.name, "source": str(path)}, presets=[vp])
    sheet = load_sheet(path)
    out = []
    for pdef, data in build_sheet(sheet, lib):
        built = Preset(data)
        out.append(ViewPreset(name=pdef.name, part=pdef.part, description=pdef.description,
                              units=built.units(),
                              defs=pdef.components,
                              rack=built.fixed("Rack")))
    return ViewDoc(meta=dict(sheet.meta), presets=out)


def knob_bar(v: float, width: int = 22, color: str = "cyan") -> Text:
    filled = round(v * width)
    t = Text()
    t.append("━" * filled, style=color)
    t.append("─" * (width - filled), style="grey35")
    return t


def unit_table(u: RackUnit, explicit: set[str], color: str, show_all: bool) -> Table | Text:
    grid = Table.grid(padding=(0, 1))
    grid.add_column(min_width=18)
    grid.add_column()
    grid.add_column(justify="right", min_width=6)
    grid.add_column(justify="right", min_width=5, style="grey50")
    rows = 0
    for name, v in u.params.items():
        mine = name.lower() in explicit
        if not (mine or show_all):
            continue
        rows += 1
        label = Text(name, style="bold" if mine else "grey62")
        if isinstance(v, int):
            mark = Text(("● on" if v else "○ off") if v in (0, 1) else f"[ {v} ]",
                        style=color if v else "grey50")
            grid.add_row(label, mark, "", "")
        else:
            grid.add_row(label, knob_bar(v, color=color if mine else "grey50"),
                         f"{v * 100:.0f}%", knob_to_clock(v))
    if not rows:
        return Text("baseline settings (press a to show all)", style="grey50 italic")
    return grid


class Unit(Static):
    DEFAULT_CSS = """
    Unit { border: round $panel-lighten-2; padding: 0 1; margin: 0 0 1 0; height: auto; }
    Unit.off { opacity: 55%; }
    """


class PresetViewer(App):
    TITLE = "ngrr"
    CSS = """
    #sidebar { width: 34; border-right: vkey $panel-lighten-1; }
    #presets { height: auto; max-height: 50%; }
    #meta { padding: 1 1; color: $text-muted; }
    #rack { padding: 0 1; }
    #heading { padding: 1 0 0 0; text-style: bold; }
    #pdesc { color: $text-muted; padding: 0 0 1 0; }
    #error { color: $error; padding: 1 2; border: heavy $error; display: none; height: auto; }
    #about { padding: 0 2; }
    """
    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("a", "toggle_all", "All params"),
        Binding("b", "build", "Build .ngrr"),
        Binding("r", "reload", "Reload"),
    ]

    def __init__(self, path: Path, lib: Library, watch: bool = True):
        super().__init__()
        self.path, self.lib, self.watch = path, lib, watch
        self.doc: ViewDoc | None = None
        self.show_all = False
        self.current = 0
        self.mtime = 0.0

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal():
            with Vertical(id="sidebar"):
                yield ListView(id="presets")
                yield Static(id="meta")
            with TabbedContent():
                with TabPane("Rack", id="tab-rack"):
                    with VerticalScroll(id="rack"):
                        yield Static(id="error")
                        yield Label(id="heading")
                        yield Static(id="pdesc")
                        yield Vertical(id="units")
                with TabPane("About", id="tab-about"):
                    with VerticalScroll():
                        yield Markdown(id="about")
        yield Footer()

    async def on_mount(self) -> None:
        await self.action_reload()
        if self.watch:
            self.set_interval(1.0, self._poll)

    async def _poll(self) -> None:
        try:
            m = self.path.stat().st_mtime
        except OSError:
            return
        if m != self.mtime:
            await self.action_reload()

    # -- actions
    async def action_reload(self) -> None:
        try:
            self.mtime = self.path.stat().st_mtime
            self.doc = load_view(self.path, self.lib)
        except Exception as ex:            # show any problem and keep watching
            err = self.query_one("#error", Static)
            err.update(Text(f"{self.path.name}\n\n{ex}"))
            err.display = True
            return
        self.query_one("#error", Static).display = False
        meta = self.doc.meta
        self.title = str(meta.get("title") or self.path.name)
        self.sub_title = " · ".join(str(meta[k]) for k in ("artist", "album", "year") if meta.get(k))
        lv = self.query_one("#presets", ListView)
        await lv.clear()
        for p in self.doc.presets:
            await lv.append(ListItem(Label(p.name + (f"\n[dim]{p.part}[/]" if p.part else ""))))
        self.current = min(self.current, len(self.doc.presets) - 1)
        lv.index = self.current
        self._render_meta()
        await self._render_rack()

    def action_toggle_all(self) -> None:
        self.show_all = not self.show_all
        self.run_worker(self._render_rack(), exclusive=True)

    def action_build(self) -> None:
        if self.path.suffix.lower() == ".ngrr":
            self.notify("already a .ngrr preset", severity="warning")
            return
        try:
            results = build_sheet(load_sheet(self.path), self.lib)
            paths = write_presets(results, self.path.resolve().parent)
        except Exception as ex:
            self.notify(str(ex), severity="error", timeout=8)
            return
        self.notify("wrote " + ", ".join(p.name for p in paths), timeout=6)

    def on_list_view_highlighted(self, event: ListView.Highlighted) -> None:
        lv = self.query_one("#presets", ListView)
        if lv.index is not None and lv.index != self.current:
            self.current = lv.index
            self.run_worker(self._render_rack(), exclusive=True)

    # -- rendering
    def _render_meta(self) -> None:
        meta = self.doc.meta
        lines = []
        for k in ("artist", "album", "year", "guitarist", "author"):
            if meta.get(k):
                lines.append(f"[b]{k.title()}[/]  {meta[k]}")
        for k in ("genre", "tags"):
            v = meta.get(k)
            if v:
                lines.append(f"[b]{k.title()}[/]  {', '.join(v) if isinstance(v, list) else v}")
        self.query_one("#meta", Static).update("\n".join(lines))
        about = f"# {meta.get('title', '')}\n\n" + str(meta.get("description", "") or "*No description.*")
        links = meta.get("links") or []
        if links:
            about += "\n\n## Links\n\n" + "\n".join(f"- <{u}>" for u in links)
        self.query_one("#about", Markdown).update(about)

    async def _render_rack(self) -> None:
        if not self.doc or not self.doc.presets:
            return
        p = self.doc.presets[self.current]
        self.query_one("#heading", Label).update(p.name + (f"  ·  {p.part}" if p.part else ""))
        self.query_one("#pdesc", Static).update(p.description)
        box = self.query_one("#units", Vertical)
        await box.remove_children()
        widgets = []
        self._unit_widgets(p.units, p.defs, widgets, "", False)
        if p.rack:
            rk = Unit(Text("  ".join(f"{k}: {v:.2f}" if isinstance(v, float) else f"{k}: {v}"
                                     for k, v in p.rack.items()), style="grey62"))
            rk.border_title = "Rack (master)"
            widgets.append(rk)
        await box.mount_all(widgets)


    def _unit_widgets(self, units, defs, widgets, inside: str, off: bool) -> None:
        for i, u in enumerate(units):
            d = defs[i] if i < len(defs) else None
            comp = self.lib.components.get(u.type)
            cat = comp.category if comp else ""
            color = CATEGORY_COLORS.get(cat, "white")
            state = {True: "● ON", False: "○ OFF", None: ""}[u.enabled]
            if is_container(u.type):
                info = combinator.read(u.block)
                w = Unit(macro_table(u, info, color))
                w.border_title = "[b]Container[/]" + (f" [dim]· {info.name}[/]" if info.name else "")
            else:
                explicit = {k.lower() for k in d.params} if d else set()
                w = Unit(unit_table(u, explicit, color, self.show_all))
                w.border_title = (f"[dim]{inside} ›[/] " if inside else "") + f"[b]{u.type}[/]" \
                    + (f" [dim]· {u.template}[/]" if u.template else "")
            w.border_subtitle = f"{cat}  {state}".strip()
            w.styles.border = ("round", color)
            if inside:
                w.styles.margin = (0, 0, 1, 4)
            if u.enabled is False or off:
                w.add_class("off")
            widgets.append(w)
            if is_container(u.type):
                self._unit_widgets(u.children(), d.components if d else [], widgets,
                                   info.name or "Container", off or u.enabled is False)


def macro_table(u: RackUnit, info, color: str) -> Table | Text:
    kids = u.children()
    index = info.child_index()
    grid = Table.grid(padding=(0, 1))
    grid.add_column(min_width=18)
    grid.add_column()
    grid.add_column(style="grey62")
    for m in info.macros:
        if not (m.targets or not m.default_name or m.button):
            continue
        if m.button:
            val = Text("● on" if m.value >= 0.5 else "○ off", style=color if m.value >= 0.5 else "grey50")
        else:
            val = knob_bar(m.value, width=12, color=color)
        to = []
        for t in m.targets:
            at = index.get((t.component_id, t.number))
            if at is not None:
                names = {q["id"]: q["name"] for q in params_of(kids[at].block)}
                to.append(f"{kids[at].type} {names.get(t.param, t.param)}")
        grid.add_row(Text(m.name, style="bold"), val, "→ " + ", ".join(to) if to else "")
    if not grid.rows:
        return Text(f"{len(kids)} components, no macros", style="grey50 italic")
    return grid


def run(path, lib: Library, watch: bool = True) -> None:
    PresetViewer(Path(path), lib, watch=watch).run()


def self_test(path, lib: Library) -> int:
    """Render a sheet headless and return the number of rack units drawn.

    Used by CI to prove that a frozen binary (PyInstaller, Nuitka) bundled Textual correctly.
    """
    import asyncio

    async def go() -> int:
        app = PresetViewer(Path(path), lib, watch=False)
        async with app.run_test(size=(120, 40)) as pilot:
            await pilot.pause(0.3)
            await pilot.press("a")
            await pilot.pause(0.2)
            app.save_screenshot("ngrr-self-test.svg", path=str(Path.cwd()))
            return len(app.query("Unit"))

    return asyncio.run(go())
