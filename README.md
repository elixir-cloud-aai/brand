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

The brand of [ELIXIR On-Cloud](https://elixir-on.cloud/): the brand guide below, our logos, icons,
fonts and wording, and the scripts that build the brand kit, the flyer, the poster and the slide
deck from them. The final PDFs are in [`dist/`](dist/); each [release][releases] also carries the
brand-kit ZIP with every logo and icon as SVG, PNG and ICO, and PNG previews.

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
| [`docs/releases/`](docs/releases/) | Curated release notes |

## Brand guide

Paths in this guide that start with `logos/svg/`, `logos/png/`, `logos/ico/` or `icons/png/`
refer to the brand-kit ZIP of a release (`elixir-on-cloud-brand-kit.zip`).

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

Font files for the builds: `fonts/` (Merriweather, Patrick Hand); Lato and Noto Sans Mono from the
system. The build draws these four as outlines (`path_text` in `build/kit.py`).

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
- **Files:** `logos/svg/`, `logos/png/<height>/` (32-2048 px), `logos/ico/` (logomark), each as
  `<variant>-trimmed` and `<variant>-clearspace`. Built and packaged (`out/elixir-on-cloud-brand-kit.zip`: PDF, this guide, logos, icons) by `build/exports.sh`; run it after `brand-kit.pdf` is rebuilt.

### Icons

`icons/svg/<colour>/<name>.svg` and `icons/png/<colour>/<height>/<name>.png` (32-1024 px) in all
eight palette colours. 24-unit grid, 1.8 stroke, round caps and joins (echoing the logo's round
terminals), one colour per icon. Grey by default; a category colour only where it carries meaning.

| Group | Icons |
|---|---|
| Commitments | open, standards, cloudnative, vendor |
| Toolkit | tasks, workflows, find, data, discover, access |
| Trust | identity, permission, chain |
| Personas | operators, integrators, researchers |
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

Requirements: Python 3.13 and [uv](https://docs.astral.sh/uv/); Inkscape 1.4, ImageMagick 7,
`pdfunite` (Poppler) and `zip` for the PDFs, PNGs, ICOs and the ZIP; LibreOffice for deck
previews; the fonts of [`fonts/`](fonts/) installed for Inkscape (it renders live Open Sans text).

**Third-party logos are not in this repository.** The builds read them from a logo folder, named
by the environment variable `EOC_LOGO_DIR` (default `~/Work/shared/logos`), through the manifest
[`build/logos.toml`](build/logos.toml), which maps each logo the scripts use to a path in that
folder and names its owner and source. The deck also needs ELIXIR's slide template and standard
slides (`EOC_DECK_TEMPLATE`, `EOC_ELIXIR_STD_SLIDES`, or their paths in the manifest).
`python build/logopaths.py check` lists what is missing.

```sh
uv sync
export EOC_LOGO_DIR=~/Work/shared/logos
.venv/bin/python build/logopaths.py check
# Brand kit (2 A3 pages), then logo and icon exports and the ZIP
.venv/bin/python build/brandkit.py && build/render.sh brand-kit-p1 && build/render.sh brand-kit-p2 \
  && pdfunite out/brand-kit-p1.pdf out/brand-kit-p2.pdf out/brand-kit.pdf && build/exports.sh
# Flyer (A5, two-sided): out/flyer-a5.pdf
build/flyer.sh
# Poster (A0): out/poster-a0.svg, then PDF and a 50 dpi preview
.venv/bin/python build/poster.py && build/render.sh poster-a0 50
# Deck: graphics (SVG, then PNG at 300 dpi), then out/elixir-on-cloud-deck.pptx
.venv/bin/python build/deck_assets.py && build/deck_assets.sh && .venv/bin/python build/deck.py
```

Inkscape installed as a snap needs absolute paths, which `render.sh` and `deck_assets.sh` pass.
Logo bounds are cached in `build/bbox.tsv`; `build/bbox.sh` measures them again after a logo
changes.

## Releases

Each release holds the final PDFs in [`dist/`](dist/) and attaches them, with the brand-kit ZIP
(logos and icons as SVG, PNG and ICO) and PNG previews, to its [GitHub release][releases]. The slide
deck PDF of release 1.0.0 (`dist/elixir-on-cloud-deck.pdf`) is the version before the deck's
review; a later release updates it.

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

- designs and texts (icons, wording, brand guide, release notes, the final PDFs in `dist/`):
  [CC BY 4.0][badge-url-license-cc]
- the ELIXIR On-Cloud logos (`logos/`): trademarks of ELIXIR, based on ELIXIR's official logo
  pack; all rights reserved ([`LICENSES/LicenseRef-ELIXIR-Trademark.txt`](LICENSES/LicenseRef-ELIXIR-Trademark.txt)).
  They may be used unchanged to refer to ELIXIR On-Cloud; other uses need ELIXIR's permission
- build scripts and configuration: [Apache-2.0][badge-url-license-apache]
- fonts: [SIL Open Font License 1.1](LICENSES/OFL-1.1.txt), with each font's own licence file in
  [`fonts/`](fonts/)
- map data: Natural Earth, public domain

The ELIXIR On-Cloud logos and the third-party logos that the PDFs in `dist/` contain keep their
owners' rights; CC BY 4.0 covers the designs, not these logos.

## Citation

If you use the ELIXIR On-Cloud brand materials, please cite them using the metadata in
[`CITATION.cff`](CITATION.cff); on GitHub, "Cite this repository" in the sidebar formats it as APA
or BibTeX.

## Contributing

Contributions are welcome! See the organisation's [contributing guide][contributing] and
[`docs/contributing/index.md`](docs/contributing/index.md), and mind our
[code of conduct][code-of-conduct].

[badge-build-status]: <https://github.com/elixir-cloud-aai/brand/actions/workflows/ci.yml/badge.svg?branch=dev>
[badge-github-tag]: <https://img.shields.io/github/v/tag/elixir-cloud-aai/brand?color=C39BD3>
[badge-license-apache]: <https://img.shields.io/badge/scripts-Apache%202.0-blue.svg>
[badge-license-cc]: <https://img.shields.io/badge/designs-CC%20BY%204.0-lightgrey.svg>
[badge-url-build-status]: <https://github.com/elixir-cloud-aai/brand/actions/workflows/ci.yml?query=branch%3Adev>
[badge-url-github-tag]: <https://github.com/elixir-cloud-aai/brand/releases>
[badge-url-license-apache]: <https://www.apache.org/licenses/LICENSE-2.0>
[badge-url-license-cc]: <https://creativecommons.org/licenses/by/4.0/>
[code-of-conduct]: <https://github.com/elixir-cloud-aai/.github/blob/main/CODE_OF_CONDUCT.md>
[contributing]: <https://github.com/elixir-cloud-aai/.github/blob/main/CONTRIBUTING.md>
[releases]: <https://github.com/elixir-cloud-aai/brand/releases>
