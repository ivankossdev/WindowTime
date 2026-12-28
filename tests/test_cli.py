import runpy
import sys
from importlib.metadata import entry_points

import pytest

from windowtime import __version__
from windowtime.cli import main


def test_version_flag_prints_version(capsys) -> None:
    with pytest.raises(SystemExit) as info:
        main(["--version"])

    assert info.value.code == 0
    assert capsys.readouterr().out.strip() == f"windowtime {__version__}"


def test_unknown_option_is_rejected(capsys) -> None:
    with pytest.raises(SystemExit) as info:
        main(["--not-a-real-option"])

    assert info.value.code == 2
    assert "unrecognized arguments" in capsys.readouterr().err


def test_missing_tkinter_gives_actionable_error(monkeypatch, capsys) -> None:
    monkeypatch.setitem(sys.modules, "tkinter", None)

    assert main([]) == 1

    captured = capsys.readouterr()
    assert "Tkinter is not available" in captured.err
    assert "python3-tk" in captured.err


def test_missing_tkinter_in_frozen_build(monkeypatch, capsys) -> None:
    monkeypatch.setitem(sys.modules, "tkinter", None)
    monkeypatch.setattr(sys, "frozen", True, raising=False)

    assert main([]) == 1

    err = capsys.readouterr().err
    assert "could not load the bundled Tk libraries" in err
    assert "python3-tk" not in err
    if sys.platform.startswith("linux"):
        assert "glibc" in err


def test_module_entry_point_can_report_version(monkeypatch, capsys) -> None:
    monkeypatch.setattr(sys, "argv", ["windowtime", "--version"])

    with pytest.raises(SystemExit) as info:
        runpy.run_module("windowtime", run_name="__main__")

    assert info.value.code == 0
    assert capsys.readouterr().out.strip() == f"windowtime {__version__}"


@pytest.mark.gui
def test_main_launches_the_gui(monkeypatch) -> None:
    pytest.importorskip("tkinter", reason="Tkinter is not installed")
    import windowtime.app as app

    called = []
    monkeypatch.setattr(app, "run", lambda: called.append(True))

    assert main([]) == 0
    assert called == [True]


def test_package_declares_gui_and_console_scripts() -> None:
    console = {
        entry.name
        for entry in entry_points(group="console_scripts")
        if entry.value == "windowtime.cli:main"
    }
    gui = {
        entry.name
        for entry in entry_points(group="gui_scripts")
        if entry.value == "windowtime.cli:main"
    }

    assert "windowtime-cli" in console
    assert "windowtime" in gui
