# Contributing to the brand repository

The organisation's [contributing guide](https://github.com/elixir-cloud-aai/.github/blob/main/CONTRIBUTING.md)
applies; this page adds what is specific to this repository.

## Setup

```sh
uv sync
uv run pre-commit install
export EOC_LOGO_DIR=/path/to/logos   # the logo folder (maintainers only), see README.md, "Building"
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
uv run pre-commit run --all-files          # ruff, REUSE, Markdown, workflows, secrets, file checks
uv run pytest                              # unit tests (tests/)
uv run python build/logopaths.py validate  # the logo manifest: fields, relative paths, own logos
uv run python build/logopaths.py check     # all logo files present (needs the logo folder)
```

CI runs all of them except `check`.

## Releases

There is no release workflow: the release assets need the third-party logos, which are not in
this repository, and the PDFs are the reviewed files.

1. A release pull request sets `version` and `date-released` in `CITATION.cff`, the version in
   `pyproject.toml`, the entry in `CHANGELOG.md` (date and the placeholder `<squash-commit>`), the
   final PDFs in `dist/` (README.md, "Producing `dist/`") and the curated notes
   `docs/releases/<version>.md`.
2. After the squash merge, a release-prep pull request (feather lane) replaces `<squash-commit>`
   in `CHANGELOG.md` with the SHA of that squash commit.
3. A maintainer pushes a signed tag `v<version>` on the squash commit of the release-prep pull
   request (the last commit of the release) and creates the GitHub
   release with the notes and the assets: the PDFs of `dist/`, the brand-kit ZIP and the PNG
   previews.

Zenodo archives each published release once its GitHub integration is switched on.

The brand-kit ZIP carries a copy of `README.md` as its brand guide; links in it that point into
this repository (for example `build/`, `fonts/`, `wording.md`) don't resolve inside the ZIP. This
is accepted: the guide names the repository, where they do.
