<!-- markdownlint-disable MD033 MD041 -- logo first; <picture> for dark mode -->
<a href="https://elixir-on.cloud/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="logos/logo_elixir_on_cloud_lockup_night.svg">
    <img src="logos/logo_elixir_on_cloud_lockup.svg" alt="ELIXIR On-Cloud" width="360">
  </picture>
</a>
<!-- markdownlint-enable MD033 MD041 -->

# ELIXIR On-Cloud brand

[![Licence: designs and texts][badge-license-cc]][badge-url-license-cc]
[![Licence: build scripts][badge-license-apache]][badge-url-license-apache]
[![Build_status][badge-build-status]][badge-url-build-status]
[![GitHub_tag][badge-github-tag]][badge-url-github-tag]
[![DOI][badge-doi]][badge-url-doi]

The brand of [ELIXIR On-Cloud](https://elixir-on.cloud/): the brand guide below, our logos, icons,
fonts and wording, and the scripts that build the brand kit, the flyer, the poster and the slide
deck from them. The final PDFs are in [`dist/`](dist/); each [release][releases] also carries the
brand-kit ZIP with every logo and icon as SVG and PNG (logomarks also as ICO), and PNG previews.

The ELIXIR On-Cloud logos are trademarks of ELIXIR: use them unchanged to refer to ELIXIR
On-Cloud; other uses need ELIXIR's permission (see [Licences](#licences)).

## Contents

| Path | What |
|---|---|
| [`dist/`](dist/) | Final PDFs: brand kit, flyer (A5, front and back), poster (A0), slide deck |
| [`logos/`](logos/) | ELIXIR On-Cloud logos (SVG masters): lockup, wordmark, logomark; day, night, mono |
| [`icons/`](icons/) | Icon set (SVG), one folder per palette colour |
| [`fonts/`](fonts/) | Fonts the builds measure and draw text with, with their licences (SIL OFL 1.1) |
| [`wording.md`](wording.md) | Every word of the flyer, poster and deck: the single source |
| [`build/`](build/) | Build scripts (Python, shell) and the logo manifest [`build/logos.toml`](build/logos.toml) |
| [`data/`](data/) | Country outlines for the map ([Natural Earth](https://www.naturalearthdata.com/), public domain) |
| [`tests/`](tests/) | Unit tests (pytest) |
| [`docs/releases/`](docs/releases/) | Curated release notes |

## Brand guide

Some paths in this guide are only in the brand-kit ZIP of a release
(`elixir-on-cloud-brand-kit.zip`) and are marked "in the release ZIP"; in this repository, the
logos are `logos/*.svg` and the icons `icons/<colour>/*.svg`.

### Principles

- **Less text, more signal.** Every word earns its place; no full sentences except mission and vision.
- **ELIXIR first.** Follows the ELIXIR Brand Guidelines 2025 and Style Guide (May 2025); our own
  additions (teal, icons, pattern use) fill gaps only.
- **Dark for attention, light for content.** Royal-blue areas carry identity, mission and calls to
  action; paper areas carry content. Partner and integration logos always sit on light areas.
- **Never crowded.** Generous margins; one idea per box.

### Colours

| Name | Hex | Role |
|---|---|---|
| Royal blue | `#023452` | headings, dark areas, Trust category |
| Royal deep | `#012538` | gradient end on dark areas |
| Grey | `#4D4848` | body text |
| Orange | `#F47D20` | action, highlights, figures; never small text |
| Teal | `#2AABBF` | federation, Compute category, links and arrows |
| Olive | `#BEBF32` | sparingly (ELIXIR accent) |
| Paper | `#FAF9F6` | light content areas (ELIXIR template background) |
| Tint | `#EEF2F4` | cards on paper |
| Muted | `#8A9BA6` | captions on paper |
| Muted on dark | `#9FB6C6` | captions on royal blue |

Toolkit categories: Compute = teal, Tools and data = orange, Trust = royal blue.
The ELIXIR On-Cloud logo keeps its own colours (orange `#F17C21`, grey, teal); never recolour it.

### Type

Open Sans for print and slides (ELIXIR rule). Further sets, all open licence and on Google Fonts:

| Family | Use |
|---|---|
| Lato | web: landing page, docs, portal (landing-page#242) |
| Merriweather | secondary, rarely, to make a point (a quote, a pull line); never body text |
| Noto Sans Mono | code, commands, endpoints, identifiers in technical material |
| Patrick Hand | handwriting: persona speech bubbles (flyer, poster); rarely, hand notes on a diagram or slide |

Font files in `fonts/` and what the builds use them for:

| File | Family | Role |
|---|---|---|
| `OpenSans-Light.ttf`, `-Regular`, `-SemiBold`, `-Bold`, `-ExtraBold`, `-Italic` | Open Sans | text measurement (`build/kit.py`); installed for Inkscape, which renders Open Sans as live text |
| `Merriweather-VF.ttf` | Merriweather | secondary set (brand kit specimen) |
| `PatrickHand-Regular.ttf` | Patrick Hand | persona speech bubbles (flyer, poster, deck) |
| `Caveat-VF.ttf` | Caveat | handwriting alternative for the bubbles (`QUOTE_STYLES` in `build/flyer.py`); not in the current designs |
| `GochiHand-Regular.ttf` | Gochi Hand | handwriting alternative, as Caveat; not in the current designs |
| `OFL-*.txt` | | licence of each family (SIL OFL 1.1) |

Lato and Noto Sans Mono come from the system, at the paths `build/kit.py` hard-codes:
`/usr/share/fonts/truetype/lato/Lato-<weight>.ttf` and
`/usr/share/fonts/truetype/noto/NotoSansMono-<weight>.ttf` (Debian and Ubuntu packages
`fonts-lato` and `fonts-noto-mono`). The builds draw every family except Open Sans as outlines
(`path_text` in `build/kit.py`): Lato, Merriweather, Noto Sans Mono, Patrick Hand, Caveat and
Gochi Hand.

| Use | Weight | Flyer (A5) | Poster (A0) | Slides |
|---|---|---|---|---|
| Mission | SemiBold | 19 pt | 84 pt | 32–40 pt |
| Section heading | Bold | 14 pt | 60 pt | 32 pt (`#023452`) |
| Body, labels | Regular / SemiBold | ≥ 7 pt | ≥ 24 pt | ≥ 20 pt |
| Captions, funding | Regular | ≥ 6 pt | ≥ 20 pt | ≥ 14 pt |
| Big figures | Bold | – | 64 pt | 60–96 pt |

Writing: UK spelling, sentence case, no Oxford comma, no ampersands, en dashes, URLs without
`https://`, country names in full ("ELIXIR Finland"). Words: [`wording.md`](wording.md) is the only source.

### Logos

- **Lockup first:** ELIXIR | On-Cloud (`logos/logo_elixir_on_cloud_lockup.svg`; night
  version on royal blue). It matches the Hub's co-branding pattern (ELIXIR logo, divider, service).
- **Variants:** lockup (day, night), wordmark (day, night, mono), logomark (day, night).
- **Clear space x:** lockup = the width of "el" (ELIXIR rule); wordmark and logomark = the width of
  the power "O". Measured: x = 0.343 x drawn height (lockup), 0.90 x (wordmark,
  logomark).
- **When to use what:** lockup by default; wordmark where ELIXIR is already present or space is wide
  and low; mono on photos and in one-colour print; logomark for favicons, app icons and small spaces,
  only with the full name nearby. Minimum sizes: lockup 40 mm or 300 px wide, wordmark 25 mm or
  150 px, logomark 6 mm or 16 px.
- **Never** recolour, stretch, outline or convert the logo files; PNGs come from the official
  day/night PNGs or a single standardised export.
- **Partners and integrations:** light areas only; official, current logos only. Clear space around
  each logo = one third of its height ("el" proportion). Mixed shapes get equal area, not equal
  height. Several rows: equal cells, logos centred both ways, columns aligned, an incomplete last row
  centred. The kit example uses no commercial logos and no captions of our own;
  flyer, poster and deck caption NVIDIA + "FLARE" and Life Science RI + "LS Login".
- **Node logos** (ELIXIR Finland etc.) never next to the main ELIXIR logo (brand guidelines).
- **Funding line** always next to the ELIXIR logo, verbatim (wording sheet).
- **Files:** in this repository, `logos/*.svg` (SVG masters). In the release ZIP: `logos/svg/`,
  `logos/png/<height>/` (32-2048 px) and `logos/ico/` (logomark), each as `<variant>-trimmed` and
  `<variant>-clearspace`. `build/release_inputs.sh` renders and packages them with the brand-kit
  PDF of `dist/`, this guide and the licences (see "Release inputs").

### Icons

In this repository `icons/<colour>/<name>.svg`; in the release ZIP `icons/svg/<colour>/<name>.svg`
and `icons/png/<colour>/<height>/<name>.png` (32-1024 px); all eight palette colours. 24-unit
grid, 1.8 stroke, round caps and joins (echoing the logo's round terminals),
one colour per icon. Grey by default; a category colour only where it carries meaning.

| Group | Icons |
|---|---|
| Commitments | open, standards, cloudnative, vendor |
| Toolkit | tasks, workflows, find, data, discover, access |
| Trust | identity, permission, chain |
| Personas | operators, developers (used for the Integrators persona), researchers |
| Tags | agent, docs, node |

### Network pattern

Dots and lines (ELIXIR template motif): grey-blue lines, mostly grey-blue dots, every fifth dot
orange. Dark areas only, top-right, 30–60 % opacity, never behind body text.

### Diagrams

- **Chain:** Portal → Workflows (WES) → Task gateway (TES) → Nodes; teal arrows, outline circles.
- **Map:** Natural Earth outlines (public domain), Lambert azimuthal equal-area centred on 15° E
  52° N; live Node countries teal; dots orange: ● ELIXIR Node, ◆ commercial cloud, ○ planned;
  links curve from the gateway (Finland).
- **Status:** ● done, ◐ ongoing, ○ planned.

## Building

The builds write SVG masters into `out/` (git-ignored); Inkscape renders them to PDF and PNG.

Requirements: Python 3.13 and [uv](https://docs.astral.sh/uv/); Inkscape 1.4, ImageMagick and
Poppler (`pdfunite`, `pdftocairo`) for the PDFs, PNGs, ICOs and previews; LibreOffice for deck
previews; the fonts of [`fonts/`](fonts/) installed for Inkscape (it renders live Open Sans text).

**Third-party logo files are not in this repository; the PDFs in [`dist/`](dist/) show them as
used in the artwork.** The maintainers keep the third-party logo collection separately (it is
not public), so the full build is for maintainers only; without it, the scripts import and the
checks run, but the designs can't be built. The builds read the logos from a logo folder, named
by the environment variable `EOC_LOGO_DIR` (default `~/Work/shared/logos`), through the manifest
[`build/logos.toml`](build/logos.toml): it maps each logo the scripts use to a file in that
folder (its `path`, which gives the folder's layout) and names its owner and source. The deck
also needs ELIXIR's two slide templates in that folder, under `elixir/templates/` (paths in the
manifest; `EOC_DECK_TEMPLATE` and `EOC_ELIXIR_STD_SLIDES` override them).
`uv run python build/logopaths.py check` lists what is missing.

```sh
uv sync
export EOC_LOGO_DIR=/path/to/logos
uv run python build/logopaths.py check
# Brand kit (2 A3 pages): out/brand-kit.pdf
uv run python build/brandkit.py && build/render.sh brand-kit-p1 && build/render.sh brand-kit-p2 \
  && pdfunite out/brand-kit-p1.pdf out/brand-kit-p2.pdf out/brand-kit.pdf
# Flyer (A5, two-sided): out/flyer-a5.pdf
build/flyer.sh
# Poster (A0): out/poster-a0.svg, then PDF and a 50 dpi preview
uv run python build/poster.py && build/render.sh poster-a0 50
# Deck: graphics (SVG, then PNG at 300 dpi), then out/elixir-on-cloud-deck.pptx
uv run python build/deck_assets.py && build/deck_assets.sh && uv run python build/deck.py
```

Inkscape installed as a snap needs absolute paths, which `render.sh` and `deck_assets.sh` pass.
Logo bounds are cached in `build/bbox.tsv`; `build/bbox.sh` measures them again after a logo
changes.

### Producing `dist/`

[`dist/`](dist/) holds the reviewed PDFs that a release attaches as they are. They are the
build outputs, renamed:

| Build output | `dist/` |
|---|---|
| `out/brand-kit.pdf` | `elixir-on-cloud-brand-kit.pdf` |
| `out/flyer-a5.pdf` | `elixir-on-cloud-flyer-a5.pdf` |
| `out/poster-a0.pdf` | `elixir-on-cloud-poster-a0.pdf` |
| PDF export of the Google Slides deck | `elixir-on-cloud-deck.pdf` |

Nothing else generated is committed: the release workflow builds the brand-kit ZIP and the
previews from the tagged commit (below).

### Release inputs

`build/release_inputs.sh` builds the assets of a release besides the PDFs, from committed files
only (no third-party logo; it fails if a build would need one):

- the **brand-kit ZIP** (`elixir-on-cloud-brand-kit.zip`): the brand-kit PDF of `dist/`, this
  guide, `LICENSES/` and every logo and icon file, rendered from our own SVG masters (SVG; PNG by
  Inkscape; logomark ICOs by ImageMagick) and packaged by `build/release_zip.py`;
- the **PNG previews** of the brand kit, flyer and poster, rendered from the PDFs of `dist/`
  by Poppler's `pdftocairo` (`build/previews.py`).

```sh
uv sync
build/release_inputs.sh          # writes out/release-inputs/ (ZIP, previews/, SHA256SUMS)
```

It needs Inkscape 1.4 (`INKSCAPE`, default `inkscape`), ImageMagick and Poppler. The output
folder is replaced on each run; the script refuses a folder in the repository's tracked folders
and a non-empty folder that it didn't write (`--check-out-dir` only checks one).

CI and the release workflow build with the same local action
([`.github/actions/build-release-inputs`](.github/actions/build-release-inputs/action.yml)) on
Ubuntu 24.04, with the tools pinned in [`build/release-tools.env`](build/release-tools.env): the
Inkscape AppImage (installed and checked by `build/install_inkscape.sh`), and exact package
versions of ImageMagick and Poppler from the [Ubuntu snapshot archive](https://snapshot.ubuntu.com/)
at a fixed date (`build/install_apt_tools.sh`); `versions.txt` in the output records the versions.
Inkscape sees only the fonts of [`fonts/`](fonts/) and its default preferences. CI builds the
inputs on every pull request and push (artifact `release-inputs`, uploaded only when the build
and its checks pass; a failed build uploads what it has as `release-inputs-failed`), so that a
broken build shows before a tag.

`build/compare_release_inputs.py` compares two builds, for example a fork's dry run of the
release workflow against a local build: missing or extra files, byte equality of SVGs, ICOs and
the other members, and pixel differences of PNGs (and of the images in ICOs whose bytes differ);
it exits with 1 above its thresholds (see its help).

```sh
uv run python build/compare_release_inputs.py \
  --zip <first>/elixir-on-cloud-brand-kit.zip <second>/elixir-on-cloud-brand-kit.zip \
  --previews <first>/previews <second>/previews
```

The deck is finished in Google Slides (see "Slide template"); its PDF export goes into `dist/`.
`build/deck.py` builds the first version of the deck (`out/elixir-on-cloud-deck.pptx`), and
`build/deck_round3.py` and `build/deck_round4.py` write the Slides API requests that applied later
reviews to the Google deck in place. The Slides API inserts images only from URLs Google can
fetch: `build/deck_image_carrier.py` packs deck graphics into a PPTX that, uploaded to Drive as
Google Slides, gives them such URLs. `build/deck_preview.sh` renders a LibreOffice preview of the
PPTX, which is not the released deck.

### Slide template

The slide deck is a Google Slides template: [make a copy][slides-copy] to give a talk, or
[view it][slides-view]. The template is the master of the deck: `build/deck.py`,
`build/deck_round3.py` and `build/deck_round4.py` built its graphics and record the reviews; later
changes go into the template. Slide 1 holds the placeholders "Speaker name" and "Event · date";
fill them in your copy. The hidden "[Live demo]" divider is skipped when presenting.

The released PDF (`dist/elixir-on-cloud-deck.pdf`) is made from a copy of the template:

1. Make a copy of the template.
2. In the copy, delete the speaker and event placeholders on slide 1 and the hidden "[Live demo]"
   divider (Google's PDF export includes skipped slides).
3. Rename the copy "ELIXIR On-Cloud slide deck": the PDF's title comes from the file name.
4. Export it (File > Download > PDF document) and save it as `dist/elixir-on-cloud-deck.pdf`.
5. Check the PDF: no placeholder or hidden slide, and its title (`pdfinfo`).

## Releases

Each release holds the final PDFs in [`dist/`](dist/) and attaches them, with the brand-kit ZIP
(logos and icons as SVG and PNG, logomarks also as ICO) and PNG previews, to its
[GitHub release][releases]. The release workflow publishes it from a signed version tag, after a
maintainer's approval, with the PDFs of the tagged commit and the brand-kit ZIP and previews it
builds from that commit, and attests each attached file's
build provenance; the steps are in [`docs/contributing/index.md`](docs/contributing/index.md),
"Releases". To check that a downloaded file comes from this repository's release workflow:

```sh
gh attestation verify elixir-on-cloud-deck.pdf --repo elixir-cloud-aai/brand \
  --signer-workflow elixir-cloud-aai/brand/.github/workflows/release.yml
```

From release 1.1.0, the slide deck PDF is the reviewed deck
([#3](https://github.com/elixir-cloud-aai/brand/issues/3)); in release 1.0.0 it was a pre-review
version.

## Third-party logos

The flyer, poster, deck and brand kit show logos of ELIXIR, its Nodes, the European Union and our
partners and integrations. They belong to their owners, keep their owners' terms of use and are
not covered by the licences of this repository; the released PDFs contain them only as parts of
those designs. Owners (details and sources in [`build/logos.toml`](build/logos.toml)):

- ELIXIR: ELIXIR logo, Compute Platform icon, Node logos, slide template
- European Union: EU emblem
- Athena Research Center
- Berlin Institute of Health at Charité (BIH)
- CERIT-SC, Masaryk University
- CSC – IT Center for Science
- GenXT
- Global Alliance for Genomics and Health (GA4GH)
- Institute for Informatics and Automation Problems of NAS RA (IIAP NAS RA)
- JAN DIGITRUST
- Life Science RI: LS Login
- Nebius
- NVIDIA: NVIDIA FLARE
- OpenID Foundation
- OpenWDL
- Red Hat: OpenShift
- Seqera: Nextflow
- Snakemake project
- The Linux Foundation: Kubernetes

## Licences

This repository follows the [REUSE](https://reuse.software/) specification
([`REUSE.toml`](REUSE.toml), texts in [`LICENSES/`](LICENSES/)):

- designs and texts (icons, wording, brand guide, release notes): [CC BY 4.0][badge-url-license-cc]
- the final PDFs in `dist/` and the release assets made from them (the PNG previews, the PDF in
  the brand-kit ZIP): `CC-BY-4.0 AND LicenseRef-ELIXIR-Trademark AND
  LicenseRef-ThirdPartyLogos`: the designs are CC BY 4.0; the ELIXIR On-Cloud logos and the logos
  of partners, tools, funders and ELIXIR that they show stay their owners' property and are not
  licensed under CC BY ([`LICENSES/LicenseRef-ThirdPartyLogos.txt`](LICENSES/LicenseRef-ThirdPartyLogos.txt))
- the ELIXIR On-Cloud logos (`logos/`): trademarks of ELIXIR, based on ELIXIR's official logo
  pack; all rights reserved
  ([`LICENSES/LicenseRef-ELIXIR-Trademark.txt`](LICENSES/LicenseRef-ELIXIR-Trademark.txt)). They
  may be used unchanged to refer to ELIXIR On-Cloud; other uses need ELIXIR's permission
- the logo and icon files of the brand-kit ZIP, rendered from `logos/` and `icons/`: the icons
  CC BY 4.0, the logos as the logos above (`CC-BY-4.0 AND LicenseRef-ELIXIR-Trademark`)
- build scripts and configuration: [Apache-2.0][badge-url-license-apache]
- the Lucide icons "cloud" and "history" ([Lucide](https://lucide.dev/) 0.460.0), whose path data
  [`build/deck_assets.py`](build/deck_assets.py) carries for the deck's work-package graphic:
  [ISC](LICENSES/ISC.txt), copyright Lucide Contributors and, for portions from Feather, Cole Bemis
- fonts: [SIL Open Font License 1.1](LICENSES/OFL-1.1.txt), with each font's own licence file in
  [`fonts/`](fonts/)
- map data: Natural Earth, public domain

## Citation

If you use the ELIXIR On-Cloud brand materials, please cite them with their DOI
[10.5281/zenodo.25176014](https://doi.org/10.5281/zenodo.25176014), which always resolves to the
latest version on [Zenodo](https://zenodo.org/); the Zenodo record lists the DOI of each version,
too. The citation metadata is in [`CITATION.cff`](CITATION.cff): on GitHub, "Cite this repository"
in the sidebar formats it as APA or BibTeX.

## Contributing

Contributions are welcome! See the organisation's [contributing guide][contributing] and
[`docs/contributing/index.md`](docs/contributing/index.md), and mind our
[code of conduct][code-of-conduct].

[badge-build-status]: <https://github.com/elixir-cloud-aai/brand/actions/workflows/ci.yml/badge.svg?branch=dev>
[badge-doi]: <https://zenodo.org/badge/DOI/10.5281/zenodo.25176014.svg>
[badge-github-tag]: <https://img.shields.io/github/v/tag/elixir-cloud-aai/brand?color=C39BD3>
[badge-license-apache]: <https://img.shields.io/badge/scripts-Apache%202.0-blue.svg>
[badge-license-cc]: <https://img.shields.io/badge/designs-CC%20BY%204.0-lightgrey.svg>
[badge-url-build-status]: <https://github.com/elixir-cloud-aai/brand/actions/workflows/ci.yml?query=branch%3Adev>
[badge-url-doi]: <https://doi.org/10.5281/zenodo.25176014>
[badge-url-github-tag]: <https://github.com/elixir-cloud-aai/brand/releases>
[badge-url-license-apache]: <https://www.apache.org/licenses/LICENSE-2.0>
[badge-url-license-cc]: <https://creativecommons.org/licenses/by/4.0/>
[code-of-conduct]: <https://github.com/elixir-cloud-aai/.github/blob/main/CODE_OF_CONDUCT.md>
[contributing]: <https://github.com/elixir-cloud-aai/.github/blob/main/CONTRIBUTING.md>
[releases]: <https://github.com/elixir-cloud-aai/brand/releases>
[slides-copy]: <https://docs.google.com/presentation/d/10lzQJc3k9cU4cWYsebr3TKruZQrlt3JnTNgWkfUJk2M/copy>
[slides-view]: <https://docs.google.com/presentation/d/10lzQJc3k9cU4cWYsebr3TKruZQrlt3JnTNgWkfUJk2M/view>
