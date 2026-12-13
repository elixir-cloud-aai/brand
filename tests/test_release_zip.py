"""Tests of build/release_zip.py: the brand-kit ZIP of a release."""

from __future__ import annotations

import os
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import release_zip  # noqa: E402


@pytest.fixture
def inputs(tmp_path):
    """A files archive, an overview PDF, a guide and a licence folder."""
    files = tmp_path / "brand-kit-files.zip"
    with zipfile.ZipFile(files, "w") as z:
        z.writestr("logos/", "")
        z.writestr("logos/svg/lockup-day-trimmed.svg", "<svg/>")
        z.writestr("icons/png/grey/32/open.png", b"\x89PNG")
    pdf = tmp_path / "brand-kit.pdf"
    pdf.write_bytes(b"%PDF-1.7")
    readme = tmp_path / "README.md"
    readme.write_text("# Guide\n", encoding="utf-8")
    licenses = tmp_path / "LICENSES"
    licenses.mkdir()
    (licenses / "CC-BY-4.0.txt").write_text("CC BY\n", encoding="utf-8")
    (licenses / "Apache-2.0.txt").write_text("Apache\n", encoding="utf-8")
    return {"files": files, "pdf": pdf, "readme": readme, "licenses": licenses}


def build(inputs, out):
    release_zip.build(inputs["files"], inputs["pdf"], inputs["readme"], inputs["licenses"], out)
    return out


def test_members_in_order(inputs, tmp_path):
    out = build(inputs, tmp_path / "kit.zip")
    with zipfile.ZipFile(out) as z:
        assert z.namelist() == [
            "elixir-on-cloud-brand-kit.pdf",
            "README.md",
            "LICENSES/Apache-2.0.txt",
            "LICENSES/CC-BY-4.0.txt",
            "logos/",
            "logos/svg/lockup-day-trimmed.svg",
            "icons/png/grey/32/open.png",
        ]


@pytest.fixture
def folder(tmp_path):
    """A folder of logo and icon files, as build/release_inputs.sh renders it."""
    root = tmp_path / "brand-kit"
    for name, data in [
        ("icons/svg/grey/open.svg", b"<svg/>"),
        ("icons/png/grey/32/open.png", b"\x89PNG"),
        ("logos/svg/lockup-day-trimmed.svg", b"<svg id='l'/>"),
        ("logos/ico/logomark-day-trimmed.ico", b"\x00\x00\x01\x00"),
    ]:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_bytes(data)
    return root


def test_files_from_folder(inputs, folder, tmp_path):
    inputs["files"] = folder
    out = build(inputs, tmp_path / "kit.zip")
    with zipfile.ZipFile(out) as z:
        assert z.namelist()[4:] == [
            "logos/ico/logomark-day-trimmed.ico",
            "logos/svg/lockup-day-trimmed.svg",
            "icons/png/grey/32/open.png",
            "icons/svg/grey/open.svg",
        ]
        assert z.read("logos/svg/lockup-day-trimmed.svg") == b"<svg id='l'/>"
        assert {i.date_time for i in z.infolist()} == {(1980, 1, 1, 0, 0, 0)}


def test_folder_is_reproducible(inputs, folder, tmp_path):
    inputs["files"] = folder
    a = build(inputs, tmp_path / "a.zip").read_bytes()
    for path in folder.rglob("*"):
        os.utime(path, (1_700_000_000, 1_700_000_000))
    assert build(inputs, tmp_path / "b.zip").read_bytes() == a


@pytest.mark.parametrize("change", ["extra", "missing", "symlink"])
def test_bad_folder(inputs, folder, tmp_path, change):
    if change == "extra":
        (folder / "notes.txt").write_text("x")
    elif change == "missing":
        for path in sorted((folder / "icons").rglob("*"), reverse=True):
            path.rmdir() if path.is_dir() else path.unlink()
        (folder / "icons").rmdir()
    else:
        (folder / "logos" / "link.svg").symlink_to(folder / "logos/svg/lockup-day-trimmed.svg")
    inputs["files"] = folder
    with pytest.raises(release_zip.ReleaseZipError):
        build(inputs, tmp_path / "kit.zip")
    assert list(tmp_path.glob("kit.zip*")) == []


