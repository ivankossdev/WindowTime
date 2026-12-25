import datetime as dt

import pytest

pytestmark = pytest.mark.gui

FIXED_TIME = dt.datetime(2024, 1, 2, 3, 4, 5)


@pytest.fixture
def window():
    tk = pytest.importorskip("tkinter", reason="Tkinter is not installed")
    from windowtime.app import ClockWindow

    try:
        clock = ClockWindow(now=lambda: FIXED_TIME)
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
