"""No network or real profile required for catalog and regional coverage checks."""

import time
import tempfile
from pathlib import Path
from unittest import TestCase, mock

from src.rendering import art, scenes
from src.services import places, server
from src.simulation import birds, encounters, habitats

ROC = places.cities()[places.ROCHESTER]


class FieldGuide(TestCase):
    def test_taxonomy_and_art(self):
        self.assertEqual(len(birds.BIRDS), 600)
        self.assertEqual(set(birds.HABITAT_BIRDS), set(habitats.NAMES))
        self.assertEqual(set(birds.BIRDS), set.union(*birds.HABITAT_BIRDS.values()))
        self.assertFalse(birds.BIRDS.keys() & birds.ALIASES.keys())
        self.assertLessEqual(set(birds.ALIASES.values()), birds.BIRDS.keys())
        self.assertEqual(len({s.name for s in birds.BIRDS.values()}), len(birds.BIRDS))
        drawings = {}
        for k, bird in birds.BIRDS.items():
            self.assertTrue(len(bird.palette) == 4 and set(bird.palette) <= art.PALETTE.keys())
            portrait = scenes.portrait(k)
            content = portrait.tobytes()
            self.assertNotIn(
                content, drawings, msg=f"Identical portraits for {k} and {drawings.get(content)}"
            )
            drawings[content] = k
            if k in birds.DUCK_COLORS:
                self.assertEqual(len(birds.DUCK_COLORS[k]), 6)
            if bird.look == "hummer":
                self.assertFalse(bird.diet)
                self.assertNotEqual(art.bird(k, "hover1").tobytes(), art.bird(k, "hover2").tobytes())
        self.assertEqual(len(drawings), 600)

    def test_field_requires_map_evidence(self):
        self.assertEqual(habitats.options(ROC, {"field": 1}), ["field"])
        self.assertNotIn("field", habitats.options(ROC, None))
        self.assertNotIn("field", habitats.options(places.from_fix(0, -140), {}))
        self.assertIn("field", habitats.options(ROC, habitats.local_snapshot(ROC)))
        self.assertIn("Sturnella neglecta", birds.HABITAT_BIRDS["field"])
        self.assertNotIn("Haliaeetus leucocephalus", birds.HABITAT_BIRDS["yard"])
        self.assertNotIn("Bubo scandiacus", birds.NOCTURNAL)
        self.assertIn("Tyto furcata", birds.NOCTURNAL)
        for species in birds.HABITAT_BIRDS["field"]:
            for snow in (True, False):
                im = scenes.render("field", species, 19, "still", snow, snow, 0, 0, 1)
                self.assertEqual(im.size, (96, 60))
                self.assertLess(im.getbbox()[1], 29)

    def test_name_changes_merge_counts(self):
        data = dict(
            results=[
                dict(taxon=dict(name=k, rank="species"), count=n)
                for k, n in [
                    ("Troglodytes hiemalis", 2),
                    ("Nannus hiemalis", 4),
                    ("Troglodytes pacificus", 5),
                    ("Nannus pacificus", 1),
                ]
            ]
        )
        with mock.patch.object(server, "get_json", return_value=data):
            self.assertEqual(server.observations(ROC, 3), {"Nannus hiemalis": 6, "Nannus pacificus": 6})

    def test_checklist_and_active_pool(self):
        records = {"Sturnella neglecta": 5, "Bubo scandiacus": 8, "Cygnus olor": 8, "Tyto furcata": 12}
        data = (records, "current", None, "unavailable", {"field": 37, "woods": 14}, "current")
        now = int(time.time())
        with (
            tempfile.TemporaryDirectory() as folder,
            mock.patch.object(server, "DATA", Path(folder)),
            mock.patch.object(server, "conditions", return_value=data),
            mock.patch.object(encounters, "solar", return_value=(now - 3600, now + 24000)),
            mock.patch.object(encounters.random, "random", return_value=0),
        ):
            payload = dict(city=ROC.id, habitat="field")
            r = server.watch(payload, "a" * 32)
            self.assertEqual(r["local"], {"Sturnella neglecta": 5, "Bubo scandiacus": 8})
            self.assertEqual(r["catalog"], len(birds.BIRDS))
            self.assertEqual(r["eligible"], len(r["local"]))
            self.assertIn(r["visit"]["key"], r["local"])
            self.assertFalse(r["visit"]["feeding"])
            self.assertFalse(r["shelter"]["active"])
            with self.assertRaises(ValueError):
                server.watch(dict(payload, offer="s"), "a" * 32)

    def test_rochester_has_new_local_visitors(self):
        for month, pool in server.EXAMPLE.items():
            self.assertTrue(pool.keys() & birds.HABITAT_BIRDS["field"], month)
            self.assertTrue(pool.keys() & birds.REGIONAL, month)
