CREATE TABLE media_assets (
    id uuid PRIMARY KEY,
    original_path text NOT NULL UNIQUE,
    organized_path text UNIQUE,
    filename text NOT NULL,
    media_type text NOT NULL,
    file_extension text NOT NULL,
    file_size bigint NOT NULL,
    checksum text NOT NULL,
    captured_at timestamptz,
    media_created_at timestamptz,
    sort_at timestamptz,
    media_title text,
    media_description text,
    source_type text NOT NULL CHECK (source_type IN ('post', 'album', 'message')),
    processing_status text NOT NULL DEFAULT 'discovered',
    processing_error text,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE posts (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    facebook_id text UNIQUE,
    posted_at timestamptz,
    caption text,
    source_path text NOT NULL
);

CREATE TABLE albums (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    facebook_id text,
    name text NOT NULL,
    description text,
    source_path text NOT NULL
);

CREATE TABLE album_media (
    album_id bigint NOT NULL REFERENCES albums(id),
    media_id uuid NOT NULL REFERENCES media_assets(id),
    display_order integer,
    is_cover boolean NOT NULL DEFAULT false,
    PRIMARY KEY (album_id, media_id)
);

CREATE TABLE post_media (
    post_id bigint NOT NULL REFERENCES posts(id),
    media_id uuid NOT NULL REFERENCES media_assets(id),
    display_order integer,
    PRIMARY KEY (post_id, media_id)
);

CREATE TABLE people (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name text NOT NULL,
    facebook_id text UNIQUE
);

CREATE TABLE messages (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    conversation_id text NOT NULL,
    sender_id bigint REFERENCES people(id),
    sent_at timestamptz,
    source_path text NOT NULL
);

CREATE TABLE message_media (
    message_id bigint NOT NULL REFERENCES messages(id),
    media_id uuid NOT NULL REFERENCES media_assets(id),
    media_role text NOT NULL CHECK (
        media_role IN ('photo', 'video', 'gif', 'audio', 'file', 'sticker')
    ),
    display_order integer,
    context_text text,
    PRIMARY KEY (message_id, media_id)
);

CREATE TABLE people_media (
    person_id bigint NOT NULL REFERENCES people(id),
    media_id uuid NOT NULL REFERENCES media_assets(id),
    relationship_type text NOT NULL,
    source_type text NOT NULL,
    source_id text,
    PRIMARY KEY (person_id, media_id, relationship_type, source_type)
);

CREATE TABLE import_runs (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_folder text NOT NULL,
    started_at timestamptz NOT NULL DEFAULT now(),
    finished_at timestamptz,
    status text NOT NULL,
    files_seen integer NOT NULL DEFAULT 0,
    files_imported integer NOT NULL DEFAULT 0,
    files_failed integer NOT NULL DEFAULT 0
);

CREATE TABLE media_processing (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    media_id uuid NOT NULL REFERENCES media_assets(id),
    import_run_id bigint NOT NULL REFERENCES import_runs(id),
    step text NOT NULL CHECK (
        step IN ('copy', 'date_selection', 'exif', 'database')
    ),
    status text NOT NULL,
    error_code text,
    error_message text,
    attempted_at timestamptz NOT NULL DEFAULT now()
);
