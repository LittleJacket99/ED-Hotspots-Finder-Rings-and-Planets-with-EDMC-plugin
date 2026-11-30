
"""Support Systems reuses the existing Spansh request with per-state limits."""
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import local_scan
import system_filter_search as search


class SupportSystemsTests(unittest.TestCase):
    def test_state_specific_inclusive_boundaries_and_existing_filters(self):
        rows = []
        for state, values in [("Fortified", [19, 20, 21]), ("Stronghold", [29, 30, 31]),
                              ("Exploited", [10]), ("Unoccupied", [5])]:
            for distance in values:
                rows.append(dict(name=f"{state} {distance}", power_state=state, distance=distance,
                                 controlling_power="A Power", controlling_minor_faction="A Faction"))
        rows.extend([
            dict(name="Wrong faction", power_state="Stronghold", distance=15,
                 controlling_power="A Power", controlling_minor_faction="Different"),
            dict(name="Wrong power", power_state="Fortified", distance=15,
                 controlling_power="Different", controlling_minor_faction="A Faction"),
            dict(name="Missing distance", power_state="Stronghold",
                 controlling_power="A Power", controlling_minor_faction="A Faction"),
        ])
        with patch.object(search, "canonicalize_system_name", return_value="Sol"), \
                patch.object(search, "canonicalize_faction_name", return_value="A Faction"), \
                patch.object(search.engine, "request_with_retries",
                             return_value=SimpleNamespace(json=lambda: {"results": rows, "count": len(rows)})) as api:
            config = local_scan.normalize_config(dict(reference_system="sol", max_distance_ly="7",
                                                      support_systems=True, faction_name="A Faction",
                                                      power_name="A Power", power_states={"Exploited": True}))
            systems, distances, _ = local_scan._resolve_systems(config)
            self.assertEqual(systems, ["Fortified 19", "Fortified 20", "Stronghold 29", "Stronghold 30"])
            self.assertEqual(list(distances.values()), [19, 20, 29, 30])
            filters = api.call_args.kwargs["json"]["filters"]
            self.assertEqual(filters["distance"]["max"], "30")
            self.assertEqual(filters["power_state"]["value"], ["Fortified", "Stronghold"])
            self.assertEqual(filters["controlling_power"]["value"], ["A Power"])
            self.assertEqual(filters["controlling_minor_faction"]["value"], "A Faction")
    def test_manual_systems_override_political_filters_and_keep_reference_distance(self):
        settings = dict(faction_name="Incompatible", power_name="Other Power",
                        power_states={"Exploited": True}, support_systems=True,
                        materials={"platinum": True}, ring_types={"metallic": True},
                        planet_types={"rocky": True}, only_landables=True)
        manual = local_scan.normalize_config(dict(settings, systems=[" Sol "]))
        self.assertEqual(manual["systems"], ["Sol"])
        self.assertEqual((manual["faction_name"], manual["power_name"]), ("", ""))
        self.assertFalse(any(manual["power_states"].values()))
        self.assertFalse(manual["support_systems"])
        for name, key in (("materials", "platinum"), ("ring_types", "metallic"), ("planet_types", "rocky")):
            self.assertTrue(manual[name][key])
        self.assertTrue(manual["only_landables"])
        with patch.object(search, "enrich_system_metadata", return_value={}), \
                patch.object(search, "search_systems_by_filters") as discovery:
            self.assertEqual(local_scan._resolve_systems(manual)[0], ["Sol"])
            discovery.assert_not_called()
        referenced = local_scan.normalize_config(dict(settings, systems=["Sol"],
                                                       reference_system="Reference", max_distance_ly="7"))
        with patch.object(search, "filter_systems_within_distance", return_value=(["Sol"], {}, {})) as distance:
            self.assertEqual(local_scan._resolve_systems(referenced)[0], ["Sol"])
            distance.assert_called_once_with("Reference", ["Sol"], max_distance_ly=7, cancel_event=None)
        restored = local_scan.normalize_config(dict(settings, systems=[], reference_system="Reference"))
        self.assertEqual((restored["faction_name"], restored["power_name"]), ("Incompatible", "Other Power"))
        self.assertTrue(restored["power_states"]["Exploited"])
        self.assertTrue(restored["support_systems"])

    def test_reference_missing_or_invalid_never_executes_system_search(self):
        with self.assertRaisesRegex(local_scan.LocalScanError, "Reference system"):
            local_scan.normalize_config({"support_systems": True, "reference_system": " "})
        with patch.object(search, "canonicalize_system_name", side_effect=ValueError("System not found")), \
                patch.object(search, "_query_spansh_systems") as api:
            config = local_scan.normalize_config({"support_systems": True, "reference_system": "unknown"})
            with self.assertRaisesRegex(ValueError, "System not found"):
                local_scan._resolve_systems(config)
            api.assert_not_called()

