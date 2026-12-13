# ELIXIR On-Cloud: wording sheet

Single source for every word on the flyer, the poster and the deck. Change text here first, then
rebuild (README.md, "Building"). Style: ELIXIR Style Guide (UK spelling, sentence case, no Oxford
comma, no ampersands, en dashes, URLs without `https://`).

Legend: **F** flyer · **P** poster · **D** deck.

## Identity

| Key | Text | Where |
|---|---|---|
| name | ELIXIR On-Cloud | F P D (as the lockup) |
| positioning | A service of the ELIXIR Compute Platform · GA4GH Driver Project | F P D |
| mission | Blueprints for standards-based compute federation in the life sciences. | F P D |
| vision | Analyses travel to the data, wherever it lives – / and its owners stay in control. | F P D (line break after the dash) |

## Commitments

Poster: one row, Open-source, Vendor-agnostic, Standards-based, Agent-ready.

| Commitment | Qualifier |
|---|---|
| Open-source | permissive · no copyleft |
| Standards-based | GA4GH · OIDC/OAuth |
| Vendor-agnostic | any cloud · any implementation |
| Agent-ready | open specs · discoverable services |

Flyer: 2 columns × 3 rows, the right column mirrored to the right edge. Poster: 3 columns × 2 rows.

## Pillars (three, equal; always in this order)

| Key | Title line (flyer back, poster) | Short line (flyer front) |
|---|---|---|
| Toolkit | Open building blocks for federated analysis | open building blocks |
| Trust | Proven industry standards: OIDC/OAuth | proven industry standards |
| Testbed | A live federation to try them on | live federation (lower case like its siblings) |

Flyer back page header: the On-Cloud lockup (small) and "Products".

## Toolkit

Core services (category colour):

| Capability | Interface | Category |
|---|---|---|
| Run workflows | WES | Compute (teal) |
| Run tasks | TES | Compute (teal) |
| Access tools | TRS | Assets (orange) |
| Access services | Service Registry | Assets (orange) |

- No legend.
- No DRS, no Passports, no "Control access".
- Auxiliary tooling: Clients · Plugins · Utilities, each with an icon.
- Headers: "Core services", "Auxiliary tooling" (set in letter-spaced capitals on poster and deck, a type style); a solid line between them. Flyer: OpenID Foundation and GA4GH logomarks bottom right. Poster: third section "Standard families" with the full GA4GH and OpenID Foundation logos.
- plug-in line: Any standards-compliant implementation plugs in: ours, partners', yours.

## Trust

Shown as the narrowing band of the GA4GH figure (flyer: horizontal; poster: upright), with the
official LS Login button (no caption, no "for researchers · owner-only by default").

| Step | Headline | Detail |
|---|---|---|
| Identity | Who you are | one login, every service (Passports not used yet) |
| Permission | What you may do | restrictive policies · no sharing |
| Chain | Every hop | can only narrow |

## Testbed

| Key | Text | Where |
|---|---|---|
| chain | Portal → (WES) → Orchestrators → (TES) → Task gateway → (TES) → Nodes | F P D |
| bottom line | Nodes across Europe · academic and commercial clouds · one federation | F P (bottom, styled like the plug-in line) |

Integrations as logomarks only, grouped by role at their place in the chain: orchestrators
(Nextflow, Snakemake, WDL, NVIDIA FLARE) under Orchestrators; backends (Kubernetes, OpenShift, Nebius) under
Nodes. Marks sit on white chips (logos on light areas only).

Sites (P map; dots = live, ring = planned; links solid, planned link fainter, never dashed):

| Site | Map label | Pin |
|---|---|---|
| CSC (Rahti) | ELIXIR Finland | Espoo |
| CERIT-SC | ELIXIR Czech Republic | Brno |
| BIH | ELIXIR Germany | Berlin |
| Nebius, operated with JAN DIGITRUST | Commercial cloud (France) | Paris |
| Athena RC | ELIXIR Greece (planned) | Athens |

## Running today

Map: ELIXIR Finland, ELIXIR Germany, ELIXIR Czech Republic (live Nodes); "JAN DIGITRUST on Nebius
(France)" (replaces "Commercial cloud"); ELIXIR Greece and ELIXIR Netherlands marked "(onboarding)".
Figures, all teal, nothing else: 4 countries · 6 compute nodes · 2 nodes onboarding. The "As of" line gives the date of the figures, 12 December 2026. The flyer still carries no numbers.

## Figures (D only now; poster: see Running today; "as of 10 December 2026")

| Figure | Label | Source |
|---|---|---|
| 4 | sites in 4 countries | Finland, Czech Republic, Germany + Nebius France |
| 1 | commercial cloud | Nebius |
| 6 | TES backends behind one gateway | 5 + the Nebius TESK |
| 3 | workflow languages | Nextflow, Snakemake, WDL (Conquest) |
| 4 | sites train one model | federated learning run, 2 December 2026 |
| 1.00 vs 0.83–0.93 | accuracy, federated vs single site | the same run (holdout data) |
| ≤ 30 s | patch roll-out across Nodes | Pubgrade, FI ~22 s, CZ ~30 s |

Digits in big figures break the style guide's "one to ten in words"; kept as graphic elements.

## Personas (call to action)

