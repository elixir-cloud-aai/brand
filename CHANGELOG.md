# Changelog

Notable changes of the ELIXIR On-Cloud brand materials. The release notes on
GitHub (`docs/releases/<version>.md` plus GitHub's generated notes) give the
details.

## 1.1.0

2026-12-13 · `<squash-commit>`

- Reviewed slide deck (#3): new title slide, problem and solution, the
  deck's place in the ELIXIR Compute Platform, a GA4GH slide, a lighter trust
  slide with its text centred on the icons, the acknowledgements in three rows
  with the fixed GENXT logo, and a new closing slide;
  `dist/elixir-on-cloud-deck.pdf` is the reviewed deck without placeholders or
  hidden slides. The deck is a Google Slides template (README.md, "Slide
  template").
- Release workflow (#8): releases are published from a signed tag with the
  organisation's shared release actions, after approval in the `release`
  environment; every asset comes from the tagged commit: the PDFs of `dist/`,
  and the brand-kit ZIP and the PNG previews, which the workflow builds
  (`build/release_inputs.sh`, with pinned Inkscape, ImageMagick and Poppler;
  CI builds them on every change); each attached
  file gets an attestation of its build provenance.
- `CITATION.cff` names one licence (CC-BY-4.0), as Zenodo needs it (#9);
  release 1.0.0 got no DOI, as Zenodo rejected the list of three licences.

## 1.0.0

2026-12-13 · `51ce8f3`

- First release: brand guide, ELIXIR On-Cloud logos and icons, fonts and
  wording, the scripts that build the brand kit, flyer, poster and slide deck,
  and a manifest that names the third-party logos they use, which are kept
  outside this repository.
- Final PDFs in `dist/`: brand kit, flyer, poster and slide deck. The slide
  deck is a pre-review version: the deck has not been reviewed yet (#3).
