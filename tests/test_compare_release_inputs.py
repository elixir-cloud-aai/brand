"""Tests of build/compare_release_inputs.py: comparing two builds of the release inputs."""

from __future__ import annotations

import io
import sys
import zipfile
from pathlib import Path

import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))

import compare_release_inputs as cri  # noqa: E402


def png(size=(10, 10), colour=(0, 0, 0, 255), changes=()) -> bytes:
    """A PNG of one colour, with pixels changed to other colours: changes = [((x, y), rgba)]."""
    im = Image.new("RGBA", size, colour)
    for xy, value in changes:
        im.putpixel(xy, value)
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return buf.getvalue()


def ico(colour=(0, 0, 0, 255), sizes=((16, 16), (32, 32))) -> bytes:
    buf = io.BytesIO()
    Image.new("RGBA", (32, 32), colour).save(buf, format="ICO", sizes=list(sizes))
    return buf.getvalue()


def write_zip(path: Path, members: dict[str, bytes]) -> Path:
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("logos/", "")
        for name, data in members.items():
            z.writestr(name, data)
    return path


def write_folder(path: Path, files: dict[str, bytes]) -> Path:
    path.mkdir()
    for name, data in files.items():
        (path / name).write_bytes(data)
    return path


T = cri.Thresholds()


def test_equal_bytes():
    assert cri.compare_bytes("a.svg", b"<svg/>", b"<svg/>", T).status == "equal"


def test_svg_bytes_must_match():
    result = cri.compare_bytes("a.svg", b"<svg/>", b"<svg />", T)
    assert result.status == "differs" and not result.ok


def test_png_within_thresholds():
    # One pixel of 400 differs, by 255: within a 1 % share, mean 0.16
    a, b = png((20, 20)), png((20, 20), changes=[((0, 0), (255, 0, 0, 255))])
    result = cri.compare_bytes("a.png", a, b, cri.Thresholds(max_mean=0.5, tolerance=32, max_share=0.01))
    assert result.status == "within"
    assert "differing 1/400" in result.details[1] and "max 255" in result.details[1]


def test_png_over_share():
    a, b = png((20, 20)), png((20, 20), changes=[((0, 0), (255, 0, 0, 255))])
    assert cri.compare_bytes("a.png", a, b, cri.Thresholds(max_share=0.001)).status == "differs"


def test_png_small_differences_under_tolerance():
    a, b = png(colour=(100, 100, 100, 255)), png(colour=(110, 100, 100, 255))
    d = cri.pixel_diff(Image.open(io.BytesIO(a)), Image.open(io.BytesIO(b)), 32)
    assert (d.max_diff, d.differing, d.over_tolerance) == (10, 100, 0)
    assert d.mean_diff == pytest.approx(2.5)


def test_png_over_mean():
    a, b = png(colour=(100, 100, 100, 255)), png(colour=(110, 100, 100, 255))
    assert cri.compare_bytes("a.png", a, b, cri.Thresholds(max_mean=2.0)).status == "differs"


def test_png_size_differs():
    result = cri.compare_bytes("a.png", png((10, 10)), png((10, 11)), T)
    assert result.status == "differs" and "size 10x10 vs 10x11" in result.details[1]


def test_ico_same_pixels_other_bytes():
    a = ico()
    b = a + b"\x00"  # other bytes, same images
    result = cri.compare_bytes("a.ico", a, b, T)
    assert result.status == "within" and result.details[0] == "bytes differ"


def test_ico_other_sizes():
    assert cri.compare_bytes("a.ico", ico(), ico(sizes=((16, 16),)), T).status == "differs"


def test_ico_other_pixels():
    assert cri.compare_bytes("a.ico", ico(), ico(colour=(255, 255, 255, 255)), T).status == "differs"


def test_unreadable_image():
    assert cri.compare_bytes("a.png", png(), b"not a png", T).status == "differs"


def test_missing_and_extra():
    results = cri.compare_sets({"a.svg": b"1", "b.svg": b"2"}, {"b.svg": b"2", "c.svg": b"3"}, T)
    assert [(r.name, r.status) for r in results] == [("a.svg", "missing"), ("c.svg", "extra"), ("b.svg", "equal")]


def test_command_line_equal(tmp_path, capsys):
    members = {"logos/svg/a.svg": b"<svg/>", "logos/png/a.png": png()}
    za = write_zip(tmp_path / "a.zip", members)
    zb = write_zip(tmp_path / "b.zip", members)
    pa = write_folder(tmp_path / "pa", {"p.png": png()})
    pb = write_folder(tmp_path / "pb", {"p.png": png()})
    assert cri.main(["--zip", str(za), str(zb), "--previews", str(pa), str(pb)]) == 0
    out = capsys.readouterr().out
    assert "2 files" in out and "within the thresholds" in out


def test_command_line_differences(tmp_path, capsys):
    za = write_zip(tmp_path / "a.zip", {"logos/svg/a.svg": b"<svg/>", "README.md": b"a"})
    zb = write_zip(tmp_path / "b.zip", {"logos/svg/a.svg": b"<svg />", "LICENSES/x.txt": b"x"})
    pa = write_folder(tmp_path / "pa", {"p.png": png()})
    pb = write_folder(tmp_path / "pb", {"p.png": png(colour=(255, 255, 255, 255))})
    assert cri.main(["--zip", str(za), str(zb), "--previews", str(pa), str(pb)]) == 1
    out = capsys.readouterr().out
    for text in ("MISSING  README.md", "EXTRA    LICENSES/x.txt", "DIFFERS  logos/svg/a.svg", "DIFFERS  p.png"):
        assert text in out
    assert "4 over the thresholds" in out


def test_command_line_bad_input(tmp_path, capsys):
    bad = tmp_path / "bad.zip"
    bad.write_bytes(b"not a zip")
    folder = write_folder(tmp_path / "p", {})
    assert cri.main(["--zip", str(bad), str(bad), "--previews", str(folder), str(folder)]) == 2
    assert "error:" in capsys.readouterr().err


def test_command_line_bad_tolerance(tmp_path):
    with pytest.raises(SystemExit) as e:
        cri.main(["--zip", "a", "b", "--previews", "c", "d", "--tolerance", "300"])
    assert e.value.code == 2
