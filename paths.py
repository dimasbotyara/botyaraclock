"""Helpers for locating files shipped with botyaraclock.

The application can run directly from a checkout, from an installed wheel, or
from a PyInstaller bundle.  Keeping this logic in one place prevents resource
paths from depending on the current working directory.
"""

from pathlib import Path
import sys


def application_root() -> Path:
    """Return the directory containing the application and bundled resources."""

    # PyInstaller extracts one-file applications to ``sys._MEIPASS`` at
    # runtime.  It is intentionally accessed with getattr because the
    # attribute does not exist in a normal Python process.
    bundle_root = getattr(sys, "_MEIPASS", None)
    if bundle_root:
        return Path(bundle_root)

    # In a source checkout and in a regular wheel installation, this module
    # lives next to the ``resources`` directory.
    return Path(__file__).resolve().parent


def resource_path(*parts: str) -> Path:
    """Return the path to a file or directory shipped in ``resources``.

    The returned path is independent of the process' current working
    directory, so launching the application from a shortcut or another
    directory works as expected.
    """

    return application_root().joinpath("resources", *parts)
