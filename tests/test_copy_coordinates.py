"""Offline tests for the existing Community Deposits context menu."""
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock

from hotspots_finder_gui_v8_ui import FinderV8FinalUIApp, format_deposit_coordinates


class CopyCoordinatesTests(unittest.TestCase):
    def test_precision_format_and_invalid_coordinates(self):
        self.assertEqual(format_deposit_coordinates("12.345678123456789", "-67.890123"),
                         "12.345678123456789 / -67.890123")
        self.assertEqual(format_deposit_coordinates(0, "0.000000"), "0 / 0")
        self.assertEqual(format_deposit_coordinates("-0.0", 42), "-0 / 42")
        self.assertEqual(format_deposit_coordinates("-1e-7", "180"), "-0.0000001 / 180")
        for latitude, longitude in [(None, 5), ("", 5), ("NaN", 5), ("inf", 5),
                                    (91, 0), (0, -181), ("12,34", 0), ("1_2", 12), (False, 8)]:
            with self.subTest(latitude=latitude, longitude=longitude):
                self.assertIsNone(format_deposit_coordinates(latitude, longitude))

    def test_right_clicked_deposit_controls_copy_even_with_multiple_selected(self):
        tree = MagicMock()
        tree.identify_row.return_value = "second"
        tree.selection.return_value = ("first", "second")
        tree.__getitem__ = Mock(return_value=("Latitude", "Longitude"))
        tree.set.side_effect = lambda iid, column: {("second", "Latitude"): "0",
                                                   ("second", "Longitude"): "-12.4356"}[iid, column]
        app = SimpleNamespace(community_tree=tree, planet_tree=object(), _selected_context_iids=lambda: ["first", "second"],
                              _selected_context_systems=lambda: ["Sol"], _show_custom_popup=Mock(),
                              _copy_context_row=Mock(), _copy_context_system=Mock(),
                              clipboard_clear=Mock(), clipboard_append=Mock())
        app._copy_deposit_coordinates = lambda value: FinderV8FinalUIApp._copy_deposit_coordinates(app, value)
        event = SimpleNamespace(widget=tree, y=20, x_root=10, y_root=30)
        FinderV8FinalUIApp._show_result_context_menu(app, event)
        _, copy, enabled = next(item for item in app._show_custom_popup.call_args.args[0]
                                if item and item[0] == "Copy Coordinates")
        self.assertTrue(enabled)
        copy()
        app.clipboard_append.assert_called_once_with("0 / -12.4356")
        tree.selection_set.assert_not_called()
        tree.set.side_effect = None
        tree.set.return_value = ""
        FinderV8FinalUIApp._show_result_context_menu(app, event)
        item = next(item for item in app._show_custom_popup.call_args.args[0]
                    if item and item[0] == "Copy Coordinates")
        self.assertFalse(item[2])


