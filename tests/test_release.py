"""Tests of the release metadata: the workflow's asset lists, the versions and the deck PDF."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tomllib

import pytest
import yaml

from helpers import PDFS, PREVIEWS, ROOT

WORKFLOW = ROOT / ".github" / "workflows" / "release.yml"
# Where publish puts the inputs that prepare built (build/release_inputs.sh)
BUILT = "release-inputs"
DECK = ROOT / "dist" / "elixir-on-cloud-deck.pdf"
VERSION = re.compile(r"\d+\.\d+\.\d+")


def publish_step(name: str) -> dict:
    with WORKFLOW.open(encoding="utf-8") as f:
        workflow = yaml.safe_load(f)
    for step in workflow["jobs"]["publish"]["steps"]:
        if step.get("name") == name:
            return step
    raise AssertionError(f"no step {name!r} in the publish job")


def lines(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]


def test_assets_attested_and_expected():
    """The release's assets, the attested files, the PDFs of dist/ and the built inputs agree."""
    built = [f"{BUILT}/elixir-on-cloud-brand-kit.zip", *(f"{BUILT}/previews/{p.name}" for p in PREVIEWS)]
    expected = sorted([*(f"dist/{p}" for p in PDFS), *built])
    assets = lines(publish_step("Create release")["with"]["assets"])
    attested = lines(publish_step("Attest release assets")["with"]["subject-path"])
    assert sorted(assets) == expected
    assert sorted(attested) == expected
    assert len(set(assets)) == len(assets)


def versions() -> dict[str, str]:
    with (ROOT / "pyproject.toml").open("rb") as f:
        package = tomllib.load(f)["project"]["version"]
    with (ROOT / "CITATION.cff").open(encoding="utf-8") as f:
        citation = yaml.safe_load(f)["version"]
    notes = max(
        (p.stem for p in (ROOT / "docs" / "releases").glob("*.md") if VERSION.fullmatch(p.stem)),
        key=lambda v: tuple(int(x) for x in v.split(".")),
    )
    changelog = re.search(r"^## (\S+)$", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"), re.M).group(1)
    return {"pyproject.toml": package, "CITATION.cff": citation, "docs/releases": notes, "CHANGELOG.md": changelog}


def test_versions_agree():
    found = versions()
    assert VERSION.fullmatch(found["pyproject.toml"]), found
    assert len(set(found.values())) == 1, found


def test_deck_pdf_is_the_release_export():
    """Title, page count and no placeholder or hidden slide (README.md, "Slide template").

    Needs Poppler (pdfinfo, pdftotext): skipped locally without it, but fails on CI (env var CI
    set), where it guards the release.
    """
    if not (shutil.which("pdfinfo") and shutil.which("pdftotext")):
        if os.environ.get("CI"):
            pytest.fail("pdfinfo and pdftotext (Poppler) are missing: install poppler-utils")
        pytest.skip("needs Poppler (pdfinfo, pdftotext)")
    info = subprocess.run(["pdfinfo", str(DECK)], capture_output=True, text=True, check=True).stdout
    assert re.search(r"^Title:\s+ELIXIR On-Cloud slide deck$", info, re.M), info
    assert re.search(r"^Pages:\s+14$", info, re.M), info
    text = subprocess.run(["pdftotext", str(DECK), "-"], capture_output=True, text=True, check=True).stdout
    for placeholder in ("Live demo", "Speaker name", "Event · date"):
        assert placeholder not in text


def test_ci_uploads_release_inputs_only_after_success():
    """A failed build must not leave an artifact named like a good one (partial files)."""
    ci = yaml.safe_load((ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8"))
    steps = ci["jobs"]["release-inputs"]["steps"]
    uploads = {s["with"]["name"]: s.get("if", "success()") for s in steps if "upload-artifact" in s.get("uses", "")}
    assert uploads["release-inputs"] in ("success()", "${{ success() }}")
    assert "failure()" in uploads["release-inputs-failed"]
