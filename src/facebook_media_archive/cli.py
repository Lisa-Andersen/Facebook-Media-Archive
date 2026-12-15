"""Command-line entry point."""

import argparse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="facebook-media-archive",
        description="Organize Facebook export media with PostgreSQL context.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 0.1.0",
    )
    return parser


def main() -> None:
    build_parser().parse_args()


if __name__ == "__main__":
    main()
