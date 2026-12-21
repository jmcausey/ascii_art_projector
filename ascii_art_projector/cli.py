"""Command-line interface for the ASCII art projector."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .scraper import ArtworkError, ArtworkScraper


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ascii-art-projector",
        description="Fetch a random ASCII artwork and save its cleaned text.",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="RANDOM",
        help="output file; use '-' to write artwork to stdout (default: RANDOM)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=20.0,
        help="HTTP request timeout in seconds (default: 20)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        artwork = ArtworkScraper(timeout=args.timeout).fetch_random()
        if args.output == "-":
            sys.stdout.write(artwork.text)
        else:
            output_path = Path(args.output)
            output_path.write_text(artwork.text, encoding="utf-8")
            print(f"Saved {artwork.title!r} to {output_path}", file=sys.stderr)

        identity = f" (ID {artwork.artwork_id})" if artwork.artwork_id else ""
        print(f"Source: {artwork.title}{identity} — {artwork.source_url}", file=sys.stderr)
        return 0
    except (ArtworkError, OSError, ValueError) as exc:
        print(f"ascii-art-projector: error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
