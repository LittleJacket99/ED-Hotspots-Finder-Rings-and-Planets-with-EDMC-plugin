"""Startup event-loop regressions using a real Tk root."""

import tkinter as tk
import unittest
from unittest.mock import Mock, call, patch

import hotspots_finder_gui_v8_final as finder
import startup_splash


class FinderStartupCloseTests(unittest.TestCase):
    def create_root(self):
        root = tk.Tk()
        root.withdraw()
        self.addCleanup(lambda: root.destroy() if root.tk.call("info", "commands", root._w) else None)
        root._apply_app_icon = Mock()
        root._check_for_updates_on_startup = Mock()
        root.mainloop = Mock()
        return root

    def run_startup(self, root):
        with patch.object(finder, "FinderV8FinalApp", return_value=root), \
                patch("startup_splash.show_startup_splash", return_value=None):
            finder.main()

    def test_close_at_startup_stops_before_lift_or_mainloop(self):
        for close_at in ("settling", "reveal", "after_lift"):
            with self.subTest(close_at=close_at):
                root = self.create_root()
                with patch.object(root, "lift", wraps=root.lift) as lift, \
                        patch.object(root, "after", wraps=root.after) as after:
                    if close_at == "settling":
                        root.after_idle(root.destroy)
                    elif close_at == "reveal":
                        root._apply_app_icon.side_effect = lambda _: root.destroy()
                    else:
                        def lift_then_queue_close():
                            tk.Tk.lift(root)
                            root.after_idle(root.destroy)

                        lift.side_effect = lift_then_queue_close
                    self.run_startup(root)
                    self.assertEqual(lift.call_count, int(close_at == "after_lift"))
                    self.assertNotIn(call(700, root._check_for_updates_on_startup), after.call_args_list)
                    root.mainloop.assert_not_called()
                    root._check_for_updates_on_startup.assert_not_called()

    def test_unrelated_tk_error_still_propagates(self):
        root = self.create_root()
        with patch.object(root, "lift", side_effect=tk.TclError("unrelated lift error")):
            with self.assertRaisesRegex(tk.TclError, "unrelated lift error"):
                self.run_startup(root)
        root.mainloop.assert_not_called()

    def test_destroy_during_staged_paint_stops_later_passes(self):
        root = self.create_root()
        with patch.object(root, "update", side_effect=root.destroy) as update, \
                patch.object(startup_splash, "_top_level_hwnd", return_value=None):
            startup_splash._install_staged_main_deiconify()
            root.deiconify()
        update.assert_called_once()
        self.assertFalse(startup_splash.window_is_open(root))

    def test_unrelated_staged_paint_error_still_propagates(self):
        root = self.create_root()
        with patch.object(root, "update", side_effect=tk.TclError("unrelated paint error")), \
                patch.object(startup_splash, "_top_level_hwnd", return_value=None):
            startup_splash._install_staged_main_deiconify()
            with self.assertRaisesRegex(tk.TclError, "unrelated paint error"):
                root.deiconify()
