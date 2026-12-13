"""Tests of build/logopaths.py: path resolution, errors and the command line."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import logopaths  # noqa: E402

MANIFEST = """
[svg."own/logo.svg"]
path = "logo.svg"
owner = "ELIXIR"
source = "this repository"
own = true

[svg."tech/thing.svg"]
path = "tech/thing.svg"
owner = "Thing Inc."
source = "https://example.org"

[template."slides"]
path = "elixir/templates/slides.pptx"
owner = "ELIXIR"
source = "https://example.org"
env = "EOC_TEST_TEMPLATE"
own = true
"""


@pytest.fixture
def manifest(tmp_path, monkeypatch):
    """Use a small manifest and an empty own-logo folder; clear the settings."""

    def use(text: str = MANIFEST) -> Path:
        path = tmp_path / "logos.toml"
        path.write_text(text, encoding="utf-8")
        monkeypatch.setattr(logopaths, "MANIFEST", path)
        logopaths.manifest.cache_clear()
        return path

    monkeypatch.setattr(logopaths, "OWN_LOGOS", tmp_path / "own")
    monkeypatch.delenv("EOC_LOGO_DIR", raising=False)
    monkeypatch.delenv("EOC_TEST_TEMPLATE", raising=False)
    monkeypatch.delenv("EOC_OWN_LOGOS_ONLY", raising=False)
    use()
    yield use
    logopaths.manifest.cache_clear()


def test_default_logo_dir(manifest):
    assert logopaths.logo_dir() == Path(logopaths.DEFAULT_LOGO_DIR).expanduser()


def test_empty_logo_dir_setting_uses_default(manifest, monkeypatch):
    monkeypatch.setenv("EOC_LOGO_DIR", "")
    assert logopaths.logo_dir() == Path(logopaths.DEFAULT_LOGO_DIR).expanduser()


def test_logo_dir_setting_expands_home(manifest, monkeypatch, tmp_path):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("EOC_LOGO_DIR", "~/logos")
    assert logopaths.logo_dir() == tmp_path / "logos"


def test_third_party_logo_from_logo_dir(manifest, monkeypatch, tmp_path):
    monkeypatch.setenv("EOC_LOGO_DIR", str(tmp_path / "lib"))
    path = logopaths.resolve("svg", "tech/thing.svg", must_exist=False)
    assert path == tmp_path / "lib" / "tech/thing.svg"


def test_own_logo_ignores_logo_dir(manifest, monkeypatch, tmp_path):
    monkeypatch.setenv("EOC_LOGO_DIR", str(tmp_path / "lib"))
    assert logopaths.resolve("svg", "own/logo.svg", must_exist=False) == tmp_path / "own" / "logo.svg"


def test_env_override_wins_over_own(manifest, monkeypatch, tmp_path):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("EOC_TEST_TEMPLATE", "~/my.pptx")
    assert logopaths.resolve("template", "slides", must_exist=False) == tmp_path / "my.pptx"


def test_empty_env_override_is_ignored(manifest, monkeypatch, tmp_path):
    monkeypatch.setenv("EOC_TEST_TEMPLATE", "")
    path = logopaths.resolve("template", "slides", must_exist=False)
    assert path == tmp_path / "own" / "elixir/templates/slides.pptx"


def test_missing_third_party_logo_names_the_setting(manifest, monkeypatch, tmp_path):
    monkeypatch.setenv("EOC_LOGO_DIR", str(tmp_path / "lib"))
    with pytest.raises(FileNotFoundError, match=r"set EOC_LOGO_DIR to the logo folder"):
        logopaths.svg("tech/thing.svg")


def test_missing_own_logo_points_to_repository(manifest):
    with pytest.raises(FileNotFoundError, match=r"our own logos are in logos/"):
        logopaths.svg("own/logo.svg")


def test_existing_file_resolves(manifest, monkeypatch, tmp_path):
    (tmp_path / "lib" / "tech").mkdir(parents=True)
    (tmp_path / "lib" / "tech" / "thing.svg").write_text("<svg/>")
    monkeypatch.setenv("EOC_LOGO_DIR", str(tmp_path / "lib"))
    assert logopaths.svg("tech/thing.svg").is_file()


def test_own_logos_only_refuses_third_party(manifest, monkeypatch, tmp_path):
    monkeypatch.setenv("EOC_OWN_LOGOS_ONLY", "1")
    monkeypatch.setenv("EOC_LOGO_DIR", str(tmp_path / "lib"))
    with pytest.raises(logopaths.ThirdPartyLogoError, match=r"tech/thing\.svg"):
        logopaths.resolve("svg", "tech/thing.svg", must_exist=False)


def test_own_logos_only_refuses_env_override(manifest, monkeypatch, tmp_path):
    monkeypatch.setenv("EOC_OWN_LOGOS_ONLY", "1")
    monkeypatch.setenv("EOC_TEST_TEMPLATE", str(tmp_path / "my.pptx"))
    with pytest.raises(logopaths.ThirdPartyLogoError):
        logopaths.resolve("template", "slides", must_exist=False)


def test_own_logos_only_allows_own(manifest, monkeypatch, tmp_path):
    monkeypatch.setenv("EOC_OWN_LOGOS_ONLY", "1")
    assert logopaths.resolve("svg", "own/logo.svg", must_exist=False) == tmp_path / "own" / "logo.svg"


def test_unknown_key(manifest):
    with pytest.raises(KeyError, match=r"'nope.svg' is not in"):
        logopaths.resolve("svg", "nope.svg")


def test_check_reports_missing_files(manifest, monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("EOC_LOGO_DIR", str(tmp_path / "lib"))
    assert logopaths.main(["check"]) == 1
    assert "0 present, 3 missing" in capsys.readouterr().out


def test_validate_accepts_good_manifest(manifest, tmp_path, capsys):
    (tmp_path / "own").mkdir()
    (tmp_path / "own" / "logo.svg").write_text("<svg/>")
    (tmp_path / "own" / "elixir/templates").mkdir(parents=True)
    (tmp_path / "own" / "elixir/templates/slides.pptx").write_bytes(b"x")
    assert logopaths.main(["validate"]) == 0
    assert "0 invalid" in capsys.readouterr().out


@pytest.mark.parametrize(
    "entry",
    [
        'path = "/abs/thing.svg"\nowner = "X"\nsource = "Y"',
        'path = "~/thing.svg"\nowner = "X"\nsource = "Y"',
        'path = "../thing.svg"\nowner = "X"\nsource = "Y"',
        'path = "thing.svg"\nsource = "Y"',
        'path = "thing.svg"\nowner = "X"',
        'owner = "X"\nsource = "Y"',
        'path = "missing.svg"\nowner = "X"\nsource = "Y"\nown = true',
        'path = 5\nowner = "X"\nsource = "Y"',
        'path = ["a.svg"]\nowner = "X"\nsource = "Y"',
    ],
    ids=[
        "absolute",
        "home",
        "parent",
        "no-owner",
        "no-source",
        "no-path",
        "own-missing",
        "path-number",
        "path-list",
    ],
)
def test_validate_rejects_bad_entries(manifest, capsys, entry):
    manifest(f'[svg."bad.svg"]\n{entry}\n')
    assert logopaths.main(["validate"]) == 1
    assert "bad.svg" in capsys.readouterr().out


def test_validate_rejects_unknown_table(manifest, capsys):
    manifest('[svgs."typo.svg"]\npath = "typo.svg"\nowner = "X"\nsource = "Y"\n')
    assert logopaths.main(["validate"]) == 1
    assert "svgs" in capsys.readouterr().out


@pytest.mark.parametrize(
    "text",
    ['svg = "oops"\n', 'svg = ["a.svg"]\n', '[svg]\n"bad.svg" = "oops"\n'],
    ids=["table-string", "table-list", "entry-string"],
)
def test_validate_rejects_non_mappings(manifest, capsys, text):
    manifest(text)
    assert logopaths.main(["validate"]) == 1
    assert "svg" in capsys.readouterr().out


def test_validate_rejects_non_string_env(manifest, capsys):
    manifest('[svg."bad.svg"]\npath = "bad.svg"\nowner = "X"\nsource = "Y"\nenv = 5\n')
    assert logopaths.main(["validate"]) == 1
    assert "env" in capsys.readouterr().out
