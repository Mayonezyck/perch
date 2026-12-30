"""Local tests for weather, the covered perch and travel. Uses no live data."""

from pathlib import Path
import tempfile
import time
from unittest import TestCase, mock
from urllib.parse import parse_qs, urlparse

from src import common
from src.rendering import art, atmosphere, scenes
from src.services import client, places, server, weather
from src.simulation import encounters
from src.simulation.birds import BIRDS

ROC = places.cities()[places.ROCHESTER]
CARD = "Cardinalis cardinalis"
SWAN = "Cygnus olor"
SUN = (3600, 36000)
STORM = dict(c=15, wind=34, direction=270, gust=60, code=95, rain=2, clouds=97)


def sample(now, **changes):
    current = dict(
        temperature_2m=12.5,
        wind_speed_10m=12,
        wind_direction_10m=125,
        wind_gusts_10m=25,
        precipitation=0,
        rain=0,
        showers=0,
        snowfall=0,
        weather_code=1,
        cloud_cover=10,
        interval=900,
        time=now,
    )
    current.update(changes)
    return dict(current=current, daily={"sunrise": [now - 3600, None], "sunset": [now + 18000, None]})


class Weather(TestCase):
    def test_input_and_units(self):
        fix = places.from_fix(43.15431, -77.621713)
        request = mock.Mock(
            return_value=sample(8000, interval=3600, precipitation=4, rain=2, showers=1, snowfall=0.7)
        )
        w = weather.fetch(fix, request, 8001)
        query = parse_qs(urlparse(request.call_args.args[0]).query)
        self.assertEqual(query["latitude"], ["43.15"])
        self.assertEqual(query["longitude"], ["-77.6"])
        self.assertEqual(w["sun"], [[4400, 26000]])
        self.assertEqual(w["rain"], 1)
        self.assertEqual(w["liquid"], 0.75)
        self.assertEqual(weather.kind(w), "Rain & snow")
        self.assertEqual(weather.sky(w, 8001, SUN)["effect"], "mix")
        self.assertFalse(weather.severe(w))

    def test_invalid_and_expired_responses(self):
        for args in [
            {"interval": 0},
            {"temperature_2m": float("nan")},
            {"cloud_cover": 101},
            {"wind_speed_10m": -1},
        ]:
            with self.assertRaises(ValueError):
                weather.fetch(ROC, lambda _: sample(8000, **args), 8000)
        for stamp in [4000, 9999]:
            with self.assertRaises(ValueError):
                weather.fetch(ROC, lambda _: sample(stamp), 8000)

    def test_cache_isolation_retry_and_expiry(self):
        with (
            tempfile.TemporaryDirectory() as data,
            mock.patch.object(server, "DATA", Path(data)),
            mock.patch.object(server, "get_json") as net,
        ):
            t = 1000000
            net.return_value = sample(t, weather_code=75, precipitation=1.2, snowfall=0.84)
            first, age = server.local_weather(ROC, t)
            self.assertEqual(age, "current")
            self.assertEqual(server.local_weather(ROC, t + 899)[0], first)
            self.assertEqual(net.call_count, 1)
            net.side_effect = OSError()
            self.assertEqual(server.local_weather(ROC, t + 900), (first, "cached"))
            self.assertEqual(server.local_weather(ROC, t + 1000), (first, "cached"))
            self.assertEqual(net.call_count, 2)
            # Nearby map cell and same named city must not share a cache.
            nearby = places.from_fix(43.15, -77.60)
            self.assertEqual(nearby.id, ROC.id)
            self.assertEqual(server.local_weather(nearby, t + 1000), (None, "unavailable"))
            self.assertEqual(server.local_weather(places.from_fix(0, -140), t + 1000), (None, "unavailable"))
            self.assertEqual(server.local_weather(ROC, t + 7200), (None, "unavailable"))
            net.side_effect = None
            net.return_value = sample(t + 7600)
            self.assertEqual(server.local_weather(ROC, t + 7600)[1], "current")

    def test_effects_sun_and_direction(self):
        for code, effect in [
            (0, "dry"),
            (3, "dry"),
            (45, "fog"),
            (55, "rain"),
            (66, "rain"),
            (73, "snow"),
            (82, "rain"),
            (86, "snow"),
            (99, "storm"),
        ]:
            sky = weather.sky(dict(STORM, code=code, rain=0), 8000, SUN)
            self.assertEqual(sky["effect"], effect)
        self.assertEqual(weather.sky(STORM, 8000, SUN)["drift"], 3)
        self.assertEqual(weather.sky(dict(STORM, direction=90), 8000, SUN)["drift"], -3)
        self.assertEqual(weather.sky(None, 8000, SUN), {"light": "day"})
        self.assertEqual(
            [weather.daylight(t, SUN) for t in (0, 3600, 8000, 36000, 41000)],
            ["night", "dawn", "day", "dusk", "night"],
        )

    def test_transparent_habitats_and_immutable_base(self):
        for site in ("pond", "sea", "shore", "yard", "woods"):
            for zoom in (1, 2, 3):
                im = (
                    art.scene(CARD, zoom=zoom)
                    if site == "yard"
                    else scenes.render(site, None, 4, "still", False, False, 0, 0, zoom)
                )
                prev = im.tobytes()
                for code in [0, 45, 63, 73, 95]:
                    sky = weather.sky(dict(STORM, code=code, rain=0), 8000, SUN)
                    covered = site in atmosphere.LAND and code == 95
                    base = atmosphere.structure(im, covered, False)
                    out = atmosphere.render(base, site, sky, 8, covered)
                    self.assertEqual(out.size, (96 * zoom, 60 * zoom))
                    self.assertEqual(out.getchannel("A").getextrema(), (0, 255))
                    self.assertNotEqual(
                        out.tobytes(), atmosphere.render(base, site, sky, 11, covered).tobytes()
                    )
                self.assertEqual(im.tobytes(), prev)
                self.assertIs(atmosphere.render(im, site, {}, 12), im)
                self.assertIs(atmosphere.render(im, None, sky, 4), im)


