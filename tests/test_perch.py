"""Offline regression checks. Run with /usr/bin/python3 -B -m unittest from the repository root."""

from unittest import TestCase, mock
from datetime import date, datetime
import tempfile, random
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from gi.repository import GLib

from src.rendering import art
from src.services import client, location, places, server
from src.simulation import encounters
from src.simulation.birds import BIRDS

CARD = "Cardinalis cardinalis"
GOLD = "Spinus tristis"
R = places.cities()[places.ROCHESTER]
SUN = (3600, 36000)


class Model(TestCase):
    def test_month_and_light(self):
        for month in range(1, 13):
            pool = server.EXAMPLE[str(month)]
            self.assertTrue(set(pool) <= set(BIRDS))
            self.assertGreater(len(pool), 25)
        self.assertEqual(encounters.activity(50, SUN, None), 0)
        self.assertEqual(encounters.activity(36601, SUN, None), 0)
        self.assertGreater(encounters.activity(6300, SUN, None), encounters.activity(20000, SUN, None))
        sunrise, sunset = encounters.solar(R, date(2026, 12, 29))
        self.assertEqual(datetime.fromtimestamp(sunrise, R.tz).hour, 7)
        self.assertEqual(datetime.fromtimestamp(sunset, R.tz).hour, 16)

    def test_weather(self):
        calm = dict(c=12, rain=0, wind=10, code=1)
        rain = dict(calm, rain=0.75, wind=23, code=63)
        self.assertLess(encounters.activity(8000, SUN, rain), encounters.activity(8000, SUN, calm))
        self.assertEqual(encounters.activity(8000, SUN, dict(calm, code=95)), 0)

    def test_food_never_invents_birds(self):
        pool = {CARD: 40, GOLD: 40}
        baseline = encounters.weights(pool, "-", None, False)
        n = encounters.weights(pool, "n", None, False)
        self.assertEqual(set(n), set(pool))
        self.assertAlmostEqual(n[CARD], baseline[CARD])
        self.assertAlmostEqual(n[GOLD] / baseline[GOLD], 1.22)

    def test_stable_visits_quiet_and_expiry(self):
        pool = {CARD: 40}
        state = encounters.evolve({}, 7000, pool, SUN, None, practice=True)
        self.assertEqual(state["portions"], 23)
        self.assertEqual(state["visit"]["key"], CARD)
        visit = state["visit"]["id"]
        for i in range(20):
            state = encounters.evolve(state, 7001, pool, SUN, None)
            self.assertEqual(state["visit"]["id"], visit)
            self.assertEqual(state["portions"], 23)
        state = encounters.evolve(state, 7002, pool, SUN, None, offer="n")
        self.assertIsNone(state["visit"])
        self.assertIsNone(encounters.evolve(state, 7091, pool, SUN, None)["visit"])
        self.assertEqual(encounters.evolve(state, 7002 + 86400, pool, SUN, None)["food"], "-")

    def test_offline_day(self):
        rng = random.Random(16)
        state = {}
        arrivals = set()
        for now in range(0, 43000, 5):
            state = encounters.evolve(state, now, server.EXAMPLE["12"], SUN, None, rng=rng)
            if state["visit"]:
                self.assertTrue(2700 <= now < 36600)
                self.assertIn(state["visit"]["key"], server.EXAMPLE["12"])
                arrivals.add(state["visit"]["id"])
        self.assertGreater(len(arrivals), 10)
        self.assertLess(len(arrivals), 250)
        self.assertGreaterEqual(state["portions"], 0)

    def test_sprites(self):
        for key, info in BIRDS.items():
            self.assertEqual(art.scene(key).size, (192, 120))
            self.assertTrue(set(info.diet) <= set("sntm"))
            for pose in ["look", "peck", "up", "down", "blink"]:
                self.assertIsNotNone(art.bird(key, pose, True).getbbox())


