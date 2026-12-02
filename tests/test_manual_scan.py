"""Regression coverage for manual scan precedence and DB-first filtering."""

from contextlib import redirect_stdout
from io import StringIO
from itertools import product
import unittest
from unittest.mock import Mock, patch

import community_deposits
import finder_engine as engine
import local_scan
import system_filter_search as search


class ManualScanTests(unittest.TestCase):
    def test_manual_input_in_all_eight_output_modes(self):
        body = dict(
            name="Alpha 1", type="planet", subtype="Rocky body", is_landable=True,
            reserve_level="Pristine", rings=[
                dict(name="Alpha Ring", type="Metallic", signals=[
                    dict(name="Platinum", count=2), dict(name="Monazite", count=1),
                ]),
            ],
        )
        excluded_body = dict(name="Alpha 2", type="planet", subtype="Icy body", is_landable=False)
        deposits = [{"System": "Alpha"}, {"System": "Beta"}, {"System": "Outside"}]
        with patch.object(engine, "query_all_systems", return_value=(
            {"alpha": [body, excluded_body]}, ["Beta"],
        )), patch.object(search, "enrich_system_metadata", return_value={}), \
                patch.object(local_scan, "validate_max_distance") as validate, \
                patch.object(search, "search_systems_by_filters") as discover, \
                patch.object(search, "filter_systems_within_distance") as distance, \
                patch.object(community_deposits, "fetch_all_deposits", return_value=([], deposits)), \
                redirect_stdout(StringIO()):
            for hotspots, planets, community in product((False, True), repeat=3):
                with self.subTest(hotspots=hotspots, planets=planets, community=community):
                    result = local_scan.run_local_scan(dict(
                        systems=[" Alpha ", "Beta"], faction_name="Unrelated faction",
                        power_name="Unrelated power", power_states={"Exploited": True},
                        support_systems=True, reference_system="Unknown reference",
                        max_distance_ly="invalid", hotspots_enabled=hotspots,
                        planets_enabled=planets, community_deposits_enabled=community,
                        ring_types={"metallic": True}, materials={"platinum": True},
                        only_pristine=True, planet_types={"rocky": True}, only_landables=True,
                    ))
                    self.assertEqual(result["systems"], ["Alpha", "Beta"])
                    self.assertEqual(result["summary"]["reference_system"], "")
                    self.assertIsNone(result["summary"]["max_distance_ly"])
                    for kind in ("system", "hotspot", "planet", "community"):
                        self.assertNotIn(local_scan.DISTANCE_HEADER, result[f"{kind}_headers"])
                    alpha_hotspots = [r["Material"] for r in result["hotspot_rows"] if r["System"] == "Alpha"]
                    alpha_planets = [r["Body"] for r in result["planet_rows"] if r["System"] == "Alpha"]
                    self.assertEqual(alpha_hotspots, ["Platinum"] if hotspots else [])
                    self.assertEqual(alpha_planets, ["Alpha 1"] if planets else [])
                    self.assertEqual(result["community_rows"], deposits[:2] if community else [])
            validate.assert_not_called()
            discover.assert_not_called()
            distance.assert_not_called()

    def test_community_only_applies_reference_to_database_candidates(self):
        calls = Mock()
        calls.fetch.return_value = ([], [{"System": "Near"}, {"System": "Far"}])
        calls.distance.return_value = (["Near"], {"near": 2}, {})
        with patch.object(community_deposits, "fetch_all_deposits", calls.fetch), \
                patch.object(search, "filter_systems_within_distance", calls.distance), \
                patch.object(search, "enrich_system_metadata", return_value={}), \
                patch.object(search, "search_systems_by_filters") as discover, redirect_stdout(StringIO()):
            result = local_scan.run_local_scan(dict(
                systems=[" "], community_deposits_enabled=True,
                reference_system="Reference", max_distance_ly="7",
            ))
        self.assertEqual([call[0] for call in calls.mock_calls], ["fetch", "distance"])
        calls.distance.assert_called_once_with("Reference", ["Near", "Far"], max_distance_ly=7, cancel_event=None)
        discover.assert_not_called()
        self.assertEqual(result["systems"], ["Near"])
        self.assertEqual(result["community_rows"][0][local_scan.DISTANCE_HEADER], "2")

    def test_community_only_intersects_discovery_with_database_systems(self):
        calls = Mock()
        calls.fetch.return_value = ([], [{"System": "Near"}, {"System": "Far"}])
        calls.discover.return_value = (["Outside", "Near"], {"outside": 1, "near": 2}, {})
        config = dict(community_deposits_enabled=True, faction_name="Faction",
                      reference_system="Reference", support_systems=True)
        with patch.object(community_deposits, "fetch_all_deposits", calls.fetch), \
                patch.object(search, "search_systems_by_filters", calls.discover), \
                patch.object(search, "enrich_system_metadata", return_value={}), redirect_stdout(StringIO()):
            result = local_scan.run_local_scan(config)
            self.assertEqual([call[0] for call in calls.mock_calls], ["fetch", "discover"])
            self.assertEqual(result["systems"], ["Near"])
            self.assertEqual([row["System"] for row in result["community_rows"]], ["Near"])
            self.assertTrue(calls.discover.call_args.kwargs["support_systems"])

            calls.fetch.return_value = ([], [])
            result = local_scan.run_local_scan(config)
            self.assertEqual(result["systems"], [])
            calls.discover.assert_called_once()
