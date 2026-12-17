-- migrate:up
CREATE SCHEMA issues;

CREATE TABLE issues.issue (
    id               uuid        PRIMARY KEY,
    reporter_subject text        NOT NULL CHECK (length(trim(reporter_subject)) > 0),
    reporter         text        NOT NULL CHECK (length(trim(reporter)) > 0),
    title            text        NOT NULL CHECK (length(title) BETWEEN 1 AND 200),
    description      text        NOT NULL CHECK (length(description) BETWEEN 1 AND 4000),
    page_path        text        NOT NULL DEFAULT '' CHECK (length(page_path) <= 500),
    user_agent       text        NOT NULL DEFAULT '' CHECK (length(user_agent) <= 500),
    has_screenshot   boolean     NOT NULL DEFAULT false,
    status           text        NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'fixed', 'wont_fix')),
    created_at       timestamptz NOT NULL
);

CREATE INDEX issue_created_at_idx ON issues.issue (created_at DESC, id);
CREATE INDEX issue_reporter_idx ON issues.issue (reporter_subject, created_at DESC);

CREATE TABLE issues.screenshot (
    issue_id     uuid  PRIMARY KEY REFERENCES issues.issue (id) ON DELETE CASCADE,
    content_type text  NOT NULL CHECK (content_type IN ('image/png', 'image/jpeg', 'image/webp')),
    content      bytea NOT NULL CHECK (octet_length(content) BETWEEN 1 AND 2097152)
);

-- migrate:down
DROP SCHEMA issues CASCADE;
