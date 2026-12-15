"""Build the Power BI data file from the main workbook.

Reads `Dealer_Locations_core_oems_NA_expanded.xlsx` (All Dealers) and writes
`powerbi/Dealer_Dashboard_Data.xlsx` with these Excel tables:

  Locations             one row per physical dealer location (co-located listings
                        from different manufacturers are merged into one location)
  LocationManufacturers one row per manufacturer at each location  -> "Manufacturers" filter
  LocationOverlap       the same rows, column "Overlap With"         -> "Overlap With" filter
  LocationProducts      one row per product label at each location   -> "Products" filter
  Listings              every manufacturer listing, with its Location ID (for reference)

The main workbook is only read, never changed. State/province names are cleaned
here (for example "Chambly, Qc" -> "Quebec") so the Location filter has one entry
per state or province.

Usage:
    .venv\\Scripts\\python.exe build_powerbi_data.py
    .venv\\Scripts\\python.exe build_powerbi_data.py --our-brand Bobcat
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import tempfile
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.worksheet.table import Table, TableStyleInfo

import match_colocated_dealers as mcd

ROOT = Path(__file__).resolve().parent
WORKBOOK = ROOT / "Dealer_Locations_core_oems_NA_expanded.xlsx"
OUTPUT = ROOT / "powerbi" / "Dealer_Dashboard_Data.xlsx"
OUR_BRAND = "Bobcat"
UNKNOWN = "(unknown)"

CANADA_CODES = {
    "AB": "Alberta", "BC": "British Columbia", "MB": "Manitoba", "NB": "New Brunswick",
    "NL": "Newfoundland and Labrador", "NS": "Nova Scotia", "NT": "Northwest Territories",
    "NU": "Nunavut", "ON": "Ontario", "PE": "Prince Edward Island", "QC": "Quebec",
    "SK": "Saskatchewan", "YT": "Yukon", "YK": "Yukon",
}
US_CODES = {
    "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California",
    "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware", "DC": "District of Columbia",
    "FL": "Florida", "GA": "Georgia", "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois",
    "IN": "Indiana", "IA": "Iowa", "KS": "Kansas", "KY": "Kentucky", "LA": "Louisiana",
    "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts", "MI": "Michigan",
    "MN": "Minnesota", "MS": "Mississippi", "MO": "Missouri", "MT": "Montana",
    "NE": "Nebraska", "NV": "Nevada", "NH": "New Hampshire", "NJ": "New Jersey",
    "NM": "New Mexico", "NY": "New York", "NC": "North Carolina", "ND": "North Dakota",
    "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon", "PA": "Pennsylvania", "PR": "Puerto Rico",
    "RI": "Rhode Island", "SC": "South Carolina", "SD": "South Dakota", "TN": "Tennessee",
    "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia", "WA": "Washington",
    "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming",
}
NAME_FIXES = {
    ("Canada", "N.B."): "New Brunswick",
    ("Canada", "Newfoundland"): "Newfoundland and Labrador",
    ("Canada", "Northern Territories"): "Northwest Territories",
    ("Canada", "Yukon Territory"): "Yukon",
    ("Mexico", "Baja California S"): "Baja California Sur",
    ("Mexico", "Cdmx"): "Mexico City",
    ("Mexico", "Mexico"): "Estado de Mexico",  # the state of Mexico, not the country
}
COUNTRY_NAMES = {"United States", "Canada", "Mexico"}


def _plain(text: str) -> str:
    """Remove accents: 'Québec' -> 'Quebec', 'Nuevo León' -> 'Nuevo Leon'."""
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


def clean_state(value: object, country: object) -> str:
    country = str(country or "").strip()
    text = _plain(re.sub(r"\s+", " ", str(value or "")).strip())
    if (country, text) in NAME_FIXES:
        return NAME_FIXES[(country, text)]
    if not text or text in COUNTRY_NAMES:
        return UNKNOWN
    codes = CANADA_CODES if country == "Canada" else US_CODES if country == "United States" else {}
    # "Chambly, Qc" or "Winnipeg, Mb": a city followed by a province code.
    match = re.search(r",\s*([A-Za-z]{2})$", text)
    if match and match.group(1).upper() in codes:
        return codes[match.group(1).upper()]
    if text.upper() in codes:
        return codes[text.upper()]
    if country == "United States" and len(text) == 2:
        return UNKNOWN  # an unrecognised two-letter code
    return text


def to_float(value: object) -> float | None:
    return mcd.to_float(value)


def _in_north_america(lat: float, lon: float) -> bool:
    return 14 <= lat <= 72 and -170 <= lon <= -50


def map_coordinates(lat_value: object, lon_value: object) -> tuple[float | None, float | None]:
    """Coordinates for the map. Swapped pairs (a known issue in some locator data) are
    swapped back; anything outside North America is left blank instead of misplotted."""
    lat, lon = to_float(lat_value), to_float(lon_value)
    if lat is None or lon is None:
        return None, None
    if _in_north_america(lat, lon):
        return lat, lon
    if _in_north_america(lon, lat):
        return lon, lat
    return None, None


def read_listings(path: Path) -> list[dict]:
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = workbook["All Dealers"].iter_rows(values_only=True)
        header = [str(h) for h in next(rows)]
        return [dict(zip(header, values)) for values in rows if any(values)]
    finally:
        workbook.close()


def split_products(value: object) -> list[str]:
    seen, out = set(), []
    for part in re.split(r"[;\n]", str(value or "")):
        label = re.sub(r"\s+", " ", part).strip()
        if label and label.casefold() not in seen:
            seen.add(label.casefold())
            out.append(label)
    return out


def build(records: list[dict], our_brand: str = OUR_BRAND) -> dict[str, list[dict]]:
    """Return the Power BI tables as lists of row dicts."""
    names = mcd.NameNormalizer({str(r.get("Manufacturer") or "") for r in records})
    listings = [mcd.Listing(i, r, names) for i, r in enumerate(records)]
    confirmed, _review = mcd.find_pairs(listings)
    uf = mcd.UnionFind(len(listings))
    for pair in confirmed:
        uf.union(pair["_a"], pair["_b"])
    members: dict[int, list[int]] = defaultdict(list)
    for index in range(len(listings)):
        members[uf.find(index)].append(index)

    tables: dict[str, list[dict]] = {k: [] for k in (
        "Locations", "LocationManufacturers", "LocationOverlap", "LocationProducts", "Listings")}
    ordered = sorted(members.values(), key=min)
    for location_id, group in enumerate(ordered, start=1):
        group = sorted(group)
        manufacturers = sorted({str(records[i].get("Manufacturer") or "").strip() for i in group}
                               - {""}, key=str.casefold)
        name_counts = Counter(str(records[i].get("Dealer Name") or "").strip().casefold()
                              for i in group)
        # Show the name most of the listings use; ties go to the first listing.
        main = max(group, key=lambda i: (
            name_counts[str(records[i].get("Dealer Name") or "").strip().casefold()], -i))
        rec = records[main]
        lat, lon = map_coordinates(rec.get("Latitude"), rec.get("Longitude"))
        if lat is None or lon is None:
            for i in group:
                la, lo = map_coordinates(records[i].get("Latitude"), records[i].get("Longitude"))
                if la is not None and lo is not None:
                    lat, lon = la, lo
                    break
        tables["Locations"].append({
            "Location ID": location_id,
            "Dealer Name": str(rec.get("Dealer Name") or "").strip(),
            "Address": str(rec.get("Address") or "").strip(),
            "City": str(rec.get("City") or "").strip(),
            "County": str(rec.get("County") or "").strip(),
            "State/Province": clean_state(rec.get("State/Province"), rec.get("Country")),
            "Country": str(rec.get("Country") or "").strip(),
            "ZIP/Postal Code": str(rec.get("ZIP/Postal Code") or "").strip(),
            "Latitude": lat,
            "Longitude": lon,
            "Manufacturers": ", ".join(manufacturers),
            "Manufacturer Count": len(manufacturers),
            "Dealership Type": our_brand if our_brand in manufacturers else "Competitor",
            "Listings": len(group),
        })
        for manufacturer in manufacturers:
            tables["LocationManufacturers"].append(
                {"Location ID": location_id, "Manufacturer": manufacturer})
            tables["LocationOverlap"].append(
                {"Location ID": location_id, "Overlap With": manufacturer})
        seen_products: set[tuple[str, str]] = set()
        for i in group:
            manufacturer = str(records[i].get("Manufacturer") or "").strip()
            for product in split_products(records[i].get("Products")):
                key = (manufacturer, product.casefold())
                if key not in seen_products:
                    seen_products.add(key)
                    tables["LocationProducts"].append({
                        "Location ID": location_id, "Manufacturer": manufacturer,
                        "Product": product})
        for i in group:
            r = records[i]
            tables["Listings"].append({
                "Listing ID": i + 1, "Location ID": location_id,
                "Manufacturer": str(r.get("Manufacturer") or "").strip(),
                "Dealer Name": str(r.get("Dealer Name") or "").strip(),
                "Address": str(r.get("Address") or "").strip(),
                "City": str(r.get("City") or "").strip(),
                "State/Province": clean_state(r.get("State/Province"), r.get("Country")),
                "Country": str(r.get("Country") or "").strip(),
                "Products": str(r.get("Products") or "").strip(),
            })
    tables["Listings"].sort(key=lambda row: row["Listing ID"])
    return tables


def overlap_mismatches(records: list[dict], tables: dict[str, list[dict]]) -> int:
    """Rows whose 'Other Manufacturers' differs from the merged locations (should be 0)."""
    location_of = {row["Listing ID"] - 1: row["Location ID"] for row in tables["Listings"]}
    manufacturers_at = defaultdict(set)
    for row in tables["LocationManufacturers"]:
        manufacturers_at[row["Location ID"]].add(row["Manufacturer"])
    bad = 0
    for i, record in enumerate(records):
        own = str(record.get("Manufacturer") or "").strip()
        listed = {m.strip() for m in str(record.get("Other Manufacturers") or "").split(",") if m.strip()}
        if listed != manufacturers_at[location_of[i]] - {own}:
            bad += 1
    return bad


def write(tables: dict[str, list[dict]], path: Path) -> None:
    lock = path.with_name(f"~${path.name}")
    if lock.exists():
        raise SystemExit(f"{path.name} is open in Excel. Close it and run again.")
    path.parent.mkdir(parents=True, exist_ok=True)
    workbook = Workbook()
    workbook.remove(workbook.active)
    for name, rows in tables.items():
        sheet = workbook.create_sheet(name)
        columns = list(rows[0].keys()) if rows else ["Location ID"]
        sheet.append(columns)
        for row in rows:
            sheet.append([row.get(c) for c in columns])
        if sheet.max_row < 2:  # an Excel table needs at least one data row
            sheet.append([None] * len(columns))
        last = sheet.cell(row=sheet.max_row, column=len(columns)).coordinate
        table = Table(displayName=name, ref=f"A1:{last}")
        table.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
        sheet.add_table(table)
        sheet.freeze_panes = "A2"
        for index, column in enumerate(columns, start=1):
            width = max([len(str(column))] + [len(str(r.get(column) or "")) for r in rows[:300]])
            sheet.column_dimensions[sheet.cell(row=1, column=index).column_letter].width = min(width + 2, 60)
    handle, temp_name = tempfile.mkstemp(prefix=".powerbi_", suffix=".tmp.xlsx", dir=path.parent)
    os.close(handle)
    temp = Path(temp_name)
    try:
        workbook.save(temp)
        try:
            os.replace(temp, path)
        except PermissionError:
            raise SystemExit(f"Cannot write {path.name}. Close it in Excel or Power BI and run again.")
    finally:
        if temp.exists():
            temp.unlink()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--workbook", type=Path, default=WORKBOOK)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--our-brand", default=OUR_BRAND,
                        help="Brand shown as its own Dealership Type; every other location is 'Competitor'.")
    args = parser.parse_args()
    if not args.workbook.exists():
        raise SystemExit(f"Workbook not found: {args.workbook}")
    records = read_listings(args.workbook)
    tables = build(records, args.our_brand)
    write(tables, args.output)
    locations = tables["Locations"]
    print(f"Power BI data written: {args.output}")
    print(f"  listings: {len(records)} | locations: {len(locations)} | "
          f"locations with 2+ manufacturers: {sum(r['Manufacturer Count'] > 1 for r in locations)}")
    print(f"  states/provinces: {len({(r['Country'], r['State/Province']) for r in locations})} | "
          f"product labels: {len({r['Product'] for r in tables['LocationProducts']})}")
    print(f"  locations with no usable map position: "
          f"{sum(r['Latitude'] is None for r in locations)}")
    print(f"  rows where 'Other Manufacturers' differs from the merged locations: "
          f"{overlap_mismatches(records, tables)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
