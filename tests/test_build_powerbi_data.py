import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import build_powerbi_data as pbi  # noqa: E402


def listing(manufacturer, name, address, city="Fort Wayne", state="Indiana", zip_code="46825",
            lat=41.13, lon=-85.13, products="", other=""):
    return {"Manufacturer": manufacturer, "Other Manufacturers": other, "Dealer Name": name,
            "Address": address, "City": city, "County": "Allen County", "State/Province": state,
            "Country": "United States", "ZIP/Postal Code": zip_code, "Latitude": lat,
            "Longitude": lon, "Products": products, "Match Basis": ""}


class CleanStateTests(unittest.TestCase):
    def test_city_with_province_code(self):
        self.assertEqual(pbi.clean_state("Chambly, Qc", "Canada"), "Quebec")
        self.assertEqual(pbi.clean_state("Gloucester Ottawa, On", "Canada"), "Ontario")

    def test_codes_accents_and_variants(self):
        self.assertEqual(pbi.clean_state("Yk", "Canada"), "Yukon")
        self.assertEqual(pbi.clean_state("N.B.", "Canada"), "New Brunswick")
        self.assertEqual(pbi.clean_state("Québec", "Canada"), "Quebec")
        self.assertEqual(pbi.clean_state("Nuevo León", "Mexico"), "Nuevo Leon")
        self.assertEqual(pbi.clean_state("Pr", "United States"), "Puerto Rico")
        self.assertEqual(pbi.clean_state("Mexico", "Mexico"), "Estado de Mexico")

    def test_blank_or_country_becomes_unknown(self):
        self.assertEqual(pbi.clean_state(None, "Canada"), pbi.UNKNOWN)
        self.assertEqual(pbi.clean_state("United States", "United States"), pbi.UNKNOWN)
        self.assertEqual(pbi.clean_state("Wd", "United States"), pbi.UNKNOWN)

    def test_normal_names_unchanged(self):
        self.assertEqual(pbi.clean_state("Indiana", "United States"), "Indiana")


class MapCoordinateTests(unittest.TestCase):
    def test_swapped_pair_is_fixed_and_impossible_pair_is_dropped(self):
        self.assertEqual(pbi.map_coordinates(41.1, -85.1), (41.1, -85.1))
        self.assertEqual(pbi.map_coordinates(-89.89, 35.0), (35.0, -89.89))
        self.assertEqual(pbi.map_coordinates(25.18, 25.18), (None, None))
        self.assertEqual(pbi.map_coordinates("", None), (None, None))


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.records = [
            listing("Kubota", "MORE FARM STORE INC", "8029 N Clinton St",
                    products="Compact Track Loader; Mini Excavator", other="Bad Boy"),
            listing("Bad Boy", "More Farm Store", "8029 N Clinton Street",
                    products="Mowers", other="Kubota"),
            listing("Bobcat", "Bobcat of Somewhere", "1 Other Road", city="Warsaw",
                    zip_code="46580", lat=41.24, lon=-85.85, products="Loaders"),
        ]

    def test_co_located_listings_become_one_location(self):
        tables = pbi.build(self.records, our_brand="Bobcat")
        locations = tables["Locations"]
        self.assertEqual(len(locations), 2)
        first = locations[0]
        self.assertEqual(first["Manufacturers"], "Bad Boy, Kubota")
        self.assertEqual(first["Manufacturer Count"], 2)
        self.assertEqual(first["Dealership Type"], "Competitor")
        self.assertEqual(locations[1]["Dealership Type"], "Bobcat")
        self.assertEqual(sorted((r["Location ID"], r["Overlap With"]) for r in tables["LocationOverlap"]),
                         [(1, "Bad Boy"), (1, "Kubota"), (2, "Bobcat")])
        self.assertEqual(len(tables["LocationManufacturers"]), 3)
        products = sorted((r["Location ID"], r["Product"]) for r in tables["LocationProducts"])
        self.assertEqual(products, [(1, "Compact Track Loader"), (1, "Mini Excavator"),
                                    (1, "Mowers"), (2, "Loaders")])
        self.assertEqual([r["Location ID"] for r in tables["Listings"]], [1, 1, 2])
        self.assertEqual(pbi.overlap_mismatches(self.records, tables), 0)

    def test_write_creates_named_excel_tables(self):
        folder = Path(tempfile.mkdtemp())
        try:
            path = folder / "out.xlsx"
            pbi.write(pbi.build(self.records), path)
            workbook = load_workbook(path)
            self.assertEqual(workbook.sheetnames, ["Locations", "LocationManufacturers",
                                                   "LocationOverlap", "LocationProducts", "Listings"])
            self.assertIn("Locations", workbook["Locations"].tables)
            self.assertEqual(workbook["Locations"].max_row, 3)
            workbook.close()
        finally:
            shutil.rmtree(folder)


if __name__ == "__main__":
    unittest.main()
