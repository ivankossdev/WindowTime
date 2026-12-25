"""The Tkinter window that displays the current time."""

from __future__ import annotations

import datetime as dt
import tkinter as tk
import tkinter.font as tkfont
from collections.abc import Callable

from .clock import delay_until_next_second, format_time

TITLE = "WindowTime"
BACKGROUND = "#111111"
FOREGROUND = "#f2f2f2"
FONT_SIZE = 72
PADDING_X = 24
PADDING_Y = 8


class ClockWindow(tk.Tk):
    """A small, fixed-size window with a large monospace clock."""

    def __init__(
        self,
        *,
        now: Callable[[], dt.datetime] | None = None,
        font_size: int = FONT_SIZE,
    ) -> None:
        super().__init__()
        self._now = now or dt.datetime.now

        self.title(TITLE)
        self.configure(background=BACKGROUND)
        self.resizable(False, False)

        font = tkfont.nametofont("TkFixedFont").copy()
        font.configure(size=font_size)
        self._font = font

        self.time_label = tk.Label(
            self,
            text=format_time(self._now()),
            font=font,
            background=BACKGROUND,
            foreground=FOREGROUND,
            padx=PADDING_X,
            pady=PADDING_Y,
        )
        self.time_label.pack()

        self.bind("<Escape>", lambda _event: self.destroy())
        self._center_on_screen()
        self._tick()

    def _center_on_screen(self) -> None:
        self.update_idletasks()
        width = self.winfo_reqwidth()
        height = self.winfo_reqheight()
        x = max((self.winfo_screenwidth() - width) // 2, 0)
        y = max((self.winfo_screenheight() - height) // 2, 0)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def _tick(self) -> None:
        moment = self._now()
        self.time_label.configure(text=format_time(moment))
        self.after(delay_until_next_second(moment), self._tick)


def main() -> None:
    """Start the application."""
    ClockWindow().mainloop()