| Role | Bubble | Verb | QR target |
|---|---|---|---|
| Operators | We want our own federation. | Deploy | docs.elixir-on.cloud/operators |
| Integrators | My service should plug in. | Integrate | docs.elixir-on.cloud/integrators |
| Researchers | I want to run my analysis. | Run | docs.elixir-on.cloud/researchers |

Role names are not printed: bubble, icon, verb and QR code only; no arrows. Bubble type:
Patrick Hand. Poster: the QR code beside icon and verb, the bubble pointer on
icon and verb.

## Federation status

Title: "Federation status".
Wheel: 4 groups of 3 items, no subtitles; "and" for "&". Centre: "Federation of
federations". Shade = integration level: 0 white (none), 1 light teal (low or initial), 2 medium
teal (moderate or partial), 3 darkest teal (high). Legend line: "Shade shows the current estimated
integration status". Groups set apart by gaps and an outer arc each, not by colour.

Levels (change them in `WHEEL_GROUPS` in build/poster.py, the single table):

| Group | Item | Level |
|---|---|---|
| Federated trust | Identity and access control | 2 |
| Federated trust | Security and privacy | 2 |
| Federated trust | Provenance and attestation | 1 |
| Federated discovery | Compute discovery | 2 |
| Federated discovery | Data discovery | 0 |
| Federated discovery | Tool discovery | 1 |
| Federated orchestration | Compute orchestration | 3 |
| Federated orchestration | Data orchestration | 1 |
| Federated orchestration | Tool orchestration | 1 |
| Federated governance | Compliance and auditing | 1 |
| Federated governance | Accounting | 1 |
| Federated governance | Payments | 0 |

## What's next (D only now; poster: see Federation status)

Poster wheel: the nine areas below without Agents and Telemetry (deck only), each with a short
second line: Compute "tasks and workflows", Identity "LS Login", Trust "token
exchange", Data access "data stays put", Security "Crypt4GH", Privacy "anonymous aggregates",
Provenance "for run owners", Accounting "per user and Node", Payments "provider-agnostic". Centre:
"Federation of federations" (GA4GH figure). The status column below is background only, not printed.

| Area | Label | Status |
|---|---|---|
| Compute | Tasks and workflows across Nodes | ● |
| Identity | LS Login, owner-only access | ● |
| Trust | Token exchange | ◐ |
| Data access | DRS, data stays put | ◐ |
| Security | Crypt4GH encryption | ◐ |
| Privacy | Anonymous usage aggregates | ◐ |
| Provenance | Run provenance for owners | ◐ |
| Accounting | Usage per user and Node | ○ |
| Payments | Provider-agnostic interfaces | ○ |
| Agents | MCP servers (D only) | ○ |
| Telemetry | OpenTelemetry (D only) | ○ |

## Deck-only lines

| Key | Text |
|---|---|
| why.headline | Data can't move. Analyses can. |
| why.sub | Privacy, law and size keep life science data where it is. |
| proof.headline | Running today |
| join.headline (edited in the deck) | Get started with ELIXIR On-Cloud |
| demo | [Live demo] |
| thanks | Thank you |
| title.name | ELIXIR On-Cloud |
| why.left | **Moving the data** / not allowed, or too slow |
| why.right | **Moving the analysis** / data stays, results return |
| where.ecp | ELIXIR Compute Platform |
| where.wps (never the official WP names) | WP2 Access · WP3 Data · WP4 Cloud · WP5 Provenance |
| where.tier | ELIXIR Tier / Technology |
| where.area | ELIXIR Priority Area / Federated Service Delivery |
| ga4gh.headline | GA4GH Driver Project |
| ga4gh.quote (GA4GH's words, ga4gh.org/about-us) | "GA4GH aims to accelerate progress in human health by establishing a shared global approach to responsible, broad, and democratised use of genomic and related health data." |
| ga4gh.point1 | As a **Driver Project**, ELIXIR On-Cloud pilots GA4GH standards and helps guide them. |
| ga4gh.point2 | A **voting seat** on the GA4GH Product Steering Committee. |
| ga4gh.credit | Image: GA4GH |

## Footer (F both pages, P; D on the last slide)

Left-aligned. Contact line identical on both flyer pages; the funding notice
only on the back (and once on the poster): ELIXIR logo left, the EU emblem at the same height after
the ELIXIR clear space, the funding sentence beside them.

- Contact line (two spaces each side of the middle dot): elixir-on.cloud  ·  cloud-service@elixir-europe.org
- Funding sentence (verbatim except "organization" -> "organisation"): ELIXIR On-Cloud is funded by ELIXIR, the research infrastructure for life-science data. Further contributions came through ELIXIR-STEERS, funded by the European Union under grant agreement No 101131096, and Google Summer of Code, via the GA4GH organisation.
  - Wrapped to the space: flyer 3 lines at 6 pt (each sentence starts a line), poster 2 lines at 22 pt; "No 101131096" never breaks.
- Deck: first and last slide footer "cloud-service@elixir-europe.org  ·  elixir-on.cloud" (email first, in the template's footer style); no contact line under "Thank you".

## EU emblem

EU emblem next to the ELIXIR logo at the same height, without a "Funded by the European Union" caption or disclaimer. It is adjusted only if the funder asks.
