import datetime as dt
import json

import pytest

from windowtime.settings import load_settings

pytestmark = pytest.mark.gui

FIXED_TIME = dt.datetime(2024, 1, 2, 3, 4, 5)


@pytest.fixture
def config_path(tmp_path):
    return tmp_path / "config.json"


@pytest.fixture
def window(config_path):
    tk = pytest.importorskip("tkinter", reason="Tkinter is not installed")
    from windowtime.app import ClockWindow

    try:
        clock = ClockWindow(now=lambda: FIXED_TIME, settings_path=config_path)
    except tk.TclError as exc:
        pytest.skip(f"Tk cannot open a display: {exc}")

    clock.withdraw()
    try:
        yield clock
    finally:
        clock.destroy()


def test_window_title_and_initial_time(window) -> None:
    assert window.title() == "WindowTime"
    assert window.time_label.cget("text") == "03:04:05"


def test_window_is_not_resizable(window) -> None:
    assert tuple(map(int, window.resizable())) == (0, 0)


def test_window_icon_is_loaded(window) -> None:
    assert window._icon_image is not None
    assert window._icon_image.width() == 256


def test_12_hour_format_can_be_toggled_and_is_persisted(window, config_path) -> None:
    window._set_use_24h(False)

    assert window.time_label.cget("text") == "03:04:05 AM"
    assert load_settings(config_path).use_24h is False

    window._set_use_24h(True)

    assert window.time_label.cget("text") == "03:04:05"
    assert load_settings(config_path).use_24h is True


def test_topmost_can_be_toggled_and_is_persisted(window, config_path) -> None:
    window._toggle_topmost()

    assert window._settings.always_on_top is True
    assert window._topmost_var.get() is True
    assert load_settings(config_path).always_on_top is True

    window._toggle_topmost()

    assert window._settings.always_on_top is False
    assert window._topmost_var.get() is False
    assert load_settings(config_path).always_on_top is False


def test_font_size_can_be_changed_and_is_persisted(window, config_path) -> None:
    original_size = int(window._font.cget("size"))

    window._increase_font()

    assert int(window._font.cget("size")) == original_size + 8
    assert load_settings(config_path).font_size == original_size + 8

    window._reset_font()

    assert int(window._font.cget("size")) == 72
    assert load_settings(config_path).font_size == 72


def test_copy_time_puts_value_on_clipboard(window) -> None:
    window._copy_time()
    window.update()

    assert window.clipboard_get() == "03:04:05"
    assert window.title() == "WindowTime — скопировано"


def test_saved_settings_are_applied_on_startup(tmp_path) -> None:
    tk = pytest.importorskip("tkinter", reason="Tkinter is not installed")
    from windowtime.app import ClockWindow

    path = tmp_path / "config.json"
    path.write_text(
        json.dumps({"always_on_top": True, "use_24h": False, "font_size": 96}),
        encoding="utf-8",
    )

    try:
        clock = ClockWindow(now=lambda: FIXED_TIME, settings_path=path)
    except tk.TclError as exc:
        pytest.skip(f"Tk cannot open a display: {exc}")

    clock.withdraw()
    try:
        assert clock.time_label.cget("text") == "03:04:05 AM"
        assert int(clock._font.cget("size")) == 96
        assert clock._settings.always_on_top is True
    finally:
        clock.destroy()
