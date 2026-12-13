# Contributing to the brand repository

The organisation's [contributing guide](https://github.com/elixir-cloud-aai/.github/blob/main/CONTRIBUTING.md)
applies; this page adds what is specific to this repository.

## Setup

```sh
uv sync
uv run pre-commit install
export EOC_LOGO_DIR=~/Work/shared/logos   # the logo folder, see README.md, "Building"
```

## Rules

- Words come from [`wording.md`](../../wording.md) only: change the wording sheet first, then
  the constants in `build/` that quote it.
- Third-party logos never go into this repository. A new logo goes into the logo folder with its
  source note, and gets an entry in [`build/logos.toml`](../../build/logos.toml) with its owner
  and source; then `build/bbox.sh` measures its drawn area.
- Build output (`out/`) is not committed; the final PDFs of a release go into `dist/` with its
  release-prep pull request.
- A change of the build scripts that should not change the designs keeps the SVG outputs byte for
  byte: build before and after the change and compare `out/*.svg`.

## Checks

```sh
uv run pre-commit run --all-files   # ruff, REUSE, Markdown, workflows, secrets, file checks
.venv/bin/python build/logopaths.py check
```

## Releases

There is no release workflow: the release assets need the third-party logos, which are not in
this repository, and the PDFs are the reviewed files. A release-prep pull request sets `version`
and `date-released` in `CITATION.cff`, the version in `pyproject.toml`, the entry in
`CHANGELOG.md`, the final PDFs in `dist/` and the curated notes `docs/releases/<version>.md`; a
maintainer pushes a signed tag `v<version>` on the merged release commit and creates the GitHub
release with the notes and the assets (the PDFs of `dist/`, the brand-kit
ZIP and the PNG previews). Zenodo archives each published release.
