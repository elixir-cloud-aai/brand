"""Tests of CITATION.cff: the metadata that Zenodo archives each release with."""

from __future__ import annotations

from pathlib import Path

import yaml

CITATION = Path(__file__).resolve().parents[1] / "CITATION.cff"

# Licences that Zenodo accepts as `license` of CITATION.cff: one SPDX id, as a
# single string (a list passes cffconvert, but Zenodo rejects it with "license:
# Not a valid string", which left release 1.0.0 without a DOI). Designs and
# texts are CC BY 4.0; the abstract names the other licences
ZENODO_LICENSES = {"CC-BY-4.0", "Apache-2.0"}


def citation() -> dict:
    with CITATION.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def test_license_is_a_single_string():
    assert isinstance(citation()["license"], str)


def test_license_is_accepted_by_zenodo():
    license_ = citation()["license"]
    assert isinstance(license_, str) and license_ in ZENODO_LICENSES


def test_version_and_date_are_strings():
    data = citation()
    # Unquoted, YAML would read `1.10` as a number and the date as a date
    assert isinstance(data["version"], str)
    assert isinstance(data["date-released"], str)
