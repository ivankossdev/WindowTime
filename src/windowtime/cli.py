"""Command-line entry point for WindowTime."""

from __future__ import annotations

import argparse
import importlib
import sys
from collections.abc import Sequence

from . import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="windowtime",
        description="A small desktop clock built with Tkinter.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def report_tk_error(exc: ImportError) -> None:
    """Explain why the bundled or system Tk could not be loaded."""
    if getattr(sys, "frozen", False):
        print("windowtime: could not load the bundled Tk libraries.", file=sys.stderr)
        if sys.platform.startswith("linux"):
            print(
                "This usually means the build requires a newer glibc than this system provides.",
                file=sys.stderr,
            )
        else:
            print(
                "The build may be damaged or incompatible with this system.",
                file=sys.stderr,
            )
    else:
        print(
            "windowtime: Tkinter is not available for this Python interpreter.",
            file=sys.stderr,
        )
        print(
            "Install the Tk system package, e.g. on Debian/Ubuntu: sudo apt install python3-tk",
            file=sys.stderr,
        )
    print(f"Details: {exc}", file=sys.stderr)


def main(argv: Sequence[str] | None = None) -> int:
    build_parser().parse_args(argv)

    try:
        importlib.import_module("tkinter")
    except ImportError as exc:
        report_tk_error(exc)
        return 1

    from .app import run

    run()
    return 0
