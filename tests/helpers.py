"""Constants the tests share: the release's files from dist/ and the built previews."""

from __future__ import annotations

from pathlib import Path

from previews import PREVIEWS

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"

# The PDFs a release attaches from dist/ as they are; the release workflow builds the other assets
# (the brand-kit ZIP and the previews, build/release_inputs.sh). Keep in sync with
# `.github/workflows/release.yml`
PDFS = [
    "elixir-on-cloud-brand-kit.pdf",
    "elixir-on-cloud-flyer-a5.pdf",
    "elixir-on-cloud-poster-a0.pdf",
    "elixir-on-cloud-deck.pdf",
]

__all__ = ["DIST", "PDFS", "PREVIEWS", "ROOT"]
