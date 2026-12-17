-- migrate:up
CREATE SCHEMA preferences;

CREATE TABLE preferences.person (
    owner           text        PRIMARY KEY CHECK (length(trim(owner)) > 0),
    theme           text,
    agent_cast      text,
    center_style    text,
    assistant_agent text,
    assistant_model text,
    auto_approve    boolean     NOT NULL DEFAULT false,
    updated_at      timestamptz NOT NULL DEFAULT now()
);

-- migrate:down
DROP SCHEMA preferences CASCADE;
