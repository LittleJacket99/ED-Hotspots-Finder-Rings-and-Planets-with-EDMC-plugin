from __future__ import annotations

from decimal import Decimal, InvalidOperation
import re
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk
from typing import Any, Callable

from theme import theme
from .message_label import MessageLabel
from .shared_state import shared_state_display


COLUMNS = (
    "Body",
    "Location",
    "Material",
    "Rigs",
    "Density",
    "Status",
    "Latitude",
    "Longitude",
    "Reports",
)

CENTERED_COLUMNS = {"Body", "Location", "Rigs", "Reports"}

MIN_COLUMN_WIDTH = 55
MAX_COLUMN_WIDTH = 420
CELL_PADDING = 20
ROW_HEIGHT = 25
MAX_VISIBLE_ROWS = 10


def _first(record: dict[str, Any], *keys: str):
    for key in keys:
        value = record.get(key)
        if value not in (None, ""):
            return value
    return ""


DEFAULT_ORDER = ("Body", "Location", "Material", "Rigs")
COLUMN_INDEX = {name: index for index, name in enumerate(COLUMNS)}
BODY_DESIGNATOR = re.compile(
    r"(?:(?:[A-Z]{1,3}\s+)?[0-9]+(?:\s+[a-z0-9]{1,3})*(?:\s+Ring)?"
    r"|[A-Z]{1,3}|(?:[A-Z]{1,3}\s+)?Belt Cluster\s+[0-9]+)",
    re.IGNORECASE,
)


def _relative_body(body: str, system: str) -> str:
    if not system.strip():
        return body
    prefix = r"\s+".join(re.escape(part) for part in system.split())
    match = re.fullmatch(prefix + r"\s+(.+)", body.strip(), re.IGNORECASE)
    if match and BODY_DESIGNATOR.fullmatch(match[1]):
        return match[1]
    return body


def _natural_key(value: str) -> tuple:
    return tuple(int(part) if index % 2 else part.casefold()
                 for index, part in enumerate(re.split(r"([0-9]+)", value.strip())))


def _rigs_key(value: str) -> tuple:
    try:
        number = Decimal(value)
        if number.is_finite():
            return (0, number)
    except InvalidOperation:
        pass
    return (1, _natural_key(value))


def theme_colours() -> dict[str, str]:
    current = getattr(theme, "current", {}) or {}

    background = current.get("background") or "#101410"
    foreground = current.get("foreground") or "#f2f5f2"
    active_background = current.get("activebackground") or foreground
    active_foreground = current.get("activeforeground") or background
    disabled = current.get("disabledforeground") or foreground
    highlight = current.get("highlight") or foreground

    return {
        "background": background,
        "foreground": foreground,
        "muted": disabled,
        "header_bg": background,
        "header_fg": foreground,
        "selected_bg": active_background,
        "selected_fg": active_foreground,
        "border": disabled,
        "highlight": highlight,
        "font_family": "Segoe UI",
    }


# Keep the old private name available for any companion-local imports.
_theme_colours = theme_colours