def test_contents_are_the_inputs(inputs, tmp_path):
    out = build(inputs, tmp_path / "kit.zip")
    with zipfile.ZipFile(out) as z:
        assert z.read("elixir-on-cloud-brand-kit.pdf") == b"%PDF-1.7"
        assert z.read("README.md") == b"# Guide\n"
        assert z.read("LICENSES/CC-BY-4.0.txt") == b"CC BY\n"
        assert z.read("icons/png/grey/32/open.png") == b"\x89PNG"


def test_reproducible(inputs, tmp_path):
    a = build(inputs, tmp_path / "a.zip").read_bytes()
    for path in (inputs["pdf"], inputs["readme"], *inputs["licenses"].iterdir()):
        os.utime(path, (1_700_000_000, 1_700_000_000))
    b = build(inputs, tmp_path / "b.zip").read_bytes()
    assert a == b


def test_added_members_have_fixed_timestamp(inputs, tmp_path):
    out = build(inputs, tmp_path / "kit.zip")
    with zipfile.ZipFile(out) as z:
        for name in ("elixir-on-cloud-brand-kit.pdf", "README.md", "LICENSES/CC-BY-4.0.txt"):
            assert z.getinfo(name).date_time == (1980, 1, 1, 0, 0, 0)


def test_corrupt_files_archive(inputs, tmp_path):
    inputs["files"].write_bytes(b"not a zip")
    with pytest.raises(zipfile.BadZipFile):
        build(inputs, tmp_path / "kit.zip")
    assert list(tmp_path.glob("kit.zip*")) == []


def test_missing_pdf_leaves_nothing(inputs, tmp_path):
    inputs["pdf"].unlink()
    with pytest.raises(FileNotFoundError):
        build(inputs, tmp_path / "kit.zip")
    assert list(tmp_path.glob("kit.zip*")) == []


@pytest.mark.parametrize(
    "name",
    ["README.md", "fonts/x.ttf", "../logos/x.svg", "/logos/x.svg", "logos/../x.svg", "logos\\x.svg"],
)
def test_files_archive_holds_only_logos_and_icons(inputs, tmp_path, name):
    with zipfile.ZipFile(inputs["files"], "a") as z:
        z.writestr(name, "x")
    with pytest.raises(release_zip.ReleaseZipError, match="unexpected member"):
        build(inputs, tmp_path / "kit.zip")


def test_files_archive_without_duplicates(inputs, tmp_path):
    with pytest.warns(UserWarning), zipfile.ZipFile(inputs["files"], "a") as z:
        z.writestr("logos/svg/lockup-day-trimmed.svg", "<svg/>")
    with pytest.raises(release_zip.ReleaseZipError, match="duplicate member"):
        build(inputs, tmp_path / "kit.zip")


def test_no_licences(inputs, tmp_path):
    for f in inputs["licenses"].iterdir():
        f.unlink()
    with pytest.raises(release_zip.ReleaseZipError, match="no licence texts"):
        build(inputs, tmp_path / "kit.zip")


def test_command_line(inputs, tmp_path, capsys):
    out = tmp_path / "kit.zip"
    argv = [
        "--files", str(inputs["files"]),
        "--pdf", str(inputs["pdf"]),
        "--readme", str(inputs["readme"]),
        "--licenses", str(inputs["licenses"]),
        "--out", str(out),
    ]  # fmt: skip
    assert release_zip.main(argv) == 0
    assert out.is_file()
    assert str(out) in capsys.readouterr().out


def test_command_line_without_pdf(inputs, tmp_path):
    with pytest.raises(SystemExit) as e:
        release_zip.main(["--files", str(inputs["files"]), "--out", str(tmp_path / "k.zip")])
    assert e.value.code == 2


def test_command_line_error(inputs, tmp_path, capsys):
    argv = ["--files", str(tmp_path / "missing.zip"), "--pdf", str(inputs["pdf"]), "--out", str(tmp_path / "k.zip")]
    assert release_zip.main(argv) == 1
    assert "error:" in capsys.readouterr().err
