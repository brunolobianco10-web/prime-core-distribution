"""Conservative input handling shared by the offline command-line tools."""
import sys
from argparse import ArgumentParser
from pathlib import Path

from .snapshots import read_bounded


class SnapshotParser(ArgumentParser):
    def error(self, message):
        # The default error can repeat arbitrary arguments or a local file name.
        self.print_usage(sys.stderr)
        self.exit(2, "Invalid arguments. See --help.\n")


def load_snapshot(path: Path) -> bytes | None:
    """Use trusted paths only. Treat skipped files as unavailable, never empty."""
    if (path.suffix.lower() not in {".xml", ".atom", ".rss"}
            or any(part.lower().startswith(".env") for part in path.parts)):
        return None
    try:
        if path.is_symlink() or not path.is_file():
            return None
        return read_bounded(path)
    except (OSError, ValueError):
        return None
