#!/usr/bin/env python3
"""Build a Debian package from the PyInstaller executable."""

from __future__ import annotations

import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "windowtime"
MAINTAINER = "ivankossdev <ivan.koss@yandex.ru>"
BINARY = ROOT / "dist" / "WindowTime"
DESKTOP_FILE = ROOT / "installer" / "windowtime.desktop"
ICON_FILE = ROOT / "src" / "windowtime" / "assets" / "icon.png"
COPYRIGHT_FILE = ROOT / "installer" / "linux" / "copyright"
README_FILE = ROOT / "README.md"
CHANGELOG_FILE = ROOT / "CHANGELOG.md"


def package_version() -> str:
    text = (ROOT / "src" / "windowtime" / "__init__.py").read_text(encoding="utf-8")
    match = re.search(r'__version__ = "([^"]+)"', text)
    if match is None:
        raise SystemExit("Cannot determine the package version.")
    return match.group(1)


def dpkg_architecture() -> str:
    return subprocess.check_output(["dpkg", "--print-architecture"], text=True).strip()


def libc_dependency() -> str:
    """Return the glibc requirement matching the build environment."""
    _, version = platform.libc_ver()
    if not version:
        return "libc6"
    major_minor = ".".join(version.split(".")[:2])
    return f"libc6 (>= {major_minor})"


def write_control(
    path: Path, version: str, architecture: str, installed_size: int, libc: str
) -> None:
    control = (
        f"Package: {PACKAGE}\n"
        f"Version: {version}\n"
        "Section: utils\n"
        "Priority: optional\n"
        f"Architecture: {architecture}\n"
        f"Maintainer: {MAINTAINER}\n"
        f"Installed-Size: {installed_size}\n"
        f"Depends: {libc}, libx11-6, zlib1g\n"
        "Homepage: https://github.com/ivankossdev/WindowTime\n"
        "Description: minimal desktop clock built with Tkinter\n"
        " WindowTime is a small desktop clock with a large monospace display.\n"
        " It updates exactly on the second boundary, supports 12/24-hour formats,\n"
        " always-on-top mode and remembers its settings.\n"
    )
    path.write_text(control, encoding="utf-8")


def main() -> int:
    if not BINARY.is_file():
        print(f"Missing {BINARY}. Build it with PyInstaller first.", file=sys.stderr)
        return 1
    if shutil.which("dpkg-deb") is None or shutil.which("dpkg") is None:
        print("dpkg-deb/dpkg not found; a .deb can only be built on Linux.", file=sys.stderr)
        return 1

    version = package_version()
    architecture = dpkg_architecture()
    output = ROOT / "dist" / f"{PACKAGE}_{version}_{architecture}.deb"

    with tempfile.TemporaryDirectory(prefix="windowtime-deb-") as temporary:
        package_root = Path(temporary) / PACKAGE
        debian = package_root / "DEBIAN"
        usr_bin = package_root / "usr" / "bin"
        applications = package_root / "usr" / "share" / "applications"
        icons = package_root / "usr" / "share" / "icons" / "hicolor" / "256x256" / "apps"
        docs = package_root / "usr" / "share" / "doc" / PACKAGE

        for directory in (debian, usr_bin, applications, icons, docs):
            directory.mkdir(parents=True, exist_ok=True)

        binary = usr_bin / PACKAGE
        shutil.copy2(BINARY, binary)
        binary.chmod(0o755)

        for source, destination in (
            (DESKTOP_FILE, applications / "windowtime.desktop"),
            (ICON_FILE, icons / "windowtime.png"),
            (COPYRIGHT_FILE, docs / "copyright"),
            (README_FILE, docs / "README.md"),
            (CHANGELOG_FILE, docs / "CHANGELOG.md"),
        ):
            shutil.copy2(source, destination)
            destination.chmod(0o644)

        for path in (package_root, *package_root.rglob("*")):
            if path.is_dir():
                path.chmod(0o755)

        installed_size = (
            sum(path.stat().st_size for path in package_root.rglob("*") if path.is_file()) + 1023
        ) // 1024
        write_control(
            debian / "control",
            version,
            architecture,
            installed_size,
            libc_dependency(),
        )

        subprocess.run(
            ["dpkg-deb", "--build", "--root-owner-group", str(package_root), str(output)],
            check=True,
        )

    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
