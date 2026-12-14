"""Tests of build/release_inputs.sh: which output folders it accepts (--check-out-dir)."""

from __future__ import annotations

import shutil
import subprocess

import pytest

from helpers import ROOT

SCRIPT = ROOT / "build" / "release_inputs.sh"

pytestmark = pytest.mark.skipif(not (shutil.which("bash") and shutil.which("git")), reason="needs bash and git")


def check(out: str | None, cwd) -> subprocess.CompletedProcess:
    args = ["bash", str(SCRIPT), "--check-out-dir"] + ([out] if out is not None else [])
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True)


def test_default_folder(tmp_path):
    # In a copy of the script, so that no earlier build in this checkout changes the outcome
    (tmp_path / "repo" / "build").mkdir(parents=True)
    shutil.copy2(SCRIPT, tmp_path / "repo" / "build")
    script = tmp_path / "repo" / "build" / SCRIPT.name
    result = subprocess.run(["bash", str(script), "--check-out-dir"], cwd=tmp_path, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert result.stdout == f"{tmp_path / 'repo' / 'out' / 'release-inputs'}\n"


def test_relative_to_callers_folder(tmp_path):
    result = check("inputs", tmp_path)
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == str(tmp_path / "inputs")


@pytest.mark.parametrize("out", [".", "..", "/", "build", "build/inputs", "dist", "./tests/../docs"])
def test_refused_in_repository(out):
    result = check(out, ROOT)
    assert result.returncode == 1
    assert "refusing output folder" in result.stderr


def test_refuses_file(tmp_path):
    (tmp_path / "file").write_text("x")
    assert check("file", tmp_path).returncode == 1


def test_refuses_foreign_content(tmp_path):
    (tmp_path / "inputs").mkdir()
    (tmp_path / "inputs" / "notes.txt").write_text("keep me")
    result = check("inputs", tmp_path)
    assert result.returncode == 1 and "no .release-inputs" in result.stderr


def test_accepts_empty_and_earlier_output(tmp_path):
    (tmp_path / "empty").mkdir()
    assert check("empty", tmp_path).returncode == 0
    (tmp_path / "earlier").mkdir()
    (tmp_path / "earlier" / ".release-inputs").write_text("marker")
    (tmp_path / "earlier" / "SHA256SUMS").write_text("x")
    assert check("earlier", tmp_path).returncode == 0


def test_refuses_symlink(tmp_path):
    (tmp_path / "real").mkdir()
    (tmp_path / "link").symlink_to(tmp_path / "real")
    assert check("link", tmp_path).returncode == 1
