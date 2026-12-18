import asyncio

import pytest

from conftest import EXAMPLES

pytest.importorskip("textual")


def test_viewer_smoke(lib, tmp_path):
    from ngrr.tui import PresetViewer

    async def run():
        app = PresetViewer(EXAMPLES / "pink-floyd-shine-on-you-crazy-diamond.toml", lib, watch=False)
        async with app.run_test(size=(120, 40)) as pilot:
            await pilot.pause(0.2)
            assert len(app.query("Unit")) == 9           # 8 components + rack
            await pilot.press("down", "down")
            await pilot.pause(0.2)
            assert len(app.query("Unit")) == 10
            await pilot.press("a")
            await pilot.pause(0.2)

    asyncio.run(run())


def test_viewer_shows_errors(lib, tmp_path):
    from textual.widgets import Static

    from ngrr.tui import PresetViewer
    bad = tmp_path / "bad.toml"
    bad.write_text("[[preset]]\nname = 'x'\n[[preset.component]]\ntype = 'Nope'\n")

    async def run():
        app = PresetViewer(bad, lib, watch=False)
        async with app.run_test() as pilot:
            await pilot.pause(0.2)
            assert app.query_one("#error", Static).display

    asyncio.run(run())
