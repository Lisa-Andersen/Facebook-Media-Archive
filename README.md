# Facebook Media Memory Archive

A Python backend for turning a Facebook export into a human-searchable media
archive.

The application will:

- read media from Facebook `posts/` and relevant Messenger records;
- copy media into `YYYY/MM/` folders while preserving the original export;
- write available EXIF metadata into image files;
- store searchable context and relationships in PostgreSQL;
- record processing status and errors so imports can be resumed.

This is intentionally a lossy archive. It does not import complete
conversations or preserve every Facebook field.

## Project layout

```text
src/facebook_media_archive/   Application code
  json_readers/              JSON export and source-specific readers
    export_reader.py          Generic export and JSON reading
    posts_reader.py           Post-specific media discovery
migrations/                   PostgreSQL schema migrations
tests/                       Focused automated tests mirroring source layout
```

## Development setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
```

Set the database connection string when database work is added:

```bash
export DATABASE_URL=postgresql://user:password@localhost/facebook_media_archive
```

The CLI currently provides a template entry point:

```bash
facebook-media-archive --help
```

To scan all JSON files under the export's `posts/` directory:

```bash
facebook-media-archive /path/to/facebook-export-parent
```

The supplied path must contain `your_facebook_activity/`. The command scans
every JSON file below `your_facebook_activity/posts/`, finds media records whose
URIs point into `posts/media/`, and reports the counts. It does not copy or
modify media yet.

## Planned import behavior

The date priority is:

1. photo taken timestamp;
2. media creation timestamp;
3. post timestamp;
4. message timestamp.

Sticker assets under `messages/stickers_used/` are excluded by default.
