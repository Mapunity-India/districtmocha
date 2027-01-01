# data/

The export India Together reads, at `https://districtmocha.in/data/`. Written by
`tools/export_data.py` from the district pages — run it again after a district page changes:

    python3 tools/export_data.py

| file | what it holds |
|---|---|
| `index.json` | the states that are ready: name, slug, district count, the address of the state file, its date and its `hash` |
| `<state>.json` | that state's districts: name, slug, lgd, url, updated, tagline, the six baseline figures, and the Strengths, Challenges and Opportunities in page order |

`lgd` is the district's code in the Local Government Directory, as a string, from the Bharatlas
`lgd_districts` layer (`dist_lgd`). India Together matches each district to its shape on the
Bharatlas district map with it. The codes are kept exactly as LGD gives them and never renumbered;
`LGD` in the exporter is the list, and the script refuses to write a state where a district lacks a
code or two share one.

The layout follows the consuming agent's spec (`district-mocha-export-spec.md`, 1 January 2027):
plain text only, the six baseline keys by name, lakh and crore written in full, one spelling of
each place name.

## Reading it cheaply

`index.json` is small and is the only file worth fetching on a schedule. Each state entry carries
`updated` (the latest district date) and `hash` — a SHA-256 of that state's districts, first 16
hex characters — which change only when a district's content changes. Fetch a state file only when
its `hash` differs from the one already held. Re-running the exporter on a day when nothing changed
leaves both the date and the hash as they were, so an unchanged quarter costs one small request.

A state is listed only when every one of its districts has a page — `STATES` in the exporter holds
the expected count, and the script refuses to write a state that falls short.

**Not yet published: the map.** The spec asks for `<state>-map.geojson`, one feature per district
with the current boundaries (Karnataka's 31, including Vijayanagara). There is no boundary file for
Karnataka in this repository, and the outlines cannot be drawn from memory. The state file carries no
`map` field until one exists.

## Spelling

The pages still say *Chikmagalur*; the export uses the current name, **Chikkamagaluru**, for `name`
and `slug`, as the spec asks. `slug` is used in India Together's page address and must not change
once published.
