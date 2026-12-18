import tomllib
from pathlib import Path

import pytest

from conftest import EXAMPLES, ROOT
from ngrr.cli import main
from ngrr.library import Library
from ngrr.reference import components_markdown


def test_build_and_check(tmp_path, capsys):
    main(["build", str(EXAMPLES / "pink-floyd-shine-on-you-crazy-diamond.toml"), "-o", str(tmp_path)])
    files = sorted(p.name for p in tmp_path.glob("*.ngrr"))
    assert files == ["Shine On - Intro.ngrr", "Shine On - Lead.ngrr", "Shine On - Verse.ngrr"]
    main(["check", *map(str, tmp_path.glob("*.ngrr"))])
    main(["export", str(tmp_path / "Shine On - Lead.ngrr"), "-o", str(tmp_path / "lead.toml")])
    assert tomllib.loads((tmp_path / "lead.toml").read_text())["preset"][0]["name"] == "Shine On - Lead"


def test_single_file_output(tmp_path):
    out = tmp_path / "x.ngrr"
    main(["build", str(EXAMPLES / "santana-europa.toml"), "-o", str(out)])
    assert out.exists()
    with pytest.raises(SystemExit):
        main(["build", str(EXAMPLES / "pink-floyd-shine-on-you-crazy-diamond.toml"), "-o", str(out)])


def test_new_template_builds(tmp_path):
    f = tmp_path / "new.toml"
    main(["new", "--title", "Song", "-o", str(f)])
    main(["check", str(f)])


def test_check_reports_errors(tmp_path, capsys):
    f = tmp_path / "bad.toml"
    f.write_text('[[preset]]\nname="x"\n[[preset.component]]\ntype="Big Fuz"\n')
    with pytest.raises(SystemExit):
        main(["check", str(f)])
    assert "did you mean 'Big Fuzz'" in capsys.readouterr().err


def test_prompt_mentions_components(capsys):
    main(["prompt", "Comfortably", "Numb"])
    out = capsys.readouterr().out
    assert "Comfortably Numb" in out and "## High White" in out and "[[preset]]" in out


def test_components_doc_is_current():
    """docs/components.md is generated: run `ngrr docs components > docs/components.md`."""
    current = (ROOT / "docs" / "components.md").read_text()
    assert current.strip() == components_markdown(Library.load(user=False)).strip()
