"""Command-line entry point."""

import argparse

from .json_readers.export_reader import ExportReaderError
from .json_readers.messages.messages_reader import read as read_messages
from .json_readers.post_activity import read as read_posts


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
        containers = read_posts(args.source)
        messages =read_messages(args.source)
    except ExportReaderError as error:
        print(f"Error: {error}")
        return 1

    print(f"Media containers: {len(containers)}")
    print(f"Media records: {sum(len(container.media) for container in containers)}")
    unique_uris = {
        media.uri
        for container in containers
        for media in container.media
    }

    print(f"Messenger conversations: {len(messages)}")
    print(
        "Messenger media records: "
        f"{sum(len(message.media) for conversation in messages for message in conversation.messages)}"
    )

    print(f"Unique media URIs: {len(unique_uris)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
