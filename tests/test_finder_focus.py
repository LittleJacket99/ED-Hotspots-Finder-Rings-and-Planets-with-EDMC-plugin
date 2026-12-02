"""Regression coverage for Tk focus handling."""

import tkinter as tk
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from hotspots_finder_gui_v8_ui import FinderV8FinalBaseApp


class FocusTests(unittest.TestCase):
    def test_click_preserves_focus_when_tk_widget_is_unavailable(self):
        app = Mock()
        app._clear_input_focus = FinderV8FinalBaseApp._clear_input_focus.__get__(app)
        for error in (KeyError("popdown"), tk.TclError("focus window disappeared")):
            with self.subTest(error=error):
                app.focus_get.side_effect = error
                FinderV8FinalBaseApp._clear_input_focus_on_click(app, SimpleNamespace(widget=Mock()))
                app.focus_set.assert_not_called()
                app._is_text_input_widget.assert_not_called()

    def test_focus_moves_on_background_click_but_stays_on_input_click(self):
        app = Mock()
        app._clear_input_focus = FinderV8FinalBaseApp._clear_input_focus.__get__(app)
        entry, combo, background = Mock(), Mock(), Mock()
        app.focus_get.return_value = entry
        app._is_text_input_widget.side_effect = lambda widget: widget in (entry, combo)
        FinderV8FinalBaseApp._clear_input_focus_on_click(app, SimpleNamespace(widget=combo))
        combo.winfo_toplevel.assert_not_called()
        FinderV8FinalBaseApp._clear_input_focus_on_click(app, SimpleNamespace(widget=background))
        background.winfo_toplevel.return_value.focus_set.assert_called_once_with()