class Travel(TestCase):
    def test_approval_is_not_a_position(self):
        errors, ready = [], []
        locator = location.Locator(self.fail, errors.append, lambda: ready.append(True))
        locator.pending = "/request"
        with mock.patch.object(GLib, "timeout_add_seconds", return_value=123) as timer:
            locator.respond(None, None, "/request", None, None, GLib.Variant("(ua{sv})", (0, {})), None)
        timer.assert_called_once_with(15, locator.timeout)
        self.assertEqual(ready, [True])
        self.assertIsNone(locator.last)
        locator.timeout()
        self.assertIn("returned no location", errors[0])
        self.assertFalse(locator.live)

    def test_rejection_and_service_error_are_distinct(self):
        for number, expected in [(1, "declined"), (2, "couldn’t start")]:
            errors = []
            locator = location.Locator(self.fail, errors.append, self.fail)
            locator.pending = "/request"
            locator.respond(None, None, "/request", None, None, GLib.Variant("(ua{sv})", (number, {})), None)
            self.assertIn(expected, errors[0])
            self.assertFalse(locator.live)

    def test_search(self):
        self.assertEqual(places.search("Rochester, NY")[0], R)
        self.assertEqual(places.search("NYC")[0].zone, "America/New_York")
        self.assertEqual(places.search("Tokyo")[0].zone, "Asia/Tokyo")
        self.assertEqual(places.search("Sao Paulo BR")[0].country, "BR")

    def test_portal_travel(self):
        seen = []
        locator = location.Locator(seen.append, self.fail)
        locator.handle = "/sample"

        def fix(lat, lon):
            params = GLib.Variant(
                "(oa{sv})",
                ("/sample", {"Latitude": GLib.Variant("d", lat), "Longitude": GLib.Variant("d", lon)}),
            )
            locator.update(None, None, None, None, None, params, None)

        fix(43.155, -77.612)
        fix(43.16, -77.61)
        fix(42.886, -78.878)
        locator.handle = None
        locator.stop()
        fix(51.5, -0.13)
        self.assertEqual([c.label for c in seen], ["Rochester, NY", "Buffalo, NY"])


class Api(TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        for module in [server, client]:
            sub = mock.patch.object(module, "DATA", Path(root.name))
            sub.start()
            self.addCleanup(sub.stop)
        self.widget = client.Client()
        self.addCleanup(self.widget.close)

    def test_local_and_no_network(self):
        self.assertEqual(self.widget.daemon.server_address[0], "127.0.0.1")
        with mock.patch.object(server, "get_json", side_effect=AssertionError("network")) as net:
            first = self.widget.poll(R, True)
            self.assertIsNotNone(first["visit"])
            self.assertEqual(first["visit"], self.widget.poll(R, True)["visit"])
            self.assertEqual(self.widget.poll(R, True, "m")["status"], "quiet")
            net.assert_not_called()

    def test_validation(self):
        for payload in [
            b"{}",
            b'{"city":99999999}',
            b'{"city":5134086,"offer":"bogus"}',
            b'{"city":5134086,"lat":1}',
        ]:
            req = Request(
                self.widget.url,
                data=payload,
                headers={"Content-Type": "application/json", "X-Perch-Session": "0" * 32},
            )
            with self.assertRaises(HTTPError) as error:
                urlopen(req)
            self.assertEqual(error.exception.code, 400)

    def test_collection(self):
        first = self.widget.poll(R, True)
        self.assertEqual(self.widget.log(first, "offline"), "New species")
        self.assertEqual(self.widget.log(first, "offline"), "Already logged")
        first["visit"]["id"] = "live"
        self.assertEqual(self.widget.log(first, "manual"), "New species")
        first["city"] = places.search("Buffalo NY")[0].id
        first["visit"]["id"] = "travel"
        self.assertEqual(self.widget.log(first, "follow"), "First here")
        self.assertEqual(self.widget.log(first, "follow", first["visit"]["until"]), "It flew away")
        other = client.Client(port=self.widget.daemon.server_port)
        self.assertEqual(len(other.data["journal"]), 3)
        self.assertEqual(other.data["session"], self.widget.data["session"])

    def test_service_loss(self):
        with mock.patch.object(server, "get_json", side_effect=OSError()):
            data = self.widget.poll(R, False)
            self.assertEqual(data["records"], "snapshot")
            self.assertEqual(data["weather_status"], "unavailable")
            abroad = self.widget.poll(places.search("Tokyo")[0], False)
            self.assertEqual(abroad["status"], "unavailable")
            self.assertIsNone(abroad["visit"])
