-- ==========================================================
-- SCHEMA — CREATE TABLES
-- ==========================================================

-- Independent tables first (no foreign keys)

CREATE TABLE groups (
    id SERIAL PRIMARY KEY,
    name VARCHAR NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE stadiums (
    id SERIAL PRIMARY KEY,
    name VARCHAR NOT NULL UNIQUE,
    city VARCHAR NOT NULL,
    capacity INTEGER NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE admins (
    id SERIAL PRIMARY KEY,
    email VARCHAR NOT NULL UNIQUE,
    password VARCHAR NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Tables depending on groups

CREATE TABLE teams (
    id SERIAL PRIMARY KEY,
    name VARCHAR NOT NULL UNIQUE,
    country VARCHAR NOT NULL,
    group_id INTEGER REFERENCES groups(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Tables depending on teams

CREATE TABLE players (
    id SERIAL PRIMARY KEY,
    name VARCHAR NOT NULL,
    position VARCHAR NOT NULL,
    jersey_number INTEGER NOT NULL,
    team_id INTEGER NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE matches (
    id SERIAL PRIMARY KEY,
    home_team_id INTEGER NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
    away_team_id INTEGER NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
    stadium_id INTEGER REFERENCES stadiums(id) ON DELETE SET NULL,
    match_date DATE NOT NULL,
    home_score INTEGER,
    away_score INTEGER,
    status VARCHAR NOT NULL DEFAULT 'scheduled',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE standings (
    id SERIAL PRIMARY KEY,
    group_id INTEGER NOT NULL REFERENCES groups(id) ON DELETE CASCADE,
    team_id INTEGER NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
    played INTEGER NOT NULL DEFAULT 0,
    won INTEGER NOT NULL DEFAULT 0,
    drawn INTEGER NOT NULL DEFAULT 0,
    lost INTEGER NOT NULL DEFAULT 0,
    points INTEGER NOT NULL DEFAULT 0
);

-- Table depending on admins

CREATE TABLE news (
    id SERIAL PRIMARY KEY,
    title VARCHAR NOT NULL,
    content VARCHAR NOT NULL,
    published BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    admin_id INTEGER NOT NULL REFERENCES admins(id) ON DELETE CASCADE
);


-- ==========================================================
-- INSERT SAMPLE SEED DATA
-- ==========================================================

-- 1. Insert Groups
INSERT INTO groups (id, name) VALUES 
(1, 'Group A'),
(2, 'Group B')
ON CONFLICT (id) DO NOTHING;

-- 2. Insert Stadiums
INSERT INTO stadiums (id, name, city, capacity) VALUES 
(1, 'Lusail Stadium', 'Lusail', 88966),
(2, 'Al Bayt Stadium', 'Al Khor', 68895)
ON CONFLICT (id) DO NOTHING;

-- 3. Insert Admins
-- password: 'admin123' — bcrypt hash generated via app/utils.py hash() function
INSERT INTO admins (id, email, password) VALUES 
(1, 'admin@fifa.com', '$2b$12$fZxgP4oDEWlQq0rxpO3gZ.lPFxbmqncbmTns.vydDodJgTdrzQ6Di')
ON CONFLICT (id) DO NOTHING;

-- 4. Insert Teams
INSERT INTO teams (id, name, country, group_id) VALUES 
(1, 'Argentina', 'Argentina', 1),
(2, 'France', 'France', 1),
(3, 'Brazil', 'Brazil', 2),
(4, 'Croatia', 'Croatia', 2)
ON CONFLICT (id) DO NOTHING;

-- 5. Insert Players
INSERT INTO players (id, name, position, jersey_number, team_id) VALUES 
(1, 'Lionel Messi', 'Forward', 10, 1),
(2, 'Kylian Mbappe', 'Forward', 7, 2),
(3, 'Neymar Jr', 'Forward', 9, 3),
(4, 'Luka Modric', 'Midfielder', 8, 4)
ON CONFLICT (id) DO NOTHING;

-- 6. Insert Matches
INSERT INTO matches (id, home_team_id, away_team_id, stadium_id, match_date, home_score, away_score, status) VALUES 
(1, 1, 2, 1, '2026-06-15', 3, 3, 'finished'),
(2, 3, 4, 2, '2026-06-16', NULL, NULL, 'scheduled')
ON CONFLICT (id) DO NOTHING;

-- 7. Insert Standings
INSERT INTO standings (id, group_id, team_id, played, won, drawn, lost, points) VALUES 
(1, 1, 1, 1, 0, 1, 0, 1),
(2, 1, 2, 1, 0, 1, 0, 1),
(3, 2, 3, 0, 0, 0, 0, 0),
(4, 2, 4, 0, 0, 0, 0, 0)
ON CONFLICT (id) DO NOTHING;

-- 8. Insert News
INSERT INTO news (id, title, content, published, admin_id) VALUES 
(1, 'World Cup 2026 Kickoff', 'The FIFA World Cup 2026 has officially started!', TRUE, 1)
ON CONFLICT (id) DO NOTHING;


-- ==========================================================
-- FIX SERIAL SEQUENCES (so future auto-inserts don't clash with manual IDs)
-- ==========================================================
SELECT setval('groups_id_seq', (SELECT MAX(id) FROM groups));
SELECT setval('stadiums_id_seq', (SELECT MAX(id) FROM stadiums));
SELECT setval('admins_id_seq', (SELECT MAX(id) FROM admins));
SELECT setval('teams_id_seq', (SELECT MAX(id) FROM teams));
SELECT setval('players_id_seq', (SELECT MAX(id) FROM players));
SELECT setval('matches_id_seq', (SELECT MAX(id) FROM matches));
SELECT setval('standings_id_seq', (SELECT MAX(id) FROM standings));
SELECT setval('news_id_seq', (SELECT MAX(id) FROM news));