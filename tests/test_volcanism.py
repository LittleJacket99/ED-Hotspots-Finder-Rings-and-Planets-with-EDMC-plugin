from unittest import TestCase
from unittest.mock import patch

import finder_engine as engine
import local_scan
import system_filter_search as search


class VolcanismTests(TestCase):
    def test_known_families_and_unknown_values(self):
        families = ("Metallic Magma", "Silicate Magma", "Water Magma", "Sulphur Dioxide Magma",
                    "Ammonia Magma", "Methane Magma", "Nitrogen Magma", "Water Geysers",
                    "Carbon Dioxide Geysers", "Ammonia Geysers", "Methane Geysers",
                    "Nitrogen Geysers", "Helium Geysers", "Silicate Vapour Geysers", "Rocky Magma")
        for family in families:
            expected = "Rocky Magma" if family == "Silicate Magma" else family
            for prefix in ("", "Minor ", "MAJOR   "):
                self.assertEqual(engine.volcanism_family(prefix + family.lower() + " volcanism  "), expected)
        for raw, expected in ((None, ""), ("", ""), ("None", "No Volcanism"),
                              ("No volcanism", "No Volcanism"), ("Minor Novel Magma", "Minor Novel Magma")):
            self.assertEqual(engine.volcanism_family(raw), expected)

    def test_scan_filters_all_combinations_and_both_system_paths(self):
        variants = ("Metallic Magma", "Minor Metallic Magma", "Major Metallic Magma",
                    "Rocky Magma", "Minor Rocky Magma", "Major Silicate Magma",
                    "Major Silicate Vapour Geysers", "No volcanism", None, "Future Volcanism")
        bodies = [dict(type="planet", subtype="Rocky body" if i != 1 else "Icy body",
                       name=f"Fixture {i}", is_landable=i != 4, volcanism_type=value)
                  for i, value in enumerate(variants)]
        with patch.object(engine, "query_all_systems", return_value=({"fixture": bodies}, [])), \
                patch.object(search, "enrich_system_metadata", return_value={}), \
                patch.object(search, "search_systems_by_filters", return_value=(["Fixture"], {}, {})) as discover:
            for use_manual in (False, True):
                for metallic, rocky, indices in ((False, False, range(10)), (True, False, range(3)),
                        (False, True, range(3, 6)), (True, True, range(6))):
                    config = dict(systems=["Fixture"] if use_manual else [], faction_name="Filtered",
                                  planets_enabled=True, volcanism={"Metallic Magma": metallic, "Rocky Magma": rocky})
                    rows = local_scan.run_local_scan(config)["planet_rows"]
                    self.assertEqual([row["Body"] for row in rows], [f"Fixture {i}" for i in indices])
                    self.assertEqual([row["Volcanism"] for row in rows], [variants[i] or "" for i in indices])
                    if metallic and rocky:
                        config.update(only_landables=True, planet_types={"rocky": True})
                        rows = local_scan.run_local_scan(config)["planet_rows"]
                        self.assertEqual([row["Body"] for row in rows], ["Fixture 0", "Fixture 2", "Fixture 3", "Fixture 5"])
                        config["planet_types"] = {"metal rich": True}
                        self.assertEqual(local_scan.run_local_scan(config)["planet_rows"][0]["Status"], "No Matching Volcanism")
                self.assertEqual(discover.call_count, 6)
