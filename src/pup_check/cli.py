"""Command-line interface for pup-check.

This module parses arguments and dispatches repository checking behavior.

Commands:
uv run pup-check

Equivalent uvx usage after release:
uvx pup-check
uvx pup-check@latest
"""

import argparse
from collections.abc import Sequence
from importlib.metadata import version
from pathlib import Path
import sys

from pup_core.base.errors import PupCoreError

from pup_check.commands import check

__all__ = ["build_parser", "main"]


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser."""
    parser = argparse.ArgumentParser(
        prog="pup-check",
        description=(
            "Check a professional Python repository for deterministic "
            "internal consistency."
        ),
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {version('pup-check')}",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help=(
            "Repository root to check. Defaults to the nearest parent "
            "directory containing .git, or the current directory. "
            "With --recursive, specifies the directory in which to search "
            "for Git repositories. Defaults to the current directory."
        ),
    )

    parser.add_argument(
        "--recursive",
        action="store_true",
        help="Search for Git repositories and check each repository independently.",
    )

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command-line interface.

    Args:
        argv: Optional command-line arguments. If None, uses sys.argv.

    Returns:
        Exit code from the check command.
    """
    parser = build_parser()
    args = parser.parse_args(argv)

    # WHY: A mistake such as a wrong path should give one clear line, not a traceback.
    try:
        return check.run(
            root=args.root,
            recursive=args.recursive,
        )
    except (PupCoreError, OSError, ValueError, RuntimeError) as exc:
        print(f"[pup-check] ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
