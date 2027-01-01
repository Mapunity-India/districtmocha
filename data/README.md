# data/

The export India Together reads, at `https://districtmocha.in/data/`. Written by
`tools/export_data.py` from the district pages — run it again after a district page changes:

    python3 tools/export_data.py

| file | what it holds |
|---|---|
| `index.json` | the states that are ready: name, slug, district count, the address of the state file |
| `<state>.json` | that state's districts: name, slug, url, updated, tagline, the six baseline figures, and the Strengths, Challenges and Opportunities in page order |

The layout follows the consuming agent's spec (`district-mocha-export-spec.md`, 1 January 2027):
plain text only, the six baseline keys by name, lakh and crore written in full, one spelling of
each place name.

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
