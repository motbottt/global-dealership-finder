"""Build the interactive HTML dashboards from the Power BI data file.

Reads `powerbi/Dealer_Dashboard_Data.xlsx` (written by build_powerbi_data.py) and
`dashboards/data/snapshot_counts.csv`, and writes one self-contained page,
`dashboards/index.html`, with three dashboards:

  Channel Location Overview   map, KPIs and filters for every dealer location
  Manufacturer Overlap        one brand's dealers against its competitors
  Channel History             dealer counts by manufacturer and state per snapshot

The page is fully self-contained: the data and Plotly.js (taken from the
installed `plotly` package) are embedded, so it opens offline in any browser.

Usage:
    .venv\\Scripts\\python.exe build_dashboards.py
    .venv\\Scripts\\python.exe build_dashboards.py --screenshots
    .venv\\Scripts\\python.exe build_dashboards.py --save-snapshot 2027-01-15 --label "January refresh"

--save-snapshot adds the main workbook's current counts to the snapshot file, so
the Channel History dashboard gains a new date. Run it after each refresh.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from openpyxl import load_workbook

import build_powerbi_data as bpd

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "powerbi" / "Dealer_Dashboard_Data.xlsx"
DASHBOARD_DIR = ROOT / "dashboards"
TEMPLATE = DASHBOARD_DIR / "template.html"
OUTPUT = DASHBOARD_DIR / "index.html"
SNAPSHOTS = DASHBOARD_DIR / "data" / "snapshot_counts.csv"
SCREENSHOT_DIR = ROOT / "docs" / "images"
SNAPSHOT_FIELDS = ["snapshot_date", "label", "manufacturer", "country", "state", "listings"]
SHORT_NAMES = {"Hyundai Construction Equipment": "Hyundai CE"}


def read_table(path: Path, sheet: str) -> list[dict]:
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = workbook[sheet].iter_rows(values_only=True)
        header = [str(h) for h in next(rows)]
        return [dict(zip(header, values)) for values in rows if any(v is not None for v in values)]
    finally:
        workbook.close()


def snapshot_counts(records: list[dict], snapshot_date: str, label: str) -> list[dict]:
    """Listings per manufacturer, country and cleaned state, from All Dealers rows."""
    counts: Counter = Counter()
    for r in records:
        manufacturer = str(r.get("Manufacturer") or "").strip()
        if not manufacturer:
            continue
        country = str(r.get("Country") or "").strip()
        state = bpd.clean_state(r.get("State/Province"), country)
        counts[(manufacturer, country, state)] += 1
    return [
        {"snapshot_date": snapshot_date, "label": label, "manufacturer": m,
         "country": c, "state": s, "listings": n}
        for (m, c, s), n in sorted(counts.items())
    ]


def read_snapshots(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as handle:
        return [{**row, "listings": int(row["listings"])} for row in csv.DictReader(handle)]


def write_snapshots(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = sorted(rows, key=lambda r: (r["snapshot_date"], r["manufacturer"], r["country"], r["state"]))
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=SNAPSHOT_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def add_snapshot(existing: list[dict], new_rows: list[dict]) -> list[dict]:
    """Replace any rows with the same date, so re-running for one date is safe."""
    dates = {r["snapshot_date"] for r in new_rows}
    return [r for r in existing if r["snapshot_date"] not in dates] + new_rows


def overlap_matrix(location_brands: list[list[int]], brand_count: int) -> list[list[float]]:
    """matrix[i][j] = percent of brand i's locations that also carry brand j."""
    totals = [0] * brand_count
    shared = [[0] * brand_count for _ in range(brand_count)]
    for brands in location_brands:
        for i in brands:
            totals[i] += 1
            for j in brands:
                if i != j:
                    shared[i][j] += 1
    return [
        [round(100 * shared[i][j] / totals[i], 1) if totals[i] and i != j else None
         for j in range(brand_count)]
        for i in range(brand_count)
    ]


