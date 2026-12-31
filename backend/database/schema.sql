CREATE TABLE IF NOT EXISTS goals (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title TEXT NOT NULL CHECK (btrim(title, E' \t\n\r\f\v') <> ''),
    description TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    goal_id INTEGER NOT NULL REFERENCES goals(id),
    title TEXT NOT NULL CHECK (btrim(title, E' \t\n\r\f\v') <> ''),
    priority INTEGER NOT NULL CHECK (priority BETWEEN 1 AND 3),
    estimated_min INTEGER NOT NULL CHECK (estimated_min > 0),
    recurrence TEXT NOT NULL CHECK (recurrence IN ('daily', 'weekly', 'monthly', 'custom')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);
