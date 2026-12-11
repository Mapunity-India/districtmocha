# District Mocha — the district layer

District Mocha is the district layer of the Mapunity work: a page per district, the Meghalaya set
built with its own maps and doorways, and the regional dashboards.

## What is here

- `<state>/` — **192 district pages**, one per district, moved out of the combined suite on
  11 December 2026.
- `meghalaya/` — the 12 Meghalaya districts, their regions and ULBs; `meghalai.html`; `regen.html`;
  `publicai.html`.
- `<state>/regions/` — 6 regional dashboards.

225 pages in all.

## What is not here

**City Latte** holds the cities layer: `github.com/appinmahesh/citylatte` — 419 city pages, the
national index and the shared shell.

## Known gap — accepted for now

Ashwin's call, 11 December 2026: these links stay broken until the pages are hosted, and then both
sides will point at each other by full URL. A missing city page is expected, not a fault.



The district pages used to link to city pages by relative path (`ulbs/…`), and those pages now live
in the City Latte repository. Those links are now **plain text**: a district still names its cities,
but does not point at them. The intended
fix is what Ashwin described: District Mocha carries full URL links to CL pages rather than its own
copies. Until that is done, those links will not resolve.