class Shelter(TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        for m in [client, server]:
            patch = mock.patch.object(m, "DATA", Path(folder.name))
            patch.start()
            self.addCleanup(patch.stop)
        self.widget = client.Client()
        self.addCleanup(self.widget.close)
        self.session = self.widget.data["session"]
        self.journal = self.widget.data["journal"]
        keys = [k for k in BIRDS if k != CARD][:9]
        self.journal.extend(
            dict(mode="manual" if i % 2 else "follow", key=k, city=ROC.id, id=k) for i, k in enumerate(keys)
        )
        self.journal.append(dict(self.journal[0], id="dup", city=places.search("Tokyo")[0].id))
        self.journal.append(dict(mode="offline", key=CARD, id="practice", city=ROC.id))
        self.widget.save()

    def test_tenth_species_unlocks_across_travel_with_no_practice_credit(self):
        self.assertEqual(common.life_count(self.journal), 9)
        self.assertFalse(server.shelter(self.session, "yard", STORM, False)["unlocked"])
        now = int(time.time())
        event = dict(
            visit=dict(id="real", key=CARD, until=now + 30, feeding=False, food="-", records=2),
            weather=STORM,
            city=ROC.id,
            habitat="woods",
        )
        self.assertEqual(self.widget.log(event, "follow"), "Shelter unlocked")
        self.assertEqual(self.widget.log(event, "follow"), "Already logged")
        self.assertEqual(self.journal[-1]["conditions"], "Storm")
        other = client.Client(self.widget.daemon.server_port)
        self.assertEqual(common.life_count(other.data["journal"]), 10)
        self.assertFalse(server.shelter("0" * 32, "yard", STORM, False)["unlocked"])
        self.assertFalse(server.shelter(self.session, "woods", STORM, True)["active"])
        for site in ("yard", "woods", "pond", "shore", "sea", None):
            roof = server.shelter(self.session, site, STORM, False)
            self.assertTrue(roof["unlocked"])
            self.assertEqual(roof["active"], site in ("yard", "woods"))
        self.assertFalse(server.shelter(self.session, "yard", None, False)["active"])
        self.assertFalse(server.shelter(self.session, "yard", dict(code=0, wind=2, rain=0), False)["active"])

    def test_arrivals_and_weather_share_a_snapshot(self):
        now = int(time.time())
        data = (
            {CARD: 50, SWAN: 4},
            "current",
            STORM,
            "current",
            {"yard": 1, "woods": 2, "pond": 1},
            "current",
        )
        with (
            mock.patch.object(server, "conditions", return_value=data),
            mock.patch.object(encounters, "solar", return_value=(now - 3600, now + 20000)),
            mock.patch.object(encounters.random, "random", return_value=0),
        ):
            r = self.widget.poll(ROC, False, habitat="yard")
            self.assertEqual(r["sky"]["effect"], "storm")
            self.assertEqual(r["status"], "storm")
            self.assertIsNone(r["visit"])
            self.journal.append(dict(mode="manual", key=CARD, city=ROC.id, id="tenth"))
            self.widget.save()
            r = self.widget.poll(ROC, False, habitat="yard")
            self.assertEqual(r["status"], "visiting")
            self.assertTrue(r["shelter"]["active"])
            self.assertEqual(r["visit"]["key"], CARD)
            self.assertEqual(self.widget.poll(ROC, False, habitat="yard")["visit"]["id"], r["visit"]["id"])
            self.assertEqual(self.widget.poll(ROC, False, habitat="pond")["status"], "storm")
            with mock.patch.object(encounters, "solar", return_value=(now - 40000, now - 5000)):
                r = self.widget.poll(ROC, False, habitat="yard")
                self.assertEqual(r["status"], "night")
                self.assertIsNone(r["visit"])

    def test_shelter_tuning_preserves_daylight(self):
        self.assertEqual(encounters.activity(2, SUN, STORM, True), 0)
        for storm in (STORM, dict(STORM, code=0, wind=60), dict(STORM, code=3, gust=85)):
            self.assertEqual(encounters.activity(8000, SUN, storm), 0)
            self.assertAlmostEqual(
                encounters.activity(8000, SUN, storm, True), 0.15 * encounters.activity(8000, SUN, None)
            )
        for w in (dict(STORM, code=63), dict(STORM, code=73), dict(STORM, code=0, rain=0)):
            self.assertTrue(weather.needs_cover(w))
            self.assertGreater(encounters.activity(8000, SUN, w, True), encounters.activity(8000, SUN, w))
