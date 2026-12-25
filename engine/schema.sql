CREATE EXTENSION IF NOT EXISTS vector;

-- One row per source document.
CREATE TABLE IF NOT EXISTS documents (
    id        BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    library   TEXT NOT NULL,
    citation  TEXT NOT NULL,
    title     TEXT,
    year      INTEGER,
    url       TEXT,
    licence   TEXT,
    details   JSONB NOT NULL DEFAULT '{}',
    UNIQUE (library, citation)
);

-- The pieces each document is split into.
CREATE TABLE IF NOT EXISTS passages (
    id                BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    document_id       BIGINT NOT NULL REFERENCES documents (id) ON DELETE CASCADE,
    position          INTEGER NOT NULL,
    paragraph_number  INTEGER,
    last_paragraph_number  INTEGER,
    text              TEXT NOT NULL,
    search_words TSVECTOR GENERATED ALWAYS AS (to_tsvector('english', text)) STORED,
    UNIQUE (document_id, position)
);

CREATE INDEX IF NOT EXISTS passages_search_words_index ON passages USING GIN (search_words);

-- One vector per passage, per embedding model.
CREATE TABLE IF NOT EXISTS embeddings (
    passage_id  BIGINT NOT NULL REFERENCES passages (id) ON DELETE CASCADE,
    model       TEXT NOT NULL,
    embedding   VECTOR NOT NULL,
    PRIMARY KEY (passage_id, model)
);
