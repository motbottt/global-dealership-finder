import json
import re
import tempfile
import unittest
from pathlib import Path

import build_dashboards as bd


class SnapshotCountsTest(unittest.TestCase):
    def test_counts_by_manufacturer_country_and_cleaned_state(self):
        records = [
            {"Manufacturer": "Toro", "Country": "Canada", "State/Province": "Chambly, Qc"},
            {"Manufacturer": "Toro", "Country": "Canada", "State/Province": "Quebec"},
            {"Manufacturer": "Kioti", "Country": "United States", "State/Province": "TX"},
            {"Manufacturer": "", "Country": "United States", "State/Province": "TX"},
        ]
        rows = bd.snapshot_counts(records, "2027-01-15", "Jan")
        as_tuples = {(r["manufacturer"], r["state"], r["listings"]) for r in rows}
        self.assertEqual(as_tuples, {("Toro", "Quebec", 2), ("Kioti", "Texas", 1)})
        self.assertTrue(all(r["snapshot_date"] == "2027-01-15" and r["label"] == "Jan" for r in rows))

    def test_add_snapshot_replaces_same_date(self):
        old = [{"snapshot_date": "2027-01-15", "listings": 5}, {"snapshot_date": "2026-12-10", "listings": 9}]
        new = [{"snapshot_date": "2027-01-15", "listings": 7}]
        merged = bd.add_snapshot(old, new)
        self.assertEqual(sorted(r["listings"] for r in merged), [7, 9])

    def test_write_and_read_round_trip(self):
        rows = [{"snapshot_date": "2027-01-15", "label": "Jan", "manufacturer": "Toro",
                 "country": "Canada", "state": "Quebec", "listings": 3}]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data" / "snapshots.csv"
            bd.write_snapshots(path, rows)
            self.assertEqual(bd.read_snapshots(path), rows)

    def test_missing_snapshot_file_is_empty(self):
        self.assertEqual(bd.read_snapshots(Path(tempfile.gettempdir()) / "no_such_file.csv"), [])


class OverlapMatrixTest(unittest.TestCase):
    def test_percent_of_row_brand_locations(self):
        # Brand 0 at 4 locations, 1 of them shared with brand 1. Brand 1 at 2 locations.
        matrix = bd.overlap_matrix([[0], [0], [0], [0, 1], [1]], 2)
        self.assertEqual(matrix[0][1], 25.0)
        self.assertEqual(matrix[1][0], 50.0)
        self.assertIsNone(matrix[0][0])

    def test_brand_with_no_locations(self):
        self.assertEqual(bd.overlap_matrix([[0]], 2)[1], [None, None])


class PayloadTest(unittest.TestCase):
    def setUp(self):
        self.locations = [
            {"Location ID": 2, "Dealer Name": "B Co", "City": "Austin", "State/Province": "Texas",
             "Country": "United States", "Latitude": 30.26711, "Longitude": -97.74312, "Listings": 2},
            {"Location ID": 1, "Dealer Name": "A Co", "City": "Laval", "State/Province": "Quebec",
             "Country": "Canada", "Latitude": None, "Longitude": None, "Listings": 1},
        ]
        self.manufacturers = [
            {"Location ID": 1, "Manufacturer": "Toro"},
            {"Location ID": 2, "Manufacturer": "Toro"},
            {"Location ID": 2, "Manufacturer": "Hyundai Construction Equipment"},
        ]
        self.snapshots = [{"snapshot_date": "2026-12-10", "label": "First", "manufacturer": "Toro",
                           "country": "Canada", "state": "Quebec", "listings": 1}]

    def test_columns_follow_location_id_order(self):
        payload = bd.build_payload(self.locations, self.manufacturers, self.snapshots)
        self.assertEqual(payload["brands"], ["Hyundai Construction Equipment", "Toro"])
        self.assertEqual(payload["short"], ["Hyundai CE", "Toro"])
        self.assertEqual(payload["loc"]["name"], ["A Co", "B Co"])
        self.assertEqual(payload["loc"]["m"], [[1], [0, 1]])
        self.assertEqual(payload["loc"]["lat"], [None, 30.2671])
        self.assertEqual(payload["snapshots"], [{"date": "2026-12-10", "label": "First"}])

    def test_render_embeds_data_safely(self):
        self.locations[0]["Dealer Name"] = "</script><b>x"
        payload = bd.build_payload(self.locations, self.manufacturers, [])
        page = bd.render(payload, "<script>__PLOTLY_JS__</script><script>const D = __DASHBOARD_DATA__;</script>",
                         "/*plotly*/")
        self.assertIn("/*plotly*/", page)
        self.assertEqual(page.count("</script>"), 2)
        data = re.search(r"const D = (.*);</script>$", page).group(1).replace("<\\/", "</")
        self.assertEqual(json.loads(data)["loc"]["name"][1], "</script><b>x")


if __name__ == "__main__":
    unittest.main()