class DepositsWindow:
    def __init__(
        self,
        master: tk.Misc,
        *,
        system: str,
        records: list[dict[str, Any]],
        on_track: Callable[[dict[str, Any]], None],
        on_report=None,
        on_retry=None,
        pending=None,
        report_available=None,
    ):
        self.records = records
        self._record_snapshot = tuple(records)
        self.on_track = on_track
        self.on_report, self.on_retry = on_report, on_retry
        self.pending = pending
        self.report_available = report_available or (lambda: False)
        self.report_busy = False
        self.confirming = False
        self.row_widgets: dict[int, list[tk.Label]] = {}
        self._row_by_widget: dict[tk.Label, int] = {}
        self.colours = theme_colours()

        self.window = tk.Toplevel(master)
        self.window.withdraw()
        self.window.title(f"Community Deposits — {system}")
        self.window.attributes("-topmost", True)
        self.window.configure(background=self.colours["background"])

        outer = tk.Frame(
            self.window,
            background=self.colours["background"],
            padx=10,
            pady=10,
        )
        outer.pack(fill=tk.BOTH, expand=True)

        self.title_label = MessageLabel(
            outer,
            text=f"Community Deposits — {system} ({len(records)})",
            background=self.colours["background"],
            foreground=self.colours["foreground"],
            font=("Segoe UI", 10, "bold"),
            anchor="w",
        )

        self._display_rows = [
            (
                _relative_body(str(_first(record, "body", "body_name", "planet_name")), system),
                str(_first(record, "location_index", "location")),
                str(_first(record, "commodity", "material")),
                str(_first(record, "rigs")),
                str(_first(record, "density")),
                shared_state_display(record)[0],
                str(_first(record, "latitude", "lat")),
                str(_first(record, "longitude", "lon", "lng")),
                str(_first(record, "report_count", "reports_count", "reports")),
            )
            for record in records
        ]

        self.visible_indices = sorted(range(len(records)), key=self._default_key)
        self.selected_index: int | None = self.visible_indices[0] if self.visible_indices else None
        self.column_widths = self._measure_columns()
        table_width = sum(self.column_widths.values()) + len(COLUMNS)
        visible_rows = min(max(len(records), 1), MAX_VISIBLE_ROWS)

        screen_width = self.window.winfo_screenwidth()
        initial_canvas_width = min(
            table_width,
            max(620, int(screen_width * 0.90) - 40),
        )

        table_shell = tk.Frame(
            outer,
            background=self.colours["border"],
            bd=0,
        )

        table_shell.grid_columnconfigure(0, weight=1)
        table_shell.grid_rowconfigure(1, weight=1)
        canvas_style = dict(background=self.colours["background"], highlightthickness=0, bd=0)
        self.header_canvas = tk.Canvas(table_shell, width=initial_canvas_width, **canvas_style)
        self.header_canvas.grid(row=0, column=0, sticky="ew")
        self.canvas = tk.Canvas(table_shell, width=initial_canvas_width,
                                height=visible_rows * (self._row_height + 1), **canvas_style)
        self.canvas.grid(row=1, column=0, sticky="nsew")
        scroll_y = ttk.Scrollbar(table_shell, orient=tk.VERTICAL, command=self.canvas.yview)
        scroll_y.grid(row=1, column=1, sticky="ns")
        self.canvas.configure(yscrollcommand=lambda first, last: self._sync_scrollbar(scroll_y, first, last))

        self.header = tk.Frame(self.header_canvas, background=self.colours["background"])
        self._header_item = self.header_canvas.create_window(
            (0, 0), window=self.header, anchor="nw", width=table_width)
        self.header_canvas.configure(height=self._header_height,
                                     scrollregion=(0, 0, table_width, self._header_height))
        self.table = tk.Frame(self.canvas, background=self.colours["background"])
        self._table_height = max(1, len(records) * (self._row_height + 1))
        self._table_item = self.canvas.create_window(
            (0, 0), window=self.table, anchor="nw", width=table_width, height=self._table_height)
        self.canvas.configure(scrollregion=(0, 0, table_width, self._table_height))

        buttons = tk.Frame(outer, background=self.colours["background"])
        self._buttons = buttons
        buttons.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))
        scroll_x = ttk.Scrollbar(table_shell, orient=tk.HORIZONTAL, command=self.canvas.xview)
        scroll_x.grid(row=2, column=0, sticky="ew")
        self.canvas.configure(xscrollcommand=lambda first, last: self._sync_horizontal(scroll_x, first, last))
        self._build_header()
        self.title_label.pack(fill=tk.X, pady=(0, 8))
        table_shell.pack(fill=tk.BOTH, expand=True)

        self.track_button = ttk.Button(buttons, text="Start Tracking", command=self._track_selected)
        self.track_button.pack(side=tk.RIGHT)

        self.report_button = ttk.Menubutton(buttons, text="Status Report")
        self.report_menu = tk.Menu(self.report_button, tearoff=False,
            background=self.colours["background"], foreground=self.colours["foreground"],
            activebackground=self.colours["selected_bg"], activeforeground=self.colours["selected_fg"])
        self.report_menu.add_command(label="Report Active", command=lambda: self._report_selected("active"))
        self.report_menu.add_command(label="Report Depleted", command=lambda: self._report_selected("depleted"))
        self.report_button.configure(menu=self.report_menu)
        self.report_button.pack(side=tk.RIGHT, padx=(0, 8))
        self.report_message = MessageLabel(outer, bg=self.colours["background"], fg=self.colours["foreground"],
                                          justify=tk.LEFT, anchor="w")
        # Feedback consumes space only during a send or when a message exists.

        self._build_rows()
        self.window.bind("<Button-1>", self._row_clicked)
        self.window.bind("<Double-1>", lambda event: self._row_clicked(event, track=True))
        self.window.bind("<MouseWheel>", self._scroll_rows)
        self._update_action_controls()
        self._size_window(table_width)
        self.window.deiconify()

    def _measure_columns(self) -> dict[str, int]:
        font = tkfont.Font(self.window, family="Segoe UI", size=9)
        bold = tkfont.Font(self.window, family="Segoe UI", size=9, weight="bold")
        measured: dict[str, int] = {}
        widths = {}
        for index, name in enumerate(COLUMNS):
            values = {row[index] for row in self._display_rows}
            for value in values.difference(measured):
                measured[value] = font.measure(value)
            data_width = max((measured[value] + CELL_PADDING for value in values), default=0)
            widths[name] = max(bold.measure(name) + 15, MIN_COLUMN_WIDTH,
                               min(data_width, MAX_COLUMN_WIDTH))
        self._row_height = max(ROW_HEIGHT, font.metrics("linespace") + 6)
        self._header_height = max(ROW_HEIGHT, bold.metrics("linespace") + 8)
        return widths

    def _build_header(self) -> None:
        for index, name in enumerate(COLUMNS):
            width = self.column_widths[name]
            self.header.grid_columnconfigure(index, minsize=width + 1)
            title = tk.Label(self.header, text=name, bg=self.colours["header_bg"],
                             fg=self.colours["header_fg"], font=("Segoe UI", 9, "bold"),
                             anchor="center" if name in CENTERED_COLUMNS else "w",
                             padx=7, pady=4, bd=0, highlightthickness=0)
            title.grid(row=0, column=index, sticky="nsew", padx=(0, 1))

    def _default_key(self, index: int) -> tuple:
        row = self._display_rows[index]
        return (*(_natural_key(row[COLUMN_INDEX[column]]) for column in DEFAULT_ORDER[:-1]),
                _rigs_key(row[COLUMN_INDEX["Rigs"]]),
                _natural_key(str(self.records[index].get("id", ""))), index)

    def _build_rows(self) -> None:
        for position, index in enumerate(self.visible_indices):
            row = self._display_rows[index]
            background, foreground = self._row_colours(index)
            x = 0
            y = position * (self._row_height + 1)
            strip = tk.Frame(self.table, background=self.colours["background"], bd=0)
            strip.place(x=0, y=y, relwidth=1, height=self._row_height)
            widgets = []
            for column, value in zip(COLUMNS, row):
                width = self.column_widths[column]
                label = tk.Label(strip, text=value, font=("Segoe UI", 9),
                                 background=background, foreground=foreground,
                                 anchor="center" if column in CENTERED_COLUMNS else "w",
                                 padx=7, bd=0)
                label.place(x=x, y=0, width=width, height=self._row_height)
                self._row_by_widget[label] = index
                widgets.append(label)
                x += width + 1
            self.row_widgets[index] = widgets

    def _selected_record(self):
        index = self.selected_index
        if self.window.winfo_exists() and index in self.row_widgets and 0 <= index < len(self.records):
            record = self.records[index]
            if record is self._record_snapshot[index]:
                return record
        return None

    def _scroll_rows(self, event):
        if event.widget is self.canvas or event.widget in self._row_by_widget:
            self.canvas.yview_scroll(-1 if event.delta > 0 else 1, "units")
            return "break"
        return None

    def _row_clicked(self, event, *, track=False):
        index = self._row_by_widget.get(event.widget)
        if index is not None:
            self._select(index)
            if track:
                self._track_selected()

    def _select(self, index: int) -> None:
        previous = self.selected_index
        self.selected_index = index if index in self.row_widgets else None
        if previous != self.selected_index:
            for row_index in (previous, self.selected_index):
                background, foreground = self._row_colours(row_index)
                for widget in self.row_widgets.get(row_index, ()):
                    widget.configure(background=background, foreground=foreground)
        self._update_action_controls()

    def _row_colours(self, index: int | None) -> tuple[str, str]:
        if index == self.selected_index:
            return self.colours["selected_bg"], self.colours["selected_fg"]
        return self.colours["background"], self.colours["foreground"]

    def _update_action_controls(self):
        record = self._selected_record()
        self.track_button.configure(state=tk.NORMAL if record is not None else tk.DISABLED)
        try:
            available = bool(self.report_available())
        except Exception:
            available = False
        valid = record is not None and type(record.get("id")) is int and 0 < record["id"] <= 9007199254740991
        idle = not self.report_busy and not self.confirming
        new_allowed = idle and available and valid and record.get("_can_report_state") is True and not self.pending
        retry_allowed = idle and available and bool(self.pending)
        self.report_button.configure(state=tk.NORMAL if new_allowed or retry_allowed else tk.DISABLED)
        for index in (0, 1):
            self.report_menu.entryconfigure(index, state=tk.NORMAL if new_allowed else tk.DISABLED)
        if self.report_menu.index("end") is not None and self.report_menu.index("end") >= 2:
            self.report_menu.delete(2, tk.END)
        if retry_allowed:
            self.report_menu.add_separator()
            self.report_menu.add_command(label="Retry pending Status Report", command=self._retry_report)

    def _resize_status_column(self) -> None:
        index = COLUMN_INDEX["Status"]
        font = tkfont.Font(self.window, family="Segoe UI", size=9)
        bold = tkfont.Font(self.window, family="Segoe UI", size=9, weight="bold")
        values = {row[index] for row in self._display_rows}
        data_width = max(font.measure(value) + CELL_PADDING for value in values)
        width = max(bold.measure("Status") + 15, MIN_COLUMN_WIDTH,
                    min(data_width, MAX_COLUMN_WIDTH))
        if width == self.column_widths["Status"]:
            return

        left = self.canvas.canvasx(0)
        self.column_widths["Status"] = width
        self.header.grid_columnconfigure(index, minsize=width + 1)
        x = sum(self.column_widths[column] + 1 for column in COLUMNS[:index])
        for column_index in range(index, len(COLUMNS)):
            cell_width = self.column_widths[COLUMNS[column_index]]
            for widgets in self.row_widgets.values():
                widgets[column_index].place_configure(x=x, width=cell_width)
            x += cell_width + 1

        self.header_canvas.itemconfigure(self._header_item, width=x)
        self.header_canvas.configure(scrollregion=(0, 0, x, self._header_height))
        self.canvas.itemconfigure(self._table_item, width=x)
        self.canvas.configure(scrollregion=(0, 0, x, self._table_height))
        self.canvas.xview_moveto(left / x)

    def refresh_report_controls(self):
        self._update_action_controls()
        status_index = COLUMN_INDEX["Status"]
        status_changed = False
        for index, item in enumerate(self.records):
            if index in self.row_widgets and item is self._record_snapshot[index]:
                label = self.row_widgets[index][status_index]
                text = shared_state_display(item)[0]
                if label.cget("text") != text:
                    label.configure(text=text)
                    row = self._display_rows[index]
                    self._display_rows[index] = (*row[:status_index], text, *row[status_index + 1:])
                    status_changed = True
        if status_changed:
            self._resize_status_column()
        if self.report_message.cget("text"):
            self.report_message.pack(side=tk.BOTTOM, fill=tk.X, pady=(4, 0), after=self._buttons)
        else:
            self.report_message.pack_forget()

    def _report_selected(self, state):
        if self.report_busy or self.confirming or self.pending or self.on_report is None:
            return
        record = self._selected_record()
        if record is None or type(record.get("id")) is not int or not 0 < record["id"] <= 9007199254740991 or record.get("_can_report_state") is not True or not self.report_available():
            return
        self.confirming = True
        self._update_action_controls()
        try:
            from .status_report_dialog import show_status_confirmation
            if (show_status_confirmation(self.window, record, state, palette=self.colours, apply_theme=theme.update)
                    and self._selected_record() is record):
                self.on_report(record, state)
        finally:
            self.confirming = False
            if self.window.winfo_exists():
                self.refresh_report_controls()

    def _retry_report(self):
        if not self.report_busy and not self.confirming and self.pending and self.report_available() and self.on_retry:
            self.on_retry()

    def _track_selected(self) -> None:
        record = self._selected_record()
        if record is not None:
            self.on_track(record)

    def _sync_horizontal(self, scrollbar, first, last):
        self.header_canvas.xview_moveto(first)
        self._sync_scrollbar(scrollbar, first, last)

    @staticmethod
    def _sync_scrollbar(scrollbar, first, last):
        scrollbar.set(first, last)
        if float(first) <= 0 and float(last) >= 1:
            scrollbar.grid_remove()
        else:
            scrollbar.grid()

    def _size_window(self, table_width: int) -> None:
        screen_width = self.window.winfo_screenwidth()
        max_width = int(screen_width * 0.92)
        desired_width = min(table_width + 55, max_width)
        window_width = min(max(desired_width, 650), max_width)
        self.title_label.set_wrap_width(window_width - 20)
        self.window.update_idletasks()

        # outer.winfo_reqheight() includes title, the capped table canvas
        # and the bottom action row.
        required_height = self.window.winfo_reqheight()
        window_height = min(required_height + 8, int(self.window.winfo_screenheight() * 0.92))

        self.window.geometry(f"{window_width}x{window_height}")

        self.window.resizable(True, True)
        self.window.minsize(min(window_width, 650), min(window_height, 220))
        self.window.maxsize(int(screen_width*0.98), int(self.window.winfo_screenheight()*0.92))
