"""Exercise the real tracker update without windows, network or source bookmarks."""
import math
import tkinter as tk
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from edmc_plugin.EDHF_Alliance_Community_Deposits import deposit_tracker


class DepositTrackerLayoutTests(unittest.TestCase):
    def test_drag_persists_coordinates_and_reopen_keeps_position(self):
        root = tk.Tk()
        self.addCleanup(root.destroy)
        root.update()
        position_changed = Mock()
        tracker = deposit_tracker.DepositTrackerOverlay(
            root, initial_x=100, initial_y=105, on_position_changed=position_changed,
        )
        self.addCleanup(tracker.stop)
        target = {"commodity": "Helium", "location_index": 1, "body": "2"}
        tracker.start(target)
        tracker._drag_start(SimpleNamespace(x_root=110, y_root=115))
        tracker._drag_move(SimpleNamespace(x_root=160, y_root=175))
        tracker._drag_end(None)
        root.update()
        position_changed.assert_called_once_with(150, 165)
        tracker.stop()
        tracker.start(target)
        root.update()
        self.assertEqual((tracker.window.winfo_x(), tracker.window.winfo_y()), (150, 165))

    def test_overlay_fits_text_and_keeps_close_accessible_across_scalings(self):
        root = tk.Tk()
        self.addCleanup(root.destroy)
        root.geometry("360x180+20+20")
        root.update()
        host_geometry = root.winfo_geometry()
        for scaling in (1.0, 1.333, 2.0, 2.667):
            root.tk.call("tk", "scaling", scaling)
            for material, location, body, distance in (
                ("Helium", 1, 1, "30 m"),
                ("Palladium", 6, 23, "6.4 km"),
                ("Low Temp Diamonds", 8, 104, "12.0 km"),
                ("Exceptionally long synthetic deposit name " * 5, 17, 302, "990 m"),
            ):
                with self.subTest(scaling=scaling, material=material, distance=distance):
                    tracker = deposit_tracker.DepositTrackerOverlay(
                        root, initial_x=root.winfo_screenwidth() - 15,
                        initial_y=root.winfo_screenheight() - 15,
                    )
                    try:
                        tracker.start({"commodity": material, "location_index": location, "body": str(body)})
                        tracker._set_navigation_text("↑", distance)
                        root.update()
                        window, canvas = tracker.window, tracker.canvas
                        width, height = window.winfo_width(), window.winfo_height()
                        self.assertEqual(width, 300)
                        self.assertGreaterEqual(height, 122)
                        if scaling == 1.333 and len(material) < 25:
                            self.assertLess(height, 145)
                        self.assertLessEqual(window.winfo_x() + width, root.winfo_screenwidth())
                        self.assertLessEqual(window.winfo_y() + height, root.winfo_screenheight())
                        items = (tracker._body_item, tracker._material_item,
                                 tracker._arrow_item, tracker._distance_item)
                        boxes = [canvas.bbox(item) for item in items]
                        for left, top, right, bottom in boxes + [canvas.bbox("close")]:
                            self.assertTrue(0 <= left < right <= width)
                            self.assertTrue(0 <= top < bottom <= height)
                        for upper, lower in zip(boxes, boxes[1:]):
                            self.assertLessEqual(upper[3], lower[1])
                        self.assertLess(boxes[0][2], canvas.bbox("close")[0])
                        for item in items[2:]:
                            self.assertEqual(canvas.coords(item)[0], width / 2)
                        self.assertEqual(canvas.itemcget(items[1], "text"), f"{material}\nLocation {location}")
                        self.assertEqual(canvas.itemcget(items[3], "text"), distance)
                        self.assertTrue(canvas.tag_bind("close", "<Button-1>"))
                        left, top, right, bottom = canvas.bbox("close")
                        x, y = (left + right) // 2, (top + bottom) // 2
                        canvas.event_generate("<Motion>", x=x, y=y)
                        canvas.event_generate("<Button-1>", x=x, y=y)
                        self.assertIsNone(tracker.window)
                        self.assertEqual(root.winfo_geometry(), host_geometry)
                    finally:
                        tracker.stop()