def build_payload(locations: list[dict], location_manufacturers: list[dict],
                  snapshots: list[dict]) -> dict:
    brands_by_location: dict[int, set[str]] = defaultdict(set)
    for row in location_manufacturers:
        brands_by_location[int(row["Location ID"])].add(str(row["Manufacturer"]).strip())
    brands = sorted({b for s in brands_by_location.values() for b in s}, key=str.casefold)
    index = {b: i for i, b in enumerate(brands)}

    columns: dict[str, list] = {k: [] for k in
                                ("name", "city", "state", "country", "lat", "lon", "m", "n")}
    for loc in sorted(locations, key=lambda r: int(r["Location ID"])):
        lid = int(loc["Location ID"])
        lat, lon = loc.get("Latitude"), loc.get("Longitude")
        columns["name"].append(str(loc.get("Dealer Name") or ""))
        columns["city"].append(str(loc.get("City") or ""))
        columns["state"].append(str(loc.get("State/Province") or ""))
        columns["country"].append(str(loc.get("Country") or ""))
        columns["lat"].append(round(float(lat), 4) if lat is not None else None)
        columns["lon"].append(round(float(lon), 4) if lon is not None else None)
        columns["m"].append(sorted(index[b] for b in brands_by_location.get(lid, ())))
        columns["n"].append(int(loc.get("Listings") or 0))

    snapshot_labels = {}
    for row in snapshots:
        snapshot_labels[row["snapshot_date"]] = row["label"]
    return {
        "brands": brands,
        "short": [SHORT_NAMES.get(b, b) for b in brands],
        "loc": columns,
        "matrix": overlap_matrix(columns["m"], len(brands)),
        "snapshots": [{"date": d, "label": snapshot_labels[d]} for d in sorted(snapshot_labels)],
        "history": [[r["snapshot_date"], r["manufacturer"], r["country"], r["state"], r["listings"]]
                    for r in snapshots],
        "built": date.today().isoformat(),
    }


def plotly_js() -> str:
    """The plotly.js bundle shipped with the plotly Python package."""
    import plotly

    return (Path(plotly.__file__).parent / "package_data" / "plotly.min.js").read_text(encoding="utf-8")


def render(payload: dict, template: str, plotly_source: str) -> str:
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    # A "</" inside the data would end the <script> tag early.
    data = data.replace("</", "<\\/")
    page = template.replace("__DASHBOARD_DATA__", data)
    return page.replace("__PLOTLY_JS__", plotly_source)


def take_screenshots(page_path: Path, out_dir: Path) -> list[Path]:
    from playwright.sync_api import sync_playwright

    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
        for tab in ("overview", "overlap", "history"):
            page.goto(f"{page_path.resolve().as_uri()}#{tab}")
            page.wait_for_function(f"window.dashboardReady && window.dashboardReady['{tab}']",
                                   timeout=60000)
            page.wait_for_timeout(1500)
            target = out_dir / f"dashboard_{tab}.png"
            page.screenshot(path=str(target), full_page=True)
            written.append(target)
        browser.close()
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--save-snapshot", metavar="YYYY-MM-DD",
                        help="Add the main workbook's current counts to the snapshot file.")
    parser.add_argument("--label", default="Refresh", help="Label for --save-snapshot.")
    parser.add_argument("--screenshots", action="store_true",
                        help="Also save PNG screenshots to docs/images (uses Microsoft Edge).")
    args = parser.parse_args(argv)

    if args.save_snapshot:
        try:
            date.fromisoformat(args.save_snapshot)
        except ValueError:
            parser.error("--save-snapshot needs a date like 2027-01-15.")
        new_rows = snapshot_counts(bpd.read_listings(bpd.WORKBOOK), args.save_snapshot, args.label)
        write_snapshots(SNAPSHOTS, add_snapshot(read_snapshots(SNAPSHOTS), new_rows))
        print(f"Saved snapshot {args.save_snapshot}: {sum(r['listings'] for r in new_rows)} listings.")

    if not DATA_FILE.exists():
        print(f"Missing {DATA_FILE}. Run build_powerbi_data.py first.", file=sys.stderr)
        return 1
    payload = build_payload(read_table(DATA_FILE, "Locations"),
                            read_table(DATA_FILE, "LocationManufacturers"),
                            read_snapshots(SNAPSHOTS))
    OUTPUT.write_text(render(payload, TEMPLATE.read_text(encoding="utf-8"), plotly_js()),
                      encoding="utf-8")
    print(f"Wrote {OUTPUT} ({OUTPUT.stat().st_size // 1024} KB): "
          f"{len(payload['loc']['name'])} locations, {len(payload['brands'])} manufacturers, "
          f"{len(payload['snapshots'])} snapshots.")

    if args.screenshots:
        for path in take_screenshots(OUTPUT, SCREENSHOT_DIR):
            print(f"Wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
