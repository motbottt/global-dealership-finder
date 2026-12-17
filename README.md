# Global Dealership Finder

**A Python data pipeline that maps the North American dealer networks of 19
equipment manufacturers.** It collects every dealer location from each
manufacturer's public "Find a Dealer" website, cleans and enriches the
records, links dealers that sell more than one brand, and publishes
interactive dashboards and an editable Power BI report.

![Python](https://img.shields.io/badge/Python-3.15-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?logo=plotly&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?logo=powerbi&logoColor=black)
![Tests](https://img.shields.io/badge/tests-116%20passing-brightgreen)

| | |
|---|---|
| **Dealer listings collected** | 22,446 |
| **Unique physical locations** (after de-duplication across brands) | 17,874 |
| **Locations selling 2+ of the tracked brands** | 3,395 |
| **Manufacturers** | 19, across the US, Canada and Mexico |
| **Codebase** | ~13,800 lines of Python, 116 automated tests |
| **Data as of** | 11 December 2026 |

---

## Dashboards

Three interactive dashboards, built from the collected data with
`build_dashboards.py`. They are all in one self-contained page,
[`dashboards/index.html`](dashboards/index.html). Download it and open it in
any browser. It works offline.

### 1. Channel Location Overview

Where every dealer is, and which sell more than one brand. Filters for
manufacturer, "overlap with" (for example, Kubota dealers that also sell Bad
Boy), country and state update the map, KPIs, charts and dealer table.

![Channel Location Overview dashboard](docs/images/dashboard_overview.png)

### 2. Manufacturer Overlap

Pick "our" brand and see its dealers split into exclusive and shared sites,
which competitors share them most, and a brand-by-brand overlap matrix. For
Bobcat, 35.6% of its 2,574 locations also sell a tracked competitor. Toro is
the most common one, at 276 locations.

![Manufacturer Overlap dashboard](docs/images/dashboard_overlap.png)

### 3. Channel History

Dealer counts by manufacturer and state between any two saved snapshots, with
gains and losses. Only two snapshots exist so far, one day apart, so the page
says plainly that those differences reflect collection coverage, not market
change. History grows with each refresh.

![Channel History dashboard](docs/images/dashboard_history.png)

### Power BI version

The Channel Location Overview and Manufacturer Overlap dashboards also exist
as an editable Power BI report,
[`powerbi/DealerDashboards/DealerDashboards.pbip`](powerbi/DealerDashboards).
To use it, clone the repository, open the `.pbip` file in
[Power BI Desktop](https://www.microsoft.com/power-platform/products/power-bi/desktop)
(free, Windows only), set the `ProjectFolder` parameter to your clone if it
is in a different folder, and click **Refresh**.
[`docs/HANDBOOK.md`](docs/HANDBOOK.md), section 9, has the full steps.

---

## The business question

Equipment manufacturers sell through independent dealers, and many dealers
carry several competing brands. Answering *"where are our dealers, which
competitors share them, and how is each network changing?"* normally means
searching each manufacturer's dealer locator by hand. Those locators show only
a few dealers at a time around one ZIP code.

This project automates that work. The result is one clean, de-duplicated
dataset that answers questions like:

- How many Kubota dealers in Texas also sell Bad Boy mowers?
- Which states have the most multi-brand dealers?
- How does one manufacturer's footprint compare with a competitor's?

## What I built

### 1. Data collection: 19 web collectors

Each manufacturer's locator works differently, so each needed its own
collection strategy:

| Locator behaviour | Strategy |
|---|---|
| Returns the full dealer list in one feed | Download once and parse |
| Returns only the *N* nearest dealers per search | **Adaptive grid sweep:** search a coarse grid over North America and split any cell that hits the result cap into four smaller cells, until the cell is fully covered |
| Returns dealers within a fixed radius | Radius sweep sized to the locator's limit |
| Blocks direct requests (HTTP 403) | Fetch the feed from inside a real browser session with Playwright, and fall back to the last saved data if that fails |

The sweep only searches cells near known dealer locations, so it skips
oceans and empty land. That keeps request volume low.

### 2. Data cleaning and enrichment

- **Geospatial county lookup.** I fill blank counties offline from latitude
  and longitude, with a point-in-polygon spatial join (Shapely `STRtree`)
  against US county, Canadian census-division and Mexican municipio
  boundaries. All but 21 of 22,446 rows have a county. Those 21 have bad
  coordinates in the manufacturer's own data.
- **Standardization.** State and province values from 19 sources came in 125
  spellings ("Chambly, Qc", "Québec", "Yk"). Cleaning brings that down to 99
  real regions.
- **Product taxonomy.** A configurable taxonomy of 19 equipment categories
  maps each manufacturer's product wording onto comparable categories.

### 3. Entity resolution: finding shared dealers

The same dealership appears separately in each brand's locator, with
slightly different names, addresses and coordinates.
`match_colocated_dealers.py` links them with rule-based matching:

1. normalized street addresses match in the same city or postal code, with
   coordinates within 2 km; **or**
2. the listings are within 150 m **and** the dealer names are clearly similar;
   **or**
3. the listings are within 150 m **and** the street number and street name match.

Borderline pairs go to a **review sheet** instead of being merged, so a
person can check them. Every match records *why* it matched. This step turned
22,446 listings into 17,874 physical locations.

### 4. Pipeline reliability

`refresh.py` re-collects one group of brands with a single command:

- It **backs up** the workbook before changing anything.
- It **replaces only that group's rows**, so other brands are never touched.
- It **re-runs enrichment** (counties, co-location, Power BI tables).
- It **rolls back automatically** if collection fails, or if any brand comes
  back with less than half its previous dealers. A drop that large usually
  means the website blocked the searches, not that dealers closed.
- It prints before and after row counts for every brand.

### 5. Data modeling and BI

- **Power BI model** (`build_powerbi_data.py`): a location table with one row
  per physical site, plus bridge tables for manufacturers, brand overlap and
  products. These drive the dashboard filters.
- **Relational schema** (`schema.sql`): a 15-table normalized SQLite design
  for a dealer-intelligence database. It covers dealers, dealer groups,
  manufacturers and aliases, equipment categories, source records and
  extraction evidence, and scraping-run logs.
- **Interactive dashboards** (`build_dashboards.py`): the three dashboards
  above, as one self-contained HTML page. Python prepares a compact columnar
  dataset and a precomputed brand-overlap matrix. Plotly.js and plain
  JavaScript do the filtering in the browser, so no server is needed. The
  history tab reads a versioned snapshot table
  (`dashboards/data/snapshot_counts.csv`) that grows with every refresh.
- **Power BI report** ([`powerbi/DealerDashboards`](powerbi/DealerDashboards)):
  a Power BI Project (`.pbip`) with a semantic model written in TMDL. It loads
  the data with Power Query, has bridge-table relationships with two-way
  filtering, and 13 DAX measures (dealer counts, multi-brand share, Bobcat
  overlap, snapshot change). The Channel Location Overview and Manufacturer
  Overlap pages are built. The Channel History page is left empty until more
  snapshots exist. Because it is plain text, the whole report is
  version-controlled in Git.

### 6. Data quality checks in practice

Building the history dashboard surfaced a real data problem. The older
snapshot still had garbled accented state names ("Nuevo La©On" for Nuevo
León), which showed up as fake gains and losses for Mexican states. I fixed
it by applying the same correction log used to clean the main workbook. This
kind of check, comparing snapshots and asking why a number moved, is where
most data bugs show up.

---

## Architecture

```mermaid
flowchart LR
    A[19 manufacturer<br/>dealer locators] --> B[Collectors<br/>collect_*.py]
    B --> C[(Main workbook<br/>All Dealers)]
    C --> D[County lookup<br/>fill_counties.py]
    D --> E[Entity resolution<br/>match_colocated_dealers.py]
    E --> F[BI model<br/>build_powerbi_data.py]
    F --> G[Power BI]
    F --> I[HTML dashboards<br/>build_dashboards.py]
    S[(Snapshot history<br/>snapshot_counts.csv)] --> I
    C --> H[(SQLite<br/>dealer_intelligence.py)]
    R{{refresh.py<br/>backup + rollback}} -.runs.-> B & D & E & F
```

## Dealer locations by manufacturer

| Manufacturer | Locations | | Manufacturer | Locations |
|---|---:|---|---|---:|
| Wacker Neuson | 3,800 | | Kioti | 546 |
| Caterpillar | 2,881 | | CASE | 353 |
| Bobcat | 2,627 | | TYM | 352 |
| Ariens | 2,177 | | LS Tractor | 325 |
| Toro | 1,771 | | Yanmar | 255 |
| John Deere | 1,515 | | Hyundai CE | 216 |
| Bad Boy | 1,376 | | Hitachi | 196 |
| Polaris | 1,332 | | DEVELON | 186 |
| Gravely | 1,229 | | Kobelco | 154 |
| Kubota | 1,155 | | | |

## Tech stack

| Area | Tools |
|---|---|
| Language | Python 3.15 |
| Data processing | pandas, openpyxl |
| Collection | requests, Windows `curl.exe` (uses the corporate certificate store), Playwright with Microsoft Edge |
| Geospatial | Shapely (`STRtree` spatial index), pyproj, pyshp |
| Storage | Excel (main dataset), SQLite (normalized schema) |
| Visualization | Plotly.js with JavaScript filters (HTML dashboards), Power BI (PBIP report, TMDL model, DAX, Power Query) |
| Testing | `unittest`, 116 tests |
| Config | JSON (equipment taxonomy, manufacturer registry, locator settings) |

## Data quality and limitations

- **Coverage is best-effort.** Many locators return only the nearest few
  dealers per search. The adaptive sweep is built to cover all of them, but
  the dataset is a systematic collection, not a guaranteed census.
- **Co-located does not mean same owner.** Two brands at one address means
  they share a location.
- **Products are partial.** 10 of the 19 locators publish product
  information, and each uses its own wording. Mapping it to the common
  taxonomy is in progress.
- **History is just starting.** The Channel History dashboard needs regular
  dated snapshots, and only two exist so far.
- Collection follows each site's public interface at low request rates.

## Repository layout

```
collect_*.py                 one collector per manufacturer group
refresh.py                   one-command refresh with backup and rollback
fill_counties.py             offline geospatial county lookup
match_colocated_dealers.py   cross-brand entity resolution
build_powerbi_data.py        Power BI data model
build_dashboards.py          interactive HTML dashboards and history snapshots
dealer_intelligence.py       SQLite import and exports (schema.sql)
normalize_dealer_products.py product taxonomy mapping
config/                      taxonomy, manufacturer registry, locator settings
dashboards/                  dashboard page, its template, snapshot history
tests/                       116 unit tests
powerbi/                     Power BI data file and report (DealerDashboards/)
docs/HANDBOOK.md             full operating manual
docs/images/                 dashboard screenshots
```

## Run it

Windows with Python 3.15:

```powershell
git clone https://github.com/motbottt/global-dealership-finder.git
cd global-dealership-finder
.\setup.bat                                          # creates .venv, installs packages, runs tests
.\.venv\Scripts\python.exe refresh.py bobcat --dry-run   # preview a refresh, no web requests
.\.venv\Scripts\python.exe build_dashboards.py           # rebuild dashboards/index.html
start powerbi\DealerDashboards\DealerDashboards.pbip     # open the Power BI report
```

[`docs/HANDBOOK.md`](docs/HANDBOOK.md) is the full manual, also available as
a [PDF](docs/HANDBOOK.pdf). It covers setup, the workbook layout, every
script and troubleshooting. For a quick overview, see the
[one-page summary](docs/ONE_PAGE_SUMMARY.md) ([PDF](docs/ONE_PAGE_SUMMARY.pdf)).

## What's next

- Map products for the remaining manufacturers to the common taxonomy.
- Take monthly dated snapshots to build the dealer-network history.
- Add collectors for forklift manufacturers (Toyota, Crown, Raymond and others).
- Build the Channel History page in Power BI once more snapshots exist.

---

**Anton Motiashov** · antonmotiashov@gmail.com · GitHub [@motbottt](https://github.com/motbottt)
