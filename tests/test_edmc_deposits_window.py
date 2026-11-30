"""Exercise the companion results view with native Tk and synthetic deposits."""
import ast
from copy import deepcopy
import importlib
from pathlib import Path
import sys
import tkinter as tk
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch


PACKAGE = "edmc_plugin.EDHF_Alliance_Community_Deposits"


class EdmcDepositsWindowTests(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.addCleanup(self.root.destroy)
        host = SimpleNamespace(current={}, update=Mock())
        with patch.dict(sys.modules, {"theme": SimpleNamespace(theme=host)}):
            self.view = importlib.import_module(f"{PACKAGE}.results_window")
        theme = patch.object(self.view, "theme", host)
        theme.start()
        self.addCleanup(theme.stop)

    def record(self, id_, body, location=1, material="Platinum", rigs=2, **extra):
        return dict(id=id_, body=body, location_index=location, material=material,
                    rigs=rigs, latitude=35.5, longitude=-20.5, _can_report_state=True, **extra)

    def window(self, records, system="Sol"):
        window = self.view.DepositsWindow(self.root, system=system, records=records,
                                          on_track=Mock(), on_report=Mock(),
                                          report_available=lambda: True)
        self.root.update()
        return window

    def ids(self, window):
        return [window.records[index]["id"] for index in window.visible_indices]

    def test_body_suffix_preserves_hierarchy_and_falls_back_for_names(self):
        shorten = self.view._relative_body
        for body, system, expected in (
            ("Sol 2", "Sol", "2"),
            ("Sagittarius A* A 11 b a", "Sagittarius A*", "A 11 b a"),
            ("HD 123 AB Belt Cluster 2", "HD 123", "AB Belt Cluster 2"),
            ("Sol 1 A Ring", "Sol", "1 A Ring"),
            ("SOL 10 a", "sol", "10 a"),
            ("Sol", "Sol", "Sol"),
            ("Solitude 2", "Sol", "Solitude 2"),
            ("Sol Sector XY 2", "Sol", "Sol Sector XY 2"),
            ("Europa", "Sol", "Europa"),
        ):
            with self.subTest(body=body):
                self.assertEqual(shorten(body, system), expected)

    def test_natural_sort_and_row_actions_use_original_records(self):
        records = [
            self.record(1, "Sol A 11", rigs=2),
            self.record(2, "Sol A 2", 11, "Nickel", 11),
            self.record(3, "Sol A 10", rigs=10, depleted_at="2020-01-01"),
            self.record(4, "Sol A 2", 2, "platinum", "2.0"),
            self.record(5, "Sol A 2", 2, "Nickel", 11),
            self.record(6, "Sol A 2", 2, "nickel", 2),
            self.record(7, "Sol A 2", 2, "Nickel", 10),
        ]
        snapshot = deepcopy(records)
        window = self.window(records)
        self.assertEqual(self.ids(window), [6, 7, 5, 4, 2, 3, 1])
        self.assertIs(window._selected_record(), records[5])
        body, location, _, rigs = window.row_widgets[2][:4]
        self.assertEqual(body.cget("text"), "A 10")
        self.assertTrue(all(str(label.cget("anchor")) == "center" for label in (body, location, rigs)))
        headings = window.header.winfo_children()
        self.assertEqual(tuple(label.cget("text") for label in headings), self.view.COLUMNS)
        self.assertTrue(all(isinstance(label, tk.Label) for label in headings))
        self.assertEqual({str(child.cget("text")) for child in window._buttons.winfo_children()},
                         {"Start Tracking", "Status Report"})
        self.assertIn("(7)", window.title_label.cget("text"))
        body.event_generate("<ButtonPress-1>", x=10, y=10)
        self.assertIs(window._selected_record(), records[2])
        window.track_button.invoke()
        self.assertIs(window.on_track.call_args.args[0], records[2])
        window._row_clicked(SimpleNamespace(widget=body), track=True)
        self.assertIs(window.on_track.call_args.args[0], records[2])
        with patch(f"{PACKAGE}.status_report_dialog.show_status_confirmation", return_value=True):
            window.report_menu.invoke(0)
        self.assertIs(window.on_report.call_args.args[0], records[2])
        self.assertEqual(window.on_report.call_args.args[1], "active")
        self.assertEqual(records, snapshot)

        records[2] = self.record(100, "Sol 2")
        window.refresh_report_controls()
        window._track_selected()
        window._report_selected("active")
        self.assertTrue(window.track_button.instate(["disabled"]))
        self.assertEqual(window.on_track.call_count, 2)
        self.assertEqual(window.on_report.call_count, 1)

    def test_fixed_heading_geometry_scrolls_horizontally_with_rows_at_multiple_scales(self):
        for size, scaling in ((10, 1.0), (50, 1.333), (100, 2.0), (500, 2.667)):
            with self.subTest(size=size, scaling=scaling):
                self.root.tk.call("tk", "scaling", scaling)
                records = [self.record(i, f"Sol A {i}", material="Long synthetic material " * 5)
                           for i in range(size, 0, -1)]
                window = self.window(records)
                width, height = window.window.minsize()
                window.window.geometry(f"{width}x{max(height, 260)}+20+20")
                self.root.update()
                header_y = window.header.winfo_rooty()
                title_y = window.title_label.winfo_rooty()
                self.assertEqual(self.ids(window), list(range(1, size + 1)))
                self.assertEqual(len(window.table.winfo_children()), size)
                row = window.row_widgets[size - 1][0]
                row_y = row.winfo_rooty()
                window.canvas.yview_moveto(.6)
                window.canvas.xview_moveto(.6)
                self.root.update()
                self.assertGreater(window.canvas.canvasy(0), 0)
                self.assertLess(row.winfo_rooty(), row_y)
                self.assertEqual(window.header.winfo_rooty(), header_y)
                self.assertEqual(window.title_label.winfo_rooty(), title_y)
                self.assertEqual(window.header_canvas.canvasx(0), window.canvas.canvasx(0))
                for index, cell in enumerate(window.header.winfo_children()):
                    label = window.row_widgets[0][index]
                    self.assertEqual(cell.winfo_rootx(), label.winfo_rootx())
                    self.assertEqual(cell.winfo_width(), label.winfo_width())
                    self.assertGreaterEqual(cell.winfo_width(), cell.winfo_reqwidth())
                    self.assertGreaterEqual(cell.winfo_height(), cell.winfo_reqheight())
                    self.assertGreaterEqual(label.winfo_height(), label.winfo_reqheight())
                window.window.destroy()

    def test_scan_open_reopen_and_refresh_replace_only_the_expected_view(self):
        path = Path(self.view.__file__).with_name("load.py")
        tree = ast.parse(path.read_bytes())
        names = {"_start_scan", "_show_deposits_window", "_close_results_window",
                 "_handle_scan_ok", "_same_system"}
        enqueue = Mock()
        scope = dict(
            tk=tk, Any=object, DepositsWindow=self.view.DepositsWindow,
            _frame=self.root, _current_commander="Synthetic", _current_system="Sol",
            _commander_generation=2, _results_window=None, _cached_deposits=None,
            _cached_system=None, _deposits_cache_stale=False, _status=None,
            _has_pending_status_report=lambda: False, _set_busy=Mock(),
            _status_report_available=lambda *_: False, _track_record=Mock(),
            _scan_worker=Mock(), threading=SimpleNamespace(Thread=enqueue),
        )
        functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
        exec(compile(ast.Module(body=functions, type_ignores=[]), str(path), "exec"), scope)
        initial = [self.record(10, "Sol 10"), self.record(2, "Sol 2")]
        pending_module = "EDHF_Alliance_Community_Deposits.status_reports"
        with patch.dict(sys.modules, {
            pending_module: SimpleNamespace(load_pending=Mock(return_value=None), pending_report_message=Mock())
        }):
            scope["_start_scan"]()
            enqueue.assert_called_once()
            scope["_handle_scan_ok"]("Sol", initial)
            original = scope["_results_window"]
            self.assertEqual(self.ids(original), [2, 10])
            original._select(0)
            scope["_start_scan"]()
            self.assertIs(scope["_results_window"], original)
            self.assertIs(original._selected_record(), initial[0])
            original.window.destroy()
            original._track_selected()
            scope["_track_record"].assert_not_called()
            scope["_start_scan"]()
            reopened = scope["_results_window"]
            self.assertIsNot(reopened, original)
            self.assertIs(reopened._selected_record(), initial[1])
            enqueue.assert_called_once()

            scope["_deposits_cache_stale"] = True
            scope["_start_scan"]()
            self.assertEqual(enqueue.call_count, 2)
            updated = [self.record(11, "Sol 11"), self.record(2, "Sol 2", material="Silver")]
            scope["_handle_scan_ok"]("Sol", updated)
            replacement = scope["_results_window"]
            self.assertIsNot(replacement, reopened)
            self.assertFalse(reopened.window.winfo_exists())
            self.assertEqual(self.ids(replacement), [2, 11])
            self.assertIs(replacement._selected_record(), updated[1])
            replacement._track_selected()
            self.assertIs(scope["_track_record"].call_args.args[0], updated[1])
            updated[1]["shared_state"] = {"state": "depleted"}
            replacement.refresh_report_controls()
            status = replacement.row_widgets[1][self.view.COLUMNS.index("Status")]
            self.assertEqual(status.cget("text"), "Depleted")
    def test_status_report_reflows_status_column_in_place(self):
        path = Path(self.view.__file__).with_name("load.py")
        handler = next(node for node in ast.parse(path.read_bytes()).body
                       if isinstance(node, ast.FunctionDef) and node.name == "_handle_status_report_result")
        for dark, scaling in ((False, 1.333), (True, 2.0)):
            with self.subTest(dark=dark, scaling=scaling):
                self.root.tk.call("tk", "scaling", scaling)
                records = [self.record(i, f"Sol {i}", material="Synthetic " * 30)
                           for i in range(1, 21)]
                with patch.object(self.view.theme, "current",
                                  {"background": "#101010", "foreground": "#eeeeee"} if dark else 
                                  {"background": "#ffffff", "foreground": "#101010"}):
                    window = self.window(records)
                    width, _ = window.window.minsize()
                    window.window.geometry(f"{width}x260+20+20")
                    window._select(4)
                    window.canvas.xview_moveto(.3)
                    window.canvas.yview_moveto(.3)
                    self.root.update()
                    geometry = window.window.geometry()
                    selected = window._selected_record()
                    initial_widths = dict(window.column_widths)
                    scope = dict(_results_window=window, _cached_deposits=records,
                                 _status_report_inflight=None, _current_commander="Synthetic",
                                 _commander_generation=2, _status_commander_key=str.casefold)
                    exec(compile(ast.Module(body=[handler], type_ignores=[]), str(path), "exec"), scope)
                    with patch.dict(sys.modules, {"EDHF_Alliance_Community_Deposits.status_reports":
                            SimpleNamespace(load_pending=lambda _: None, pending_report_message=Mock())}):
                        for event_id, state in enumerate(("depleted", "active"), 1):
                            scope["_handle_status_report_result"](("Synthetic", 2, {
                                "id": event_id, "deposit_id": selected["id"], "state": state,
                                "commander": "Synthetic", "recorded_at": "2020-01-01",
                                "shared_state": {"state": state, "at": "2020-01-01"},
                            }, None, 200))
                            self.root.update()
                            index = self.view.COLUMN_INDEX["Status"]
                            labels = window.row_widgets[4]
                            self.assertTrue(labels[index].cget("text").startswith(state.title()))
                            self.assertGreaterEqual(labels[index].winfo_width(), labels[index].winfo_reqwidth())
                            self.assertEqual(window.window.geometry(), geometry)
                            self.assertIs(window._selected_record(), selected)
                            self.assertGreater(window.canvas.canvasy(0), 0)
                            window.canvas.xview_moveto(1)
                            self.root.update()
                            self.assertEqual(window.header_canvas.canvasx(0), window.canvas.canvasx(0))
                            for title, cell in zip(window.header.winfo_children(), labels):
                                self.assertEqual(title.winfo_rootx(), cell.winfo_rootx())
                                self.assertEqual(title.winfo_width(), cell.winfo_width())
                            self.assertLessEqual(labels[-1].winfo_rootx() + labels[-1].winfo_width(),
                                                 window.canvas.winfo_rootx() + window.canvas.winfo_width())
                            self.assertEqual({k: v for k, v in window.column_widths.items() if k != "Status"},
                                             {k: v for k, v in initial_widths.items() if k != "Status"})
                    window.window.destroy()
                    reopened = self.window(records)
                    self.assertEqual(reopened.row_widgets[4][index].cget("text"), "Active")
                    self.assertEqual(reopened.column_widths, initial_widths)
                    reopened.window.destroy()

