"""The Tkinter window that displays the current time."""

from __future__ import annotations

import datetime as dt
import sys
import tkinter as tk
import tkinter.font as tkfont
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

from .clock import delay_until_next_second, format_time
from .settings import (
    DEFAULT_FONT_SIZE,
    Settings,
    clamp_font_size,
    load_settings,
    save_settings,
)

TITLE = "WindowTime"
BACKGROUND = "#111111"
FOREGROUND = "#f2f2f2"
PADDING_X = 24
PADDING_Y = 8
FONT_STEP = 8

IS_MAC = sys.platform == "darwin"
MODIFIER = "Command" if IS_MAC else "Control"
MODIFIER_LABEL = "⌘" if IS_MAC else "Ctrl+"


def _asset_path(name: str) -> Path:
    """Return the path to a bundled asset, including in a PyInstaller build."""
    if getattr(sys, "frozen", False):
        root = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
        return root / "windowtime" / "assets" / name
    return Path(__file__).resolve().parent / "assets" / name


class ClockWindow(tk.Tk):
    """A small, fixed-size window with a large monospace clock."""

    def __init__(
        self,
        *,
        now: Callable[[], dt.datetime] | None = None,
        settings: Settings | None = None,
        settings_path: Path | None = None,
        font_size: int | None = None,
    ) -> None:
        super().__init__()
        self._now = now or dt.datetime.now
        self._settings_path = settings_path
        self._settings = settings if settings is not None else load_settings(settings_path)
        if font_size is not None:
            self._settings = replace(self._settings, font_size=font_size)
        self._icon_image: tk.PhotoImage | None = None

        self.title(TITLE)
        self.configure(background=BACKGROUND)
        self.resizable(False, False)

        font = tkfont.nametofont("TkFixedFont").copy()
        font.configure(size=self._settings.font_size)
        self._font = font

        self.time_label = tk.Label(
            self,
            text=format_time(self._now(), use_24h=self._settings.use_24h),
            font=font,
            background=BACKGROUND,
            foreground=FOREGROUND,
            padx=PADDING_X,
            pady=PADDING_Y,
        )
        self.time_label.pack()

        self._build_menu()
        self._bind_shortcuts()
        self._set_window_icon()
        self.attributes("-topmost", self._settings.always_on_top)
        self._center_on_screen()
        self._tick()

    def _build_menu(self) -> None:
        self._topmost_var = tk.BooleanVar(self, value=self._settings.always_on_top)
        self._format_var = tk.BooleanVar(self, value=self._settings.use_24h)

        menu = tk.Menu(self, tearoff=False)
        menu.add_checkbutton(
            label="Поверх всех окон",
            variable=self._topmost_var,
            command=self._toggle_topmost,
            accelerator=f"{MODIFIER_LABEL}T",
        )
        menu.add_checkbutton(
            label="24-часовой формат",
            variable=self._format_var,
            command=self._toggle_format,
            accelerator=f"{MODIFIER_LABEL}H",
        )
        menu.add_separator()
        menu.add_command(
            label="Увеличить шрифт",
            command=self._increase_font,
            accelerator=f"{MODIFIER_LABEL}+",
        )
        menu.add_command(
            label="Уменьшить шрифт",
            command=self._decrease_font,
            accelerator=f"{MODIFIER_LABEL}-",
        )
        menu.add_command(
            label="Сбросить размер шрифта",
            command=self._reset_font,
            accelerator=f"{MODIFIER_LABEL}0",
        )
        menu.add_separator()
        menu.add_command(
            label="Копировать время",
            command=self._copy_time,
            accelerator=f"{MODIFIER_LABEL}C",
        )
        menu.add_command(label="Закрыть", command=self.destroy, accelerator="Esc")
        self._menu = menu

        self.bind("<Button-3>", self._popup_menu)
        if IS_MAC:
            self.bind("<Button-2>", self._popup_menu)
            self.bind("<Control-Button-1>", self._popup_menu)

    def _bind_shortcuts(self) -> None:
        self.bind(f"<{MODIFIER}-t>", lambda _event: self._toggle_topmost())
        self.bind(f"<{MODIFIER}-h>", lambda _event: self._toggle_format())
        for key in ("plus", "equal", "KP_Add"):
            self.bind(f"<{MODIFIER}-{key}>", lambda _event: self._increase_font())
        for key in ("minus", "KP_Subtract"):
            self.bind(f"<{MODIFIER}-{key}>", lambda _event: self._decrease_font())
        for key in ("0", "KP_0"):
            self.bind(f"<{MODIFIER}-{key}>", lambda _event: self._reset_font())
        self.bind(f"<{MODIFIER}-c>", lambda _event: self._copy_time())
        self.bind(f"<{MODIFIER}-q>", lambda _event: self.destroy())
        self.bind("<Escape>", lambda _event: self.destroy())

    def _popup_menu(self, event: tk.Event) -> None:
        try:
            self._menu.tk_popup(event.x_root, event.y_root)
        finally:
            self._menu.grab_release()

    def _set_window_icon(self) -> None:
        try:
            image = tk.PhotoImage(file=str(_asset_path("icon.png")))
        except (OSError, tk.TclError):
            return
        self._icon_image = image
        try:
            self.iconphoto(True, image)
        except tk.TclError:
            # Some window systems (notably macOS) do not support iconphoto;
            # the bundle icon is used there instead.
            pass

    def _center_on_screen(self) -> None:
        self.update_idletasks()
        width = self.winfo_reqwidth()
        height = self.winfo_reqheight()
        x = max((self.winfo_screenwidth() - width) // 2, 0)
        y = max((self.winfo_screenheight() - height) // 2, 0)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def _resize_to_content(self) -> None:
        self.update_idletasks()
        width = self.winfo_reqwidth()
        height = self.winfo_reqheight()
        if self.winfo_ismapped():
            x = self.winfo_rootx() + (self.winfo_width() - width) // 2
            y = self.winfo_rooty() + (self.winfo_height() - height) // 2
        else:
            x = (self.winfo_screenwidth() - width) // 2
            y = (self.winfo_screenheight() - height) // 2
        self.geometry(f"{width}x{height}+{max(x, 0)}+{max(y, 0)}")

    def _save_settings(self) -> None:
        save_settings(self._settings, self._settings_path)

    def _toggle_topmost(self) -> None:
        self._set_topmost(not self._settings.always_on_top)

    def _set_topmost(self, value: bool) -> None:
        self._settings = replace(self._settings, always_on_top=value)
        self._topmost_var.set(value)
        self.attributes("-topmost", value)
        self._save_settings()

    def _toggle_format(self) -> None:
        self._set_use_24h(not self._settings.use_24h)

    def _set_use_24h(self, value: bool) -> None:
        self._settings = replace(self._settings, use_24h=value)
        self._format_var.set(value)
        self.time_label.configure(text=format_time(self._now(), use_24h=self._settings.use_24h))
        self._resize_to_content()
        self._save_settings()

    def _increase_font(self) -> None:
        self._set_font_size(self._settings.font_size + FONT_STEP)

    def _decrease_font(self) -> None:
        self._set_font_size(self._settings.font_size - FONT_STEP)

    def _reset_font(self) -> None:
        self._set_font_size(DEFAULT_FONT_SIZE)

    def _set_font_size(self, size: int) -> None:
        new_size = clamp_font_size(size)
        if new_size == self._settings.font_size:
            return
        self._settings = replace(self._settings, font_size=new_size)
        self._font.configure(size=new_size)
        self._resize_to_content()
        self._save_settings()

    def _copy_time(self) -> None:
        self.clipboard_clear()
        self.clipboard_append(self.time_label.cget("text"))
        self.title(f"{TITLE} — скопировано")
        self.after(1000, self._restore_title)

    def _restore_title(self) -> None:
        self.title(TITLE)

    def _tick(self) -> None:
        moment = self._now()
        self.time_label.configure(text=format_time(moment, use_24h=self._settings.use_24h))
        self.after(delay_until_next_second(moment), self._tick)


def run() -> None:
    """Start the application."""
    ClockWindow().mainloop()
