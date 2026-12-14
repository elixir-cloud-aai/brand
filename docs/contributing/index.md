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
- Build output (`out/`) is not committed; the final PDFs go into `dist/` with the release pull
  request (README.md, "Producing `dist/`"). The release workflow builds the brand-kit ZIP and the
  PNG previews from the tagged commit (README.md, "Release inputs"); CI builds them on every pull
  request (artifact `release-inputs`; `release-inputs-failed` after a failed build).
- A change of the build scripts that should not change the designs keeps the SVG outputs byte for
  byte: build before and after the change and compare `out/*.svg`.

## Checks

```sh
uv run pre-commit run --all-files          # ruff, REUSE, Markdown, workflows, secrets, file checks
uv run pytest                              # unit tests (tests/)
uv run python build/logopaths.py validate  # the logo manifest: fields, relative paths, own logos
uv run python build/logopaths.py check     # all logo files present (needs the logo folder)
```

CI runs all of them except `check`. The tests also check that the versions agree
(`pyproject.toml`, `CITATION.cff`, the newest `docs/releases/` notes and the top `CHANGELOG.md`
entry) and that the release workflow attaches and attests the files that `tests/test_dist.py`
expects. The check of the deck PDF (title, 14 pages, no placeholder slide) needs Poppler
(`pdfinfo`, `pdftotext`): locally it is skipped without it (`uv run pytest -rs` shows skips); on
CI (environment variable `CI` set) it fails without it, and the CI and release workflows install
`poppler-utils`.

## Releases

The release workflow (`.github/workflows/release.yml`) publishes each release from a signed
version tag, with the organisation's shared `check-release` and `publish-release` actions. Every
asset comes from the tagged commit: the PDFs of `dist/` as they are (they must be the reviewed
files before the tag), and the brand-kit ZIP and the PNG previews, which the workflow builds with
`build/release_inputs.sh` (README.md, "Release inputs").

1. A **release pull request** into `dev` sets `version` and `date-released` in `CITATION.cff`
   (`license` stays a single SPDX id: Zenodo rejects lists), the version in `pyproject.toml`, the
   entry in `CHANGELOG.md` (date and the placeholder `<squash-commit>`), the PDFs in `dist/`
   (README.md, "Producing `dist/`") and the curated notes `docs/releases/<version>.md`, in the
   format of the
   [`publish-release` action](https://github.com/elixir-cloud-aai/.github/tree/main/actions/publish-release)
   (intro, then `## Features`, `## Fixes`, `## Documentation`, `## Maintenance` and so on; no
   relative links).
2. After its squash merge, a **release-prep pull request** (feather lane) replaces
   `<squash-commit>` in `CHANGELOG.md` with the SHA of that squash commit and sets
   `date-released` in `CITATION.cff` and the date of the `CHANGELOG.md` entry to the day of the
   tag. The squash commit of the release-prep pull request is the **release commit**; wait until
   CI passed for its push to `dev`.
3. A maintainer moves **`main`** forward to the release commit, a fast-forward (the `main`
   ruleset lets only its bypass list update the branch):

   ```sh
   git fetch origin
   git push origin <release-commit>:main
   ```

4. The maintainer pushes a **signed, annotated tag** `v<version>` on the release commit:

   ```sh
   git tag -s v<version> -m v<version> <release-commit>
   git push origin v<version>
   ```

5. The tag starts the release workflow. `prepare` checks the tag (annotated, signature verified
   by GitHub, on `main`, CI passed for the commit on `dev`), the versions in `CITATION.cff` and
   `pyproject.toml`, the curated notes, the `release` environment (see below), the citation
   metadata as Zenodo needs it and the PDFs in `dist/`, then builds the brand-kit ZIP and the
   previews (`build/release_inputs.sh`, pinned tools) and checks them. `publish`
   checks that the files it downloads are those `prepare` built (by checksum), waits for
   **approval in the `release` environment** (Actions run, "Review deployments"), then creates the
   release with the curated notes, GitHub's generated notes and the assets: the PDFs of `dist/`,
   the brand-kit ZIP and the PNG previews. Before that, it attests each asset's build provenance
   (GitHub artifact attestations, signed with Sigstore).
6. Check the attestations of the published files, for example:

   ```sh
   gh release download v<version> --repo elixir-cloud-aai/brand --dir v<version>
   for f in v<version>/*; do
     gh attestation verify "$f" --repo elixir-cloud-aai/brand \
       --signer-workflow elixir-cloud-aai/brand/.github/workflows/release.yml
   done
   ```

**The `release` environment** must exist with a required reviewer and a deployment policy that
allows only tags `v*`; `prepare` fails otherwise, because GitHub creates an environment that a job
names but that doesn't exist, without any protection. The approval guards the workflow's path
against accidents (a release waits for the maintainer); it doesn't stop people with write access
to the repository, who can change the workflows.

Releases and release tags are immutable: a release that fails after its tag needs a new patch
version through the same steps (tags can't be moved). If a job fails before the release is
published, re-run only the failed jobs. Zenodo archives each published release (with a DOI) from the
citation metadata of the tagged commit.

The brand-kit ZIP carries a copy of `README.md` as its brand guide; links in it that point into
this repository (for example `build/`, `fonts/`, `wording.md`) don't resolve inside the ZIP. This
is accepted: the guide names the repository, where they do.
