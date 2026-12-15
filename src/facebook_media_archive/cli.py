"""Command-line entry point."""

import argparse

from .json_readers.export_reader import ExportReaderError
from .json_readers.posts_reader import (
    find_posts_json_files,
    find_post_media,
    load_post_media,
    load_post_media_objects,
)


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
    parser.add_argument(
        "source",
        nargs="?",
        help="Facebook export directory or its parent directory",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.source is None:
        build_parser().print_help()
        return 0

    try:
        json_files = find_posts_json_files(args.source)
        media = load_post_media(args.source)
        media_objects = load_post_media_objects(media);
        unreferenced = find_post_media(args.source, media)
    except ExportReaderError as error:
        print(f"Error: {error}")
        return 1

    print(f"JSON files: {len(json_files)}")
    print(f"Media records: {len(media)}")
    print(f"Unreferenced files: {len(unreferenced)}")
    for path in unreferenced:
        print(f"  {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