class DepositTrackerRadiusTests(unittest.TestCase):
    invalid = (None, "", "not numeric", 0, -1, float("nan"), float("inf"),
               float("-inf"), "NaN", "Infinity", "0", "-20", True, False)

    def tracker(self, radius=1_000_000):
        tracker = deposit_tracker.DepositTrackerOverlay.__new__(deposit_tracker.DepositTrackerOverlay)
        tracker.target = {"system": "Fixture", "body": "Body", "latitude": 12.5,
                          "longitude": -34.25, "planet_radius": radius}
        tracker.target_system = "Fixture"
        tracker.window = SimpleNamespace(winfo_exists=lambda: True)
        tracker.canvas = object()
        tracker._set_navigation_text = Mock()
        return tracker

    def status(self, **extra):
        return {"BodyName": "Body", "Latitude": 10, "Longitude": -30,
                "Heading": 270, "Altitude": 500, **extra}

    def update(self, tracker, status):
        tracker.update_status(status, current_system="Fixture", current_body="Body")

    def test_tracker_places_location_on_its_own_line(self):
        tracker = deposit_tracker.DepositTrackerOverlay.__new__(deposit_tracker.DepositTrackerOverlay)
        with patch.object(tracker, "_destroy_window"), patch.object(tracker, "_create_window") as create:
            tracker.start({"commodity": "Palladium", "location_index": 6, "body": "Earth"})
            self.assertEqual(create.call_args.args[0], "Palladium\nLocation 6")
            tracker.start({"commodity": "Low Temp Diamonds", "location_index": 8, "body": "Earth"})
            self.assertEqual(create.call_args.args[0], "Low Temp Diamonds\nLocation 8")
            tracker.start({"commodity": "A very long deposit name " * 10, "location_index": 0})
            self.assertTrue(create.call_args.args[0].endswith("\nLocation 0"))

    def test_invalid_live_radii_fall_back_to_canonical_target_coordinates_and_radius(self):
        for value in self.invalid:
            with self.subTest(value=value):
                tracker = self.tracker()
                with patch.object(deposit_tracker, "surface_distance_and_bearing",
                                  wraps=deposit_tracker.surface_distance_and_bearing) as surface:
                    self.update(tracker, self.status(PlanetRadius=value))
                surface.assert_called_once_with(10.0, -30.0, 12.5, -34.25, 1_000_000.0)
                text = tracker._set_navigation_text.call_args.args[1]
                self.assertNotIn("Waiting", text)
                self.assertNotIn("nan", text)
                self.assertNotIn("inf", text)

    def test_missing_live_radius_uses_canonical_numeric_string_and_preserves_zero_coordinates(self):
        tracker = self.tracker("1000000")
        tracker.target.update(latitude=0, longitude=0)
        with patch.object(deposit_tracker, "surface_distance_and_bearing",
                          wraps=deposit_tracker.surface_distance_and_bearing) as surface:
            self.update(tracker, self.status())
        surface.assert_called_once_with(10.0, -30.0, 0.0, 0.0, 1_000_000.0)

    def test_valid_live_radius_has_priority_and_distance_altitude_heading_are_unchanged(self):
        for radius in (2_000_000, 2_000_000.5, "2000000"):
            with self.subTest(radius=radius):
                tracker = self.tracker()
                surface_distance, bearing = deposit_tracker.surface_distance_and_bearing(
                    10, -30, 12.5, -34.25, float(radius))
                expected_distance = math.hypot(surface_distance, 500)
                expected_arrow = deposit_tracker.direction_arrow(deposit_tracker.signed_heading_delta(bearing, 270))
                self.update(tracker, self.status(PlanetRadius=radius))
                tracker._set_navigation_text.assert_called_once_with(
                    expected_arrow, deposit_tracker.format_distance(expected_distance))

    def test_invalid_canonical_radius_with_invalid_live_radius_keeps_waiting_without_calculation(self):
        for radius in self.invalid:
            with self.subTest(radius=radius):
                tracker = self.tracker(radius)
                with patch.object(deposit_tracker, "surface_distance_and_bearing") as surface:
                    self.update(tracker, self.status(PlanetRadius=0))
                surface.assert_not_called()
                self.assertEqual(tracker._set_navigation_text.call_args.args[1], "Waiting for planet radius")

    def test_valid_live_radius_does_not_require_a_valid_canonical_radius(self):
        tracker = self.tracker(float("nan"))
        with patch.object(deposit_tracker, "surface_distance_and_bearing",
                          wraps=deposit_tracker.surface_distance_and_bearing) as surface:
            self.update(tracker, self.status(PlanetRadius=1_000_000))
        surface.assert_called_once_with(10.0, -30.0, 12.5, -34.25, 1_000_000.0)

    def test_existing_canonical_radius_alias_still_works(self):
        tracker = self.tracker(None)
        tracker.target["body_radius"] = 1_000_000
        with patch.object(deposit_tracker, "surface_distance_and_bearing",
                          wraps=deposit_tracker.surface_distance_and_bearing) as surface:
            self.update(tracker, self.status())
        self.assertEqual(surface.call_args.args[-1], 1_000_000.0)


if __name__ == "__main__":
    unittest.main()
