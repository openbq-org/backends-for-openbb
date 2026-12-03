import unittest

from core import WIDGETS
from widgets_maps import maps_group_map, maps_group_table, maps_state_options, store_backdrop


class StoreMapTests(unittest.TestCase):
    def test_each_option_opens_its_state_and_preserves_store_details(self):
        table = {row["state"]: row for row in maps_group_table()}
        for option in maps_state_options():
            code = option["value"]
            with self.subTest(state=code):
                payload = maps_group_map(code)
                self.assertIsInstance(payload, dict)
                regions, stores = payload["layers"]
                self.assertEqual([item["code"] for item in regions["regions"]["items"]], [code])
                self.assertEqual(len(stores["points"]), table[code]["stores"])
                for point in stores["points"]:
                    self.assertEqual(point["props"]["state"], code)
                    self.assertEqual(point["tag"], point["label"])
                    self.assertEqual(point["size"], point["value"])

    def test_multiple_states_open_us_and_filter_stores(self):
        for codes in (["IA", "TX"], ["IA", "TX", "CA"]):
            payload = maps_group_map(",".join(codes))
            self.assertIsInstance(payload, dict)
            self.assertEqual(payload["view"]["bounds"], [-125, 24, -66, 50])
            regions, stores = payload["layers"]
            self.assertEqual(len(regions["regions"]["items"]), 49)
            self.assertEqual({p["props"]["state"] for p in stores["points"]}, set(codes))

    def test_clearing_states_shows_empty_national_map(self):
        payload = maps_group_map("")
        self.assertEqual(payload["view"]["bounds"], [-125, 24, -66, 50])
        self.assertEqual(payload["layers"][1]["points"], [])

    def test_plain_backdrop_is_declared_and_served(self):
        source, = WIDGETS["maps_group_map"]["data"]["map"]["sources"]
        self.assertEqual(maps_group_map()["basemap"]["source"], source["id"])
        self.assertEqual(source["opacity"], 1)
        tile = store_backdrop(0, 0, 0)
        self.assertEqual(tile.media_type, "image/png")
        self.assertTrue(tile.body.startswith(b"\x89PNG"))

    def test_repeated_code_uses_single_state_view(self):
        self.assertEqual(maps_group_map(" tx,TX "), maps_group_map())

    def test_grouped_pickers_offer_multiple_states(self):
        for key in ("maps_group_map", "maps_group_table"):
            param, = WIDGETS[key]["params"]
            self.assertTrue(param.get("multiSelect"))
            self.assertEqual(param["optionsEndpoint"], "/maps_state_options")
