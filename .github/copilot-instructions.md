# Copilot Instructions

Build a Python backend for a lossy, human-oriented Facebook media archive.

Keep JSON reading separate from other application logic under `json_readers/`:
`export_reader.py` contains generic export discovery and JSON loading;
`posts_reader.py` interprets `posts/`; a future `messages_reader.py` should
interpret `messages/` without changing the generic reader.

## Core behavior

- Read Facebook exports containing `posts/` and `messages/`.
- Process posts and Messenger media records such as `photos`, `videos`, and
  `gifs`.
- Exclude `messages/stickers_used/` by default.
- Preserve the original export; copy media into `YYYY/MM/` output folders.
- Choose dates in this order: photo taken timestamp, media creation timestamp,
  post timestamp, message timestamp.
- Write available EXIF to images where possible. Do not invent missing EXIF.
- Store searchable context and relationships in PostgreSQL.
- Do not import complete conversation text.
- Do not use JSONB for the core design. The database is intentionally lossy.

## PostgreSQL

Use the schema in `migrations/001_initial.sql`:

- `media_assets` stores one row per media file.
- `posts`, `albums`, and their link tables store Facebook context.
- `messages` and `message_media` store only lightweight Messenger context.
- `people` and `people_media` store people relationships.
- `import_runs` and `media_processing` support resumable imports and errors.

EXIF belongs in image files, not as a duplicated JSONB structure in PostgreSQL.

## Engineering rules

- Make imports idempotent and use checksums for duplicate detection.
- Never overwrite files without an explicit option.
- Use transactions for database writes.
- Record failures explicitly and make failed steps retryable.
- Keep parsing, date selection, file organization, EXIF handling, and database
  persistence in separate testable modules.
- Prefer typed models and explicit error handling.
- Add focused pytest coverage for date precedence, duplicate files, missing
  metadata, sticker exclusion, EXIF failures, and retry behavior.
