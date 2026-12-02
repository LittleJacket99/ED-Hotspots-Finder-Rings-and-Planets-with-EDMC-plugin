"""Finder-only settings and native resize tests, with temporary config and no HTTP."""
import copy
from itertools import product
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import tkinter as tk
from tkinter import ttk
import unittest
from unittest.mock import patch

import app_settings
import community_deposits
import finder_distance
import local_scan
import system_filter_search
import ui_scale_runtime
import hotspots_finder_gui_v8_final as final_gui

ROOT = Path(__file__).resolve().parents[1]


def descendants(widget):
    for child in widget.winfo_children():
        yield child
        yield from descendants(child)


class DistancePolicyTests(unittest.TestCase):
    def test_regular_system_loading_still_follows_pages_without_load_all_action(self):
        from unittest.mock import Mock
        session = Mock()
        payloads = [dict(status="ok", deposits=[], next_cursor="second-page"),
                    dict(status="ok", deposits=[], next_cursor=None)]
        session.get.side_effect = [SimpleNamespace(status_code=200, json=lambda p=p: p) for p in payloads]
        with patch.object(community_deposits, "_read_api_key", return_value="synthetic"):
            community_deposits.fetch_system_deposits("Synthetic System", session=session, commander="Synthetic")
        self.assertEqual(session.get.call_count, 2)
        self.assertEqual(session.get.call_args_list[0].kwargs["params"], dict(system="Synthetic System"))
        self.assertEqual(session.get.call_args_list[1].kwargs["params"], dict(system="Synthetic System", cursor="second-page"))

    def test_effective_filter_validation_and_finite_values(self):
        for value in ("100", 100, 0.5, "2,5"):
            expected = float(str(value).replace(",", "."))
            self.assertEqual(system_filter_search._validate_max_distance(value), expected)
            self.assertEqual(local_scan.normalize_config(dict(reference_system="Sol", max_distance_ly=value))["max_distance_ly"], expected)
        for value in (101, 300, 0, -1, None, True, "bad", "NaN", "Infinity", float("nan")):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    finder_distance.validate_max_distance(value)
        for value in (101, "NaN", "Infinity", -1):
            with self.assertRaises(local_scan.LocalScanError):
                local_scan.normalize_config(dict(reference_system="Sol", max_distance_ly=value))

    def test_old_config_normalized_without_write_and_unrelated_values_preserved(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            path = Path(directory) / "config.json"
            with patch.object(app_settings, "APP_DATA_DIR", Path(directory)), patch.object(app_settings, "CONFIG_PATH", path):
                for value, expected in ((300, 100), (-1, 50), ("bad", 50), ("NaN", 50), (True, 50), (30, 30)):
                    path.write_text(__import__("json").dumps(dict(unrelated="keep", v8_settings=dict(startup=dict(max_distance_ly=value)))), encoding="utf-8")
                    original = path.read_bytes()
                    loaded = app_settings.load_settings()
                    self.assertEqual(loaded["startup"]["max_distance_ly"], expected)
                    self.assertEqual(path.read_bytes(), original)
                    app_settings.save_settings(loaded)
                    self.assertEqual(app_settings.load_settings()["startup"]["max_distance_ly"], expected)
                    self.assertEqual(__import__("json").loads(path.read_text())["unrelated"], "keep")


class FinderGuiSettingsTests(unittest.TestCase):
    def test_manual_scan_keeps_gui_system_filters_for_the_next_scan(self):
        app = self.create_app()
        app.systems_text.insert("1.0", "Alpha")
        app.faction_var.set("Synthetic Faction")
        app.power_var.set("Synthetic Power")
        app.power_state_vars["Exploited"].set(True)
        app.support_systems_var.set(True)
        app.reference_system_var.set("Synthetic Reference")
        app.max_distance_var.set("")

        manual = local_scan.normalize_config(app._collect_config())
        self.assertEqual(manual["systems"], ["Alpha"])
        self.assertEqual(manual["reference_system"], "")
        self.assertEqual(app.max_distance_var.get(), "")
        self.assertEqual(app.reference_system_var.get(), "Synthetic Reference")

        app.systems_text.delete("1.0", "end")
        restored = local_scan.normalize_config(app._collect_config())
        self.assertEqual(restored["faction_name"], "Synthetic Faction")
        self.assertEqual(restored["power_name"], "Synthetic Power")
        self.assertTrue(restored["power_states"]["Exploited"])
        self.assertTrue(restored["support_systems"])
        self.assertEqual(restored["reference_system"], "Synthetic Reference")
        self.assertEqual(app.max_distance_var.get(), "50")

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT)
        self.original_streams = sys.stdout, sys.stderr
        self.manager_methods = [(cls, name, getattr(cls, name)) for cls, names in
                                ((tk.Place, ("place", "place_configure")),
                                 (tk.Pack, ("pack", "pack_configure")),
                                 (tk.Grid, ("grid", "grid_configure"))) for name in names]
        self.scaling_state = ui_scale_runtime._SCALE, ui_scale_runtime._INSTALLED
        self.patches = [patch.object(app_settings, "APP_DATA_DIR", Path(self.temp.name)),
                        patch.object(app_settings, "CONFIG_PATH", Path(self.temp.name) / "config.json"),
                        patch("rhinospotter_sync_service.inspect_source", side_effect=ValueError("synthetic source")),
                        patch.object(final_gui.FinderV8FinalApp, "_apply_app_icon"),
                        patch("requests.sessions.Session.request", side_effect=AssertionError("No HTTP allowed")),
                        patch("hotspots_finder_gui_v8_settings.messagebox.showerror")]
        self.mocks = [p.start() for p in self.patches]
        self.apps = []

    def tearDown(self):
        for app in reversed(self.apps):
            self.destroy_app(app)
        sys.stdout, sys.stderr = self.original_streams
        for patcher in reversed(self.patches):
            patcher.stop()
        for cls, name, method in self.manager_methods:
            setattr(cls, name, method)
        ui_scale_runtime._SCALE, ui_scale_runtime._INSTALLED = self.scaling_state
        self.temp.cleanup()

    def destroy_app(self, app):
        try:
            if app.winfo_exists():
                app.update_idletasks()
                for timer in app.tk.call("after", "info"):
                    app.tk.call("after", "cancel", timer)
                app.destroy()
        except tk.TclError:
            pass
        sys.stdout, sys.stderr = self.original_streams

    def create_app(self, *, distance=30, remember=False, theme="deep_black", scale=1.0, keep_saved=False):
        if not keep_saved:
            saved = copy.deepcopy(app_settings.DEFAULT_SETTINGS)
            saved["startup"].update(max_distance_ly=distance, remember_last_filters=remember)
            saved["last_filters"] = dict(max_distance_ly="80", reference_system="Remembered system") if remember else {}
            saved["application"].update(theme=theme, ui_scale=scale, check_updates_on_startup=False)
            app_settings.save_settings(saved)
        app = final_gui.FinderV8FinalApp()
        self.apps.append(app)
        app.attributes("-alpha", 1)
        app.deiconify()
        app.update()
        return app

    def test_reference_tables_appends_rhino_guide_at_every_theme_and_scale(self):
        url = ("https://docs.google.com/document/d/"
               "1wfvkE73ZEhlvdhVZMjIpyzr5cAsceY4xPWTGdG2yEmo/edit?tab=t.0")
        for theme, scale in product(("deep_black", "green_warm"), final_gui.UI_SCALE_LABELS.values()):
            with self.subTest(theme=theme, scale=scale):
                app = self.create_app(theme=theme, scale=scale)
                try:
                    app.reference_tables_button.invoke()
                    popup = app._custom_popup
                    app.update()
                    rows = [w for w in descendants(popup) if isinstance(w, tk.Label)]
                    self.assertEqual([w["text"] for w in rows],
                                     ["Minerals Table", "Volcanism Table", "Rhino Mining Guide"])
                    guide = rows[-1]
                    for row in rows:
                        self.assertTrue(row.winfo_ismapped())
                        self.assertGreaterEqual(row.winfo_width(), row.winfo_reqwidth())
                        self.assertGreaterEqual(row.winfo_height(), row.winfo_reqheight())
                    for option in ("bg", "fg", "font", "anchor", "padx", "pady", "cursor"):
                        self.assertEqual(guide[option], rows[0][option])
                    self.assertEqual(guide["bg"], app.MENU_BG)
                    self.assertGreaterEqual(popup.winfo_width(), app.reference_tables_button.winfo_width())
                    with patch.object(final_gui.ui_theme.webbrowser, "open") as browser:
                        guide.event_generate("<ButtonRelease-1>", x=4, y=4)
                        app.update_idletasks()
                        browser.assert_called_once_with(url, new=2)
                    self.assertIsNone(app._custom_popup)
                finally:
                    self.destroy_app(app)

    def test_settings_theme_changes_in_place_and_matches_restart(self):
        def colors(window):
            result = []
            for widget in (window, *descendants(window)):
                options = ("bg", "fg", "activebackground", "activeforeground",
                           "insertbackground", "highlightbackground", "highlightcolor")
                result.append(tuple((key, widget.cget(key)) for key in options
                                    if key in widget.keys()))
            return result

        expected = {}
        for theme in ("green_warm", "deep_black"):
            app = self.create_app(theme=theme)
            app._open_settings_dialog()
            app.update()
            expected[theme] = colors(app._settings_window)
            if theme == "green_warm":
                self.destroy_app(app)

        window = app._settings_window
        combo = next(w for w in descendants(window)
                     if isinstance(w, ttk.Combobox) and "Green Warm" in w["values"])
        for theme in ("green_warm", "deep_black", "green_warm"):
            with self.subTest(theme=theme):
                combo.set(final_gui.THEME_NAMES[theme])
                combo.event_generate("<<ComboboxSelected>>")
                app.update()
                self.assertIs(app._settings_window, window)
                self.assertEqual(app._selected_theme_name(), theme)
                self.assertEqual(colors(window), expected[theme])
                palette = final_gui.visual_theme.THEMES[theme]
                self.assertEqual(ttk.Style(app).lookup("TCombobox", "fieldbackground"),
                                 palette["field"])

        next(w for w in window.winfo_children()
             if isinstance(w, tk.Button) and w["text"] == "Save").invoke()
        app.update()
        app._open_settings_dialog()
        app.update()
        self.assertIs(app._settings_window, window)
        self.assertEqual(combo.get(), "Green Warm")
        self.assertEqual(colors(window), expected["green_warm"])
        self.destroy_app(app)

        restarted = self.create_app(keep_saved=True)
        restarted._open_settings_dialog()
        restarted.update()
        self.assertEqual(restarted._selected_theme_name(), "green_warm")
        self.assertEqual(colors(restarted._settings_window), expected["green_warm"])

    def test_result_names_are_short_only_in_display_cells(self):
        from tkinter import font as tkfont
        from unittest.mock import patch

        sector = "Col 285 Sector VW-F b13-1"
        hotspots = [
            dict(System=sector, Body=sector + " 1", Ring=sector + " 1 A Ring", Commodity="Gold"),
            dict(System=sector, Body=sector + " 2", Ring=sector + " 2 B Ring", Commodity="Silver"),
            dict(System="HIP 61911", Body="HIP 61911 A 5", Ring="HIP  61911 A 5 C Ring", Commodity="Gold"),
            dict(System="HIP 61911", Body="HIP 61911 B 1", Ring="HIP 61911 A 5 A Ring", Commodity="Silver"),
        ]
        planets = [
            dict(System=sector, Body=sector + " 2 a"),
            dict(System=sector, Body=sector + " AB 2"),
            dict(System="HIP 61911", Body="HIP 61911 A 4 d a"),
            dict(System="HIP 61911", Body="HIP 61911 Prime"),
            dict(System="HIP 61911", Body=""),
        ]
        community = [
            dict(System=sector, Body=sector + " 8 e", Latitude="0", Longitude="-12.3456"),
            dict(System=sector, Body=sector + " 8 E", Latitude="42", Longitude="0"),
            dict(System="HIP 61911", Body="HIP 61911 9 D"),
            dict(System="Sol", Body="Solitude 2"),
        ]
        cases = (
            ("hotspots", hotspots, ["1", "2", "A 5", "B 1"]),
            ("planets", planets, ["2 a", "AB 2", "A 4 d a", "HIP 61911 Prime", ""]),
            ("community", community, ["8 e", "8 E", "9 D", "Solitude 2"]),
        )
        snapshot = copy.deepcopy(cases)
        for theme, scale in (("deep_black", 1.0), ("green_warm", 1.25)):
            with self.subTest(theme=theme, scale=scale):
                app = self.create_app(theme=theme, scale=scale)
                for table, records, expected_bodies in cases:
                    headers = list(dict.fromkeys(key for row in records for key in row))
                    app._set_filter_dataset(table, headers, records)
                    tree = app._table_trees[table]
                    iids = tree.get_children("")
                    self.assertEqual([tree.set(iid, "Body") for iid in iids], expected_bodies)
                    self.assertEqual([app._system_for_iid(tree, iid) for iid in iids],
                                     [record["System"] for record in records])
                    exported_headers, exported_rows = app._visible_tree_data(tree)
                    self.assertEqual(exported_headers, headers)
                    for column in ("Body", "Ring"):
                        if column in headers:
                            index = headers.index(column)
                            self.assertEqual([row[index] for row in exported_rows],
                                             [record[column] for record in records])
                    width = int(tree.column("Body", "width"))
                    font = tkfont.nametofont("TkDefaultFont")
                    self.assertTrue(all(font.measure(body) < width for body in expected_bodies))
                    if table == "hotspots":
                        self.assertEqual([tree.set(iid, "Ring") for iid in iids],
                                         ["A Ring", "B Ring", "C Ring", "HIP 61911 A 5 A Ring"])
                        for _ in range(2):
                            app._toggle_direct_sort(table, "Body")
                            exported = app._visible_tree_data(tree)[1]
                            self.assertEqual([row[headers.index("Body")] for row in exported],
                                             sorted((row["Body"] for row in records), key=str.casefold,
                                                    reverse=app._body_sort_state[table] == "desc"))
                    if table == "community":
                        with patch.object(app, "_copy_text") as copied:
                            app._context_tree = tree
                            tree.selection_set(iids[1])
                            app._copy_context_row()
                            self.assertIn(sector + " 8 E", copied.call_args.args[0])
                        self.assertIn(sector + " 8 e", app._choices_for_column(table, "Body"))
                        self.assertIn(sector + " 8 E", app._choices_for_column(table, "Body"))
                        app._set_column_filter(table, "Body", sector + " 8 E")
                        self.assertEqual([tree.set(iid, "Body") for iid in tree.get_children("")], ["8 E"])
                        self.assertEqual(int(tree.column("Body", "width")), width)
                self.destroy_app(app)
                self.apps.remove(app)
        self.assertEqual(cases, snapshot)

    def test_community_distance_compacts_by_system_and_keeps_numeric_sort_data(self):
        records = [
            {"System": "Alpha", "Body": "Alpha 2", "Distance (LY)": 10.0},
            {"System": "Alpha", "Body": "Alpha 4", "Distance (LY)": 10.0},
            {"System": "Beta", "Body": "Beta 1", "Distance (LY)": 10.0},
            {"System": "Gamma", "Body": "Gamma 3", "Distance (LY)": 2.0},
        ]
        original = copy.deepcopy(records)
        headers = ["System", "Distance (LY)", "Body"]
        for theme in ("deep_black", "green_warm"):
            app = self.create_app(theme=theme)
            app._set_filter_dataset("community", headers, records)
            tree = app.community_tree

            def check_display():
                previous = None
                for iid in tree.get_children(""):
                    system = app._system_for_iid(tree, iid)
                    value = tree.set(iid, "Distance (LY)")
                    self.assertEqual(value == "", system == previous)
                    previous = system

            check_display()
            for _ in range(2):
                app._toggle_direct_sort("community", "Distance (LY)")
                check_display()
            for _ in range(2):
                app._toggle_direct_sort("community", "Body")
                check_display()
            tree["displaycolumns"] = ("Body", "Distance (LY)", "System")
            app.update()
            check_display()
            app._set_column_filter("community", "System", "Alpha")
            self.assertEqual(len(tree.get_children("")), 2)
            check_display()
            self.assertEqual(app._column_filter_rows["community"], original)
            self.destroy_app(app)
            self.apps.remove(app)
        self.assertEqual(records, original)

    def test_autosize_uses_visible_cells_for_initial_and_manual_sizing(self):
        from tkinter import font as tkfont
        app = self.create_app()
        sector = "Col 285 Sector ZC-E b14-2"
        long_system = sector + " long " * 20
        body = long_system + " A 8 e"
        headers = ["System", "Body", "Ring", "Material"]
        records = [dict(System=long_system, Body=body, Ring=body + " A Ring", Material="Iridium"),
                   dict(System=long_system, Body=body, Ring=body + " A Ring", Material="Long " * 100)]
        app._autosize_next_populate.add(app.hotspot_tree)
        app._set_filter_dataset("hotspots", headers, records)
        tree = app.hotspot_tree
        first, second = tree.get_children("")
        self.assertEqual((tree.set(first, "Body"), tree.set(first, "Ring")), ("A 8 e", "A Ring"))
        self.assertEqual((tree.set(second, "Body"), tree.set(second, "Ring")), ("", ""))
        font = tkfont.nametofont("TkDefaultFont")
        for column in ("Body", "Ring"):
            width = int(tree.column(column, "width"))
            self.assertLess(width, font.measure(body))
            app._autosize_single_column(tree, column)
            self.assertEqual(int(tree.column(column, "width")), width)
        self.assertEqual(int(tree.column("Material", "width")), 360)
        self.assertEqual(app._tree_result_value(tree, first, "Body"), body)
        self.assertEqual(tree.set(first, "System"), long_system)

    def test_result_dropdown_scrolls_to_and_selects_offscreen_option(self):
        for theme, scale in (("deep_black", 1.0), ("green_warm", 1.25)):
            with self.subTest(theme=theme, scale=scale):
                app = self.create_app(theme=theme, scale=scale)
                for count in (2, 40):
                    values = [f"Option {index:02d}" for index in range(count)]
                    with patch.object(app, "_choices_for_column", return_value=values), \
                            patch.object(app, "_set_column_filter") as select, \
                            patch.object(app, "winfo_pointerx", return_value=app.winfo_screenwidth()-1), \
                            patch.object(app, "winfo_pointery", return_value=app.winfo_screenheight()-1):
                        app._show_column_filter("planets", "Volcano")
                        popup = app._custom_popup
                        app.update()
                        self.assertLessEqual(popup.winfo_rootx()+popup.winfo_width(), popup.winfo_screenwidth())
                        self.assertLessEqual(popup.winfo_rooty()+popup.winfo_height(), popup.winfo_screenheight())
                        canvas = next(w for w in descendants(popup) if isinstance(w, tk.Canvas))
                        scrollbars = [w for w in descendants(popup) if isinstance(w, ttk.Scrollbar)]
                        self.assertEqual(len(scrollbars), int(count > 2))
                        if scrollbars:
                            table_scroll = app.planet_tree.yview()
                            self.assertTrue(scrollbars[0].winfo_ismapped())
                            canvas.event_generate("<MouseWheel>", delta=-120)
                            app.update_idletasks()
                            self.assertGreater(canvas.yview()[0], 0)
                            self.assertEqual(app.planet_tree.yview(), table_scroll)
                            popup.tk.call(str(scrollbars[0].cget("command")), "moveto", "1")
                            app.update_idletasks()
                            self.assertEqual(canvas.yview()[1], 1)
                        entry = next(w for w in descendants(canvas)
                                     if isinstance(w, tk.Label) and w.cget("text") == values[-1])
                        entry.event_generate("<ButtonRelease-1>", x=4, y=4)
                        app.update_idletasks()
                        select.assert_called_once_with("planets", "Volcano", values[-1])
                self.destroy_app(app)
                self.apps.remove(app)

    def default_entry(self, app):
        window = app._settings_window
        label = next(w for w in descendants(window) if isinstance(w, tk.Label) and w.cget("text") == "Default Max LY")
        return next(w for w in label.master.winfo_children() if isinstance(w, tk.Entry))

    def save(self, app):
        next(w for w in app._settings_window.winfo_children() if isinstance(w, tk.Button) and w.cget("text") == "Save").invoke()
        app.update()

    def test_setting_updates_filter_live_manual_filter_does_not_replace_default_and_restart(self):
        app = self.create_app(remember=True)
        self.assertEqual(app.max_distance_var.get(), "30")
        self.assertEqual(app.reference_system_var.get(), "Remembered system")
        app.max_distance_var.set("70")
        self.assertEqual(app_settings.load_settings()["startup"]["max_distance_ly"], 30)
        entry = self.default_entry(app)
        entry.delete(0, "end")
        entry.insert(0, "45")
        self.save(app)
        self.assertEqual(app.max_distance_var.get(), "45")
        app.max_distance_var.set("80")
        app._open_settings_dialog()
        self.save(app)  # Unchanged default must not overwrite this session's manual filter.
        self.assertEqual(app.max_distance_var.get(), "80")
        self.assertEqual(app_settings.load_settings()["startup"]["max_distance_ly"], 45)
        self.destroy_app(app)
        restarted = self.create_app(keep_saved=True)
        self.assertEqual(restarted.max_distance_var.get(), "45")

    def test_commander_selector_adds_switches_and_restores_profiles(self):
        app = self.create_app(theme="green_warm")

        def selector(app):
            label = next(w for w in descendants(app._settings_window)
                         if isinstance(w, tk.Label) and w.cget("text") == "Commander")
            return next(w for w in label.master.winfo_children() if isinstance(w, ttk.Combobox))

        with patch.object(final_gui.FinderV8FinalApp, "_community_credentials_changed") as refresh, \
                patch("edmc_plugin.EDHF_Alliance_Community_Deposits.api_credentials.store_api_key") as store:
            for name in ("  Alpha  ", "Beta", "aLPHA"):
                app._open_settings_dialog()
                combo = selector(app)
                combo.set(name)
                self.save(app)
            self.assertEqual(app.v8_settings["community_api"], {
                "commander": "aLPHA", "commanders": ["aLPHA", "Beta"],
            })
            app._open_settings_dialog()
            combo = selector(app)
            key = next(w for w in combo.master.winfo_children()
                       if isinstance(w, tk.Entry) and w.cget("show") == "*")
            key.insert(0, "fixture-secret-for-alpha")
            combo.current(1)
            combo.event_generate("<<ComboboxSelected>>")
            app.update()
            self.assertEqual(key.get(), "")
            self.assertEqual(app.v8_settings["community_api"]["commander"], "Beta")
            refresh.assert_called_with("Beta")
            self.save(app)
            store.assert_not_called()
            self.destroy_app(app)
            restarted = self.create_app(keep_saved=True)
            self.assertEqual(selector(restarted).get(), "Beta")
            self.assertEqual(selector(restarted).cget("values"), ("aLPHA", "Beta"))

    def test_commander_settings_without_permission_label_or_background_probe(self):
        for theme in ("deep_black", "green_warm"):
            with self.subTest(theme=theme), \
                    patch.object(community_deposits, "profile_access") as probe, \
                    patch.object(community_deposits, "fetch_all_deposits") as fetch:
                app = self.create_app(theme=theme)
                app._open_settings_dialog()
                app.update()
                self.assertFalse(hasattr(app, "community_access_var"))
                window = app._settings_window
                label = next(w for w in descendants(window)
                             if isinstance(w, tk.Label) and w.cget("text") == "Commander")
                combo = next(w for w in label.master.winfo_children() if isinstance(w, ttk.Combobox))
                key = next(w for w in label.master.winfo_children()
                           if isinstance(w, tk.Entry) and w.cget("show") == "*")
                key.insert(0, "synthetic-unused-key")
                generation = app._community_credentials_generation
                combo.set("Synthetic Commander")
                combo.event_generate("<<ComboboxSelected>>")
                app.update()
                self.assertEqual(key.get(), "")
                self.assertEqual(app._active_community_commander(), "Synthetic Commander")
                self.assertGreater(app._community_credentials_generation, generation)
                self.assertLess(combo.winfo_y() + combo.winfo_height(), key.winfo_y())
                self.assertLessEqual(combo.winfo_x() + combo.winfo_width(), combo.master.winfo_width())
                texts = []
                for widget in descendants(window):
                    if isinstance(widget, tk.Label):
                        variable = widget.cget("textvariable")
                        texts.append(str(widget.getvar(variable)) if variable else str(widget.cget("text")))
                self.assertNotIn("Permissions not checked", texts)
                self.assertNotIn("Checking permissions…", texts)
                probe.assert_not_called()
                fetch.assert_not_called()
                self.destroy_app(app)
                self.apps.remove(app)

    def test_invalid_settings_are_rejected_and_old_large_values_start_safely(self):
        app = self.create_app(distance=250)
        self.assertEqual(app.max_distance_var.get(), "100")
        entry = self.default_entry(app)
        for text in ("101", "NaN", "Infinity", "-1"):
            entry.delete(0, "end")
            entry.insert(0, text)
            self.save(app)
            self.assertEqual(app.max_distance_var.get(), "100")
        self.assertEqual(self.mocks[-1].call_count, 4)

    def test_sections_credits_and_repository_link_in_both_themes(self):
        for theme in ("deep_black", "green_warm"):
            app = self.create_app(theme=theme)
            texts = [w.cget("text") for w in descendants(app) if isinstance(w, (tk.Label, tk.Button, tk.Checkbutton))]
            self.assertIn("Alliance Community Deposits", texts)
            self.assertIn("max 100 Ly", texts)
            self.assertIn("Developed by CMDR LittleJacket", texts)
            self.assertFalse(any("Load All" in text for text in texts))
            self.assertFalse(hasattr(type(app), "start_load_all_deposits"))
            link = next(w for w in descendants(app._settings_window) if isinstance(w, tk.Label) and w.cget("text") == "GitHub Repository")
            credit = next(w for w in descendants(app._settings_window) if isinstance(w, tk.Label) and w.cget("text") == "Developed by CMDR LittleJacket")
            self.assertEqual(credit.cget("bg"), final_gui.visual_theme.THEMES[theme]["bg"])
            for label in (credit, link):
                self.assertLessEqual(label.winfo_reqwidth(), label.winfo_width())
            with patch.object(final_gui.ui_theme.webbrowser, "open_new_tab") as browser:
                link.event_generate("<Button-1>")
                browser.assert_called_once_with("https://github.com/LittleJacket99/ED-Hotspots-Finder-Rings-and-Planets-with-EDMC-plugin")
            self.assertLessEqual(link.winfo_x() + link.winfo_width(), link.master.winfo_width())
            self.destroy_app(app)

    def test_volcanism_menu_groups_and_combines_filters_without_changing_cells(self):
        app = self.create_app()
        variants = ["Minor Metallic Magma", "Major Metallic Magma", "Silicate Magma",
                    "Major Water Geysers", "Minor Water Geysers", "Silicate Vapour Geysers", "", "None"]
        rows = [{"System": "Fixture", "Body": f"Fixture {i}", "Landable": "No" if i == 1 else "Yes",
                 "Volcanism": value} for i, value in enumerate(variants)]
        app._set_filter_dataset("planets", list(rows[0]), rows)
        app.notebook.select(1)
        app.update()
        tree = app.planet_tree
        self.assertEqual(set(app._choices_for_column("planets", "Volcanism")),
                         {"", "Metallic Magma", "Rocky Magma", "Water Geysers",
                          "Silicate Vapour Geysers", "No Volcanism"})
        body = tree.bbox(tree.get_children()[0], "Volcanism")
        x = body[0] + body[2] // 2
        self.assertEqual(tree.identify_region(x, 5), "heading")
        tree.event_generate("<Button-3>", x=x, y=5)
        app.update()
        popup = app._custom_popup
        self.assertIsNotNone(popup)
        for family in ("Metallic Magma", "Water Geysers"):
            widget = next(w for w in descendants(popup) if isinstance(w, tk.Label) and w.cget("text") == family)
            widget.event_generate("<ButtonRelease-1>", x=4, y=4)
            app.update()
        self.assertEqual(app._column_filter_state["planets"]["Volcanism"],
                         frozenset(("Metallic Magma", "Water Geysers")))
        app._set_column_filter("planets", "Landable", "Yes")
        self.assertEqual([tree.set(iid, "Volcanism") for iid in tree.get_children()],
                         [variants[i] for i in (0, 3, 4)])
        all_label = next(w for w in descendants(popup) if isinstance(w, tk.Label) and w.cget("text") == "All")
        all_label.event_generate("<ButtonRelease-1>", x=4, y=4)
        app.update()
        self.assertIsNone(app._column_filter_state["planets"]["Volcanism"])
        self.assertEqual(len(tree.get_children()), 7)

    def test_volcanism_controls_align_and_preferences_roundtrip(self):
        for theme, scale in (("deep_black", 1.0), ("green_warm", 1.25)):
            with self.subTest(theme=theme, scale=scale):
                app = self.create_app(theme=theme, scale=scale, remember=True)
                controls = {w.cget("text"): w for w in descendants(app._planets_box)
                            if isinstance(w, (tk.Checkbutton, tk.Label))}
                self.assertEqual(controls["Volcanism"].winfo_y(), controls["Planet types"].winfo_y())
                for family, planet_type in (("Metallic Magma", "Metal Rich"), ("Rocky Magma", "HMC")):
                    widget = controls[family]
                    self.assertEqual(widget.winfo_y(), controls[planet_type].winfo_y())
                    self.assertEqual(widget.winfo_x(), controls["Only Landables"].winfo_x())
                    self.assertLessEqual(widget.winfo_reqwidth(), widget.winfo_width())
                self.assertFalse(any(var.get() for var in app.volcanism_vars.values()))
                app.volcanism_vars["Rocky Magma"].set(True)
                app._save_last_filters_if_enabled()
                self.destroy_app(app)
                self.apps.remove(app)
                reopened = self.create_app(keep_saved=True)
                self.assertTrue(reopened.volcanism_vars["Rocky Magma"].get())
                reopened.planets_enabled.set(False)
                reopened._clear_scan_filters()
                self.assertFalse(reopened.planets_enabled.get())
                self.assertFalse(any(var.get() for var in reopened.volcanism_vars.values()))
                self.destroy_app(reopened)
                self.apps.remove(reopened)

    def test_system_headings_sort_numeric_values_without_reformatting(self):
        app = self.create_app()
        metadata = {
            "alpha": {"Population": 1200, "Powerplay Progress": 0.10801},
            "beta": {"Population": 90, "Powerplay Progress": 0.023},
            "gamma": {"Population": "2.500", "Powerplay Progress": "10,80%"},
            "delta": {},
        }
        headers, rows = local_scan._build_system_results(
            ["Gamma", "Delta", "Alpha", "Beta"], {}, metadata, False)
        app._scan_complete(dict(system_headers=headers, system_rows=rows))
        tree = app.systems_result_tree
        labels = {tree.set(iid, "System"): tree.item(iid, "values") for iid in tree.get_children("")}
        for column, expected in (
            ("Population", ["Beta", "Alpha", "Gamma", "Delta"]),
            ("Powerplay Progress", ["Beta", "Gamma", "Alpha", "Delta"]),
            ("System", ["Alpha", "Beta", "Delta", "Gamma"]),
        ):
            tree.tk.call(tree.heading(column, "command"))
            self.assertEqual([tree.set(iid, "System") for iid in tree.get_children("")], expected)
            tree.tk.call(tree.heading(column, "command"))
            descending = list(reversed(expected)) if column == "System" else list(reversed(expected[:-1])) + [expected[-1]]
            self.assertEqual([tree.set(iid, "System") for iid in tree.get_children("")], descending)
        self.assertEqual({tree.set(iid, "System"): tree.item(iid, "values") for iid in tree.get_children("")}, labels)
        self.assertEqual(labels["Alpha"][1:4], ("1,200", "", "10.80%"))

    def test_planets_and_community_reflow_and_third_party_credits(self):
        for theme, scale in (("deep_black", 1.0), ("green_warm", 1.25)):
            with self.subTest(theme=theme, scale=scale):
                app = self.create_app(theme=theme, scale=scale)
                planets, community = app._planets_box, app._community_box
                for width, height in ((1359, 819), (1200, 740)):
                    app.geometry(f"{round(width*scale)}x{round(height*scale)}")
                    app.update()
                    self.assertEqual(planets.winfo_y(), round(232*scale))
                    self.assertEqual(community.winfo_y()+community.winfo_height(), round(567*scale))
                    self.assertAlmostEqual(community.winfo_y()-planets.winfo_y()-planets.winfo_height(), round(10*scale), delta=1)
                    types = {w.cget("text"): w for w in descendants(planets) if isinstance(w, tk.Checkbutton)}
                    names = ("Metal Rich", "HMC", "Rocky", "Rocky Ice", "Icy")
                    self.assertEqual(len({types[name].winfo_x() for name in names}), 1)
                    hotspots = app._hotspots_box
                    rocky = next(w for w in descendants(hotspots)
                                 if isinstance(w, tk.Checkbutton) and w.cget("text") == "Rocky")
                    icy = types["Icy"]
                    self.assertAlmostEqual(
                        planets.winfo_height() - icy.winfo_y() - icy.winfo_height(),
                        hotspots.winfo_height() - rocky.winfo_y() - rocky.winfo_height(), delta=1)
                    self.assertEqual([types[name].winfo_y() for name in names],
                                     sorted(types[name].winfo_y() for name in names))
                self.assertTrue(app.rhino_upload_button.winfo_ismapped())
                self.assertTrue(app.rhino_help_button.winfo_ismapped())
                self.assertFalse(hasattr(app, "get_rhinospotter_button"))
                window = app._settings_window
                credits = window._edhf_credits
                labels = {w.cget("text"): w for w in credits.winfo_children() if isinstance(w, tk.Label)}
                title = labels["Third-party integration"]
                body = labels["RhinoSpotter is an independent project developed by Fumlop and is not affiliated with ED Hotspots Finder."]
                link = labels["RhinoSpotter GitHub Repository"]
                frontier = labels[final_gui.FRONTIER_ATTRIBUTION]
                self.assertLess(title.winfo_y(), body.winfo_y())
                self.assertLessEqual(body.winfo_y()+body.winfo_height(), link.winfo_y())
                self.assertLessEqual(frontier.winfo_y()+frontier.winfo_height(), credits.winfo_height())
                self.assertEqual(link.cget("fg"), final_gui.visual_theme.THEMES[theme]["accent"])
                with patch.object(final_gui.ui_theme.webbrowser, "open_new_tab") as browser:
                    link.event_generate("<Button-1>")
                    browser.assert_called_once_with("https://github.com/Fumlop/EDRhinoSpotter")
                self.destroy_app(app)
                self.apps.remove(app)

    def test_power_menu_keeps_mahon_prioritized_and_sorts_kaine_with_other_powers(self):
        app = self.create_app()
        rows = app._power_menu_rows()
        labels = [label for label, _, _ in rows]
        self.assertEqual(labels, ["Edmund Mahon", *sorted(
            (power for power in final_gui.ALLOWED_POWERS if power != "Edmund Mahon"), key=str.casefold,
        )])
        self.assertEqual(labels.count("Nakato Kaine"), 1)
        self.assertIsNone(app._power_menu_items(rows, 0)[1])
        rows[labels.index("Nakato Kaine")][1]()
        self.assertEqual(app.power_var.get(), "Nakato Kaine")
        self.assertEqual(app._collect_config()["power_name"], "Nakato Kaine")

    def test_native_resize_keeps_filter_geometry_and_scrolling_and_expand(self):
        for theme, scale in product(("deep_black", "green_warm"), (1.0, 1.15, 1.25)):
            app = self.create_app(theme=theme, scale=scale)
            initial = app.winfo_width(), app.winfo_height()
            self.assertEqual(initial, (round(1359 * scale), round(819 * scale)))
            self.assertTrue(all(app.resizable()))
            self.assertEqual(app.minsize(), (round(initial[0] / 2), initial[1]))
            filters = {name: (getattr(app, name).winfo_x(), getattr(app, name).winfo_y(),
                              getattr(app, name).winfo_width(), getattr(app, name).winfo_height()) for name in
                       ("_hotspots_box", "_planets_box", "_community_box", "_systems_panel", "_power_states_box", "_reference_box", "_distance_box")}
            from tkinter import font as tkfont
            helper = app._system_input_help
            font = tkfont.Font(root=app, font=helper.cget("font"))
            lines = helper.cget("text").splitlines()
            self.assertEqual(len(lines), 2)
            self.assertTrue(all(font.measure(line) <= helper.winfo_pixels(helper.cget("wraplength"))
                                for line in lines))
            self.assertEqual(helper.winfo_width(), app.systems_text.master.winfo_width())
            self.assertGreater(helper.winfo_width(), round(207 * scale))
            self.assertLess(app._systems_panel.winfo_x() + app._systems_panel.winfo_width(),
                            app._results_panel.winfo_x())
            app.status_var.set("Long status message " * 20)
            app.geometry(f"{app.minsize()[0]}x{initial[1]}")
            app.update()
            app._apply_responsive_layout()
            app.update()
            self.assertLess(app._results_panel.winfo_width(), round(200 * scale))
            self.assertEqual(filters, {name: (getattr(app, name).winfo_x(), getattr(app, name).winfo_y(),
                                              getattr(app, name).winfo_width(), getattr(app, name).winfo_height()) for name in filters})
            for widget in (app.scan_button, app.stop_button, app.log_details_button):
                self.assertGreater(widget.winfo_width(), 1)
                self.assertLessEqual(widget.winfo_x() + widget.winfo_width(), app._bottom_bar.winfo_width())
            self.assertGreaterEqual(app.expand_results_button.winfo_x(), 0)
            self.assertLessEqual(app._power_states_box.winfo_y() + app._power_states_box.winfo_height(), app._bottom_bar.winfo_y())
            state_controls = {w.cget("text"): w for w in app._power_states_box.winfo_children()
                              if isinstance(w, tk.Checkbutton)}
            support = state_controls.pop("Support Systems")
            distance = next(w for w in app._distance_box.winfo_children() if isinstance(w, tk.Entry))
            reference = next(w for w in app._reference_box.winfo_children() if isinstance(w, tk.Entry))
            palette = final_gui.visual_theme.THEMES[theme]
            self.assertEqual(distance.cget("background"), reference.cget("background"))
            self.assertEqual(distance.cget("background"), palette["field"])
            self.assertEqual(distance.cget("foreground"), palette["text"])
            original_position = distance.place_info()
            app.power_state_vars["Exploited"].set(True)
            app.max_distance_var.set("12")
            support.invoke()
            app.update()
            self.assertEqual(str(distance.cget("state")), "disabled")
            self.assertEqual(distance.cget("disabledbackground"), palette["field"])
            self.assertEqual(distance.cget("disabledforeground"), palette["muted"])
            self.assertEqual(distance.place_info(), original_position)
            self.assertTrue(all(str(w.cget("state")) == "disabled" for w in state_controls.values()))
            self.assertEqual(str(app.power_combo.cget("state")), "readonly")
            self.assertEqual(app._collect_config()["support_systems"], True)
            question = next(w for w in app._power_states_box.winfo_children()
                            if isinstance(w, tk.Label) and w.cget("text") == "?")
            self.assertLessEqual(support.winfo_x() + support.winfo_width(), question.winfo_x())
            self.assertLessEqual(question.winfo_y() + question.winfo_height(), app._power_states_box.winfo_height())
            app.update()
            self.assertEqual((question.winfo_width(), question.winfo_height()),
                             (app.rhino_help_button.winfo_width(), app.rhino_help_button.winfo_height()))
            for style in ("bg", "fg", "relief", "bd", "font"):
                self.assertEqual(question.cget(style), app.rhino_help_button.cget(style))
            question.event_generate("<Enter>")
            help_text = app._support_help_popup.winfo_children()[0].cget("text")
            self.assertIn("Stronghold systems within 30 LY", help_text)
            self.assertIn("Acquisition target", help_text)
            self.assertIn("Works with other reference systems too.", help_text)
            app._hide_information_popup("_support_help_popup")
            support.invoke()
            self.assertEqual(str(distance.cget("state")), "normal")
            self.assertEqual(distance.cget("background"), palette["field"])
            self.assertEqual(distance.place_info(), original_position)
            self.assertTrue(all(str(w.cget("state")) == "normal" for w in state_controls.values()))
            self.assertTrue(app.power_state_vars["Exploited"].get())
            self.assertEqual(app.max_distance_var.get(), "12")
            for tree in (app.hotspot_tree, app.planet_tree, app.community_tree, app.systems_result_tree):
                app.notebook.select(tree.master.master)
                app._populate_tree(tree, ["System", "Body"], [dict(System="Synthetic system " * 8, Body="Synthetic body " * 8)])
                app.update()
                self.assertLess(tree.xview()[1], 1)
                tree.xview_moveto(1)
                self.assertGreater(tree.xview()[0], 0)
            narrow = app._results_panel.winfo_width()
            app._toggle_results_expansion()
            app.update()
            app._apply_responsive_layout()
            app.update()
            self.assertGreater(app._results_panel.winfo_width(), narrow)
            app._results_transition_pending = False
            app._toggle_results_expansion()
            app.update()
            app._apply_responsive_layout()
            app.update()
            self.assertEqual(app._results_panel.winfo_width(), narrow)
            app.geometry(f"{initial[0] + 80}x{initial[1] + 80}")
            app.update()
            app._apply_responsive_layout()
            app.update()
            self.assertGreater(app._results_panel.winfo_width(), narrow)
            self.destroy_app(app)


if __name__ == "__main__":
    unittest.main()
