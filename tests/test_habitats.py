"""Regression checks for map gating, habitat state and travel. No network required."""

from unittest import TestCase, mock
from urllib.parse import unquote_plus
from urllib.error import HTTPError
import tempfile
import time
from pathlib import Path

from gi.repository import GLib

from src.rendering import scenes
from src.services import client, places, server
from src.services.location import Locator
from src.simulation import encounters, habitats
from src.simulation.birds import BIRDS, HABITAT_BIRDS, NOCTURNAL

ROC = places.cities()[places.ROCHESTER]
PACIFIC = places.from_fix(0, -140)
DESERT = places.from_fix(24, 15)
SWAN = "Cygnus olor"
OWL = "Strix varia"
CARDINAL = "Cardinalis cardinalis"


class Geography(TestCase):
    def test_every_osm_selector_checks_30km(self):
        query = unquote_plus(habitats.url(ROC)).split("?data=")[1]
        self.assertEqual(query.count("out count;"), 5)
        self.assertEqual(query.count("(around:30000,43.15,-77.62)"), 11)
        self.assertNotIn("out geom", query)
        self.assertIn("pond", query)
        self.assertIn("residential", query)
        response = {"elements": [dict(type="count", tags={"total": str(i)}) for i in [0, 1, 0, 0, 0]]}
        result = habitats.survey(ROC, lambda url: response)
        self.assertEqual(habitats.options(ROC, result), ["pond"])
        response["remark"] = "timeout"
        with self.assertRaises(ValueError):
            habitats.survey(ROC, lambda url: response)

    def test_ocean_is_not_a_desert(self):
        self.assertEqual(habitats.options(PACIFIC, {}), ["sea"])
        self.assertEqual(habitats.options(PACIFIC, None), ["sea"])
        self.assertEqual(habitats.options(DESERT, {}), [])
        self.assertEqual(habitats.options(DESERT, None), [])
        self.assertFalse(habitats.offshore(ROC.lat, ROC.lon))
        self.assertTrue(habitats.offshore(0, 0))
        self.assertEqual(habitats.options(ROC, {"woods": 1, "shore": 1}), ["woods", "shore"])
        self.assertEqual(habitats.options(ROC, {}), [])

    def test_no_remote_city_snap(self):
        self.assertLess(PACIFIC.id, 0)
        self.assertEqual(places.lookup(PACIFIC.id), PACIFIC)
        self.assertEqual(places.search("0,-140")[0], PACIFIC)
        self.assertEqual(places.from_fix(10, -180), places.from_fix(10, 180))
        self.assertEqual(places.from_fix(43.15431, -77.621713).grid, (863, -1552))
        for grid in [[0, -2800], [0, 1], ["x", "y"], [0, 9999]]:
            with self.assertRaises(ValueError):
                places.station(ROC.id, grid)

    def test_portal_moves_offshore_and_back(self):
        results = []
        loc = Locator(results.append, self.fail)
        loc.handle = "/sample"
        for lat, lon in [(43.15, -77.62), (0, -140), (43.15, -77.62)]:
            args = GLib.Variant(
                "(oa{sv})",
                ("/sample", {"Latitude": GLib.Variant("d", lat), "Longitude": GLib.Variant("d", lon)}),
            )
            loc.update(None, None, None, None, None, args, None)
        self.assertEqual([c.id for c in results], [ROC.id, PACIFIC.id, ROC.id])
        self.assertNotIn("-77.62", unquote_plus(habitats.url(results[0])))

    def test_all_art(self):
        self.assertEqual(set.union(*HABITAT_BIRDS.values()), set(BIRDS))
        for site, keys in HABITAT_BIRDS.items():
            for k in keys:
                self.assertIsNotNone(scenes.portrait(k).getbbox())
                if site != "yard":
                    sprite = scenes.render(site, k, 23, "still", False, False, 0, 0, 2)
                    self.assertEqual(sprite.size, (192, 120))
                    self.assertTrue(sprite.getbbox()[1] < 80)
        self.assertNotIn(SWAN, HABITAT_BIRDS["yard"])
        self.assertIn(SWAN, HABITAT_BIRDS["pond"])


class HabitatAPI(TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for m in [server, client]:
            patch = mock.patch.object(m, "DATA", Path(tmp.name))
            patch.start()
            self.addCleanup(patch.stop)
        self.c = client.Client()
        self.addCleanup(self.c.close)

    def test_switch_preserves_state_and_practice_journal(self):
        with mock.patch.object(server, "get_json", side_effect=AssertionError()) as net:
            initial = self.c.poll(ROC, True)
            self.assertEqual(initial["habitat"], "yard")
            for site in ["pond", "shore", "woods"]:
                r = self.c.poll(ROC, True, habitat=site)
                self.assertEqual(r["habitat"], site)
                self.assertEqual(r["servings"], 0)
                self.assertIn(r["visit"]["key"], HABITAT_BIRDS[site])
                self.assertNotIn(r["visit"]["key"], NOCTURNAL)
                self.assertFalse(r["visit"]["feeding"])
                self.c.log(r, "offline")
                self.assertEqual(self.c.data["journal"][-1]["habitat"], site)
            new = self.c.poll(ROC, True)
            self.assertEqual(new["visit"]["id"], initial["visit"]["id"])
            self.assertEqual(new["servings"], initial["servings"])
            with self.assertRaises(HTTPError):
                self.c.poll(ROC, True, "s", habitat="pond")
            net.assert_not_called()

    def test_offshore_and_inland_failure(self):
        with mock.patch.object(server, "get_json", side_effect=OSError()):
            r = self.c.poll(PACIFIC, False, habitat="yard")
            self.assertEqual(r["habitats"], {"sea": 0})
            self.assertEqual(r["habitat"], "sea")
            self.assertIsNone(r["visit"])
            self.assertEqual(r["food"], "-")
            with self.assertRaises(HTTPError):
                self.c.poll(PACIFIC, False, "s")
            land = self.c.poll(DESERT, False)
            self.assertEqual(land["status"], "map_offline")
            self.assertIsNone(land["habitat"])
            self.assertIsNone(land["visit"])

    def test_night_watch_and_unavailable_request(self):
        data = ({CARDINAL: 50, SWAN: 85, OWL: 10}, "current", None, "offline", {"woods": 2}, "current")
        now = int(time.time())
        with (
            mock.patch.object(server, "conditions", return_value=data),
            mock.patch.object(encounters, "solar", return_value=(now - 20000, now - 3600)),
            mock.patch.object(encounters.random, "random", return_value=0),
        ):
            r = self.c.poll(ROC, False, habitat="pond")
            self.assertEqual(r["habitat"], "woods")
            self.assertEqual(r["visit"]["key"], OWL)
            self.assertEqual(r["habitats"], {"woods": 2})
