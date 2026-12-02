SCHEMA = """
CREATE TABLE IF NOT EXISTS tournaments (
    Toid INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE COLLATE NOCASE,
    sport TEXT NOT NULL,
    format TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Scheduled'
        CHECK(status IN ('Scheduled', 'Ongoing', 'Completed')),
    Sdate TEXT,
    Edate TEXT
);

CREATE TABLE IF NOT EXISTS teams (
    Teid INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    Toid INTEGER NOT NULL,
    UNIQUE (Toid, name),
    FOREIGN KEY (Toid) REFERENCES tournaments (Toid) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS players (
    Pid INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    Teid INTEGER NOT NULL,
    FOREIGN KEY (Teid) REFERENCES teams (Teid) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS matches (
    Mid INTEGER PRIMARY KEY AUTOINCREMENT,
    Toid INTEGER NOT NULL,
    Teid1 INTEGER NOT NULL,
    Teid2 INTEGER NOT NULL,
    Mdate TEXT NOT NULL,
    Mtime TEXT NOT NULL,
    Venue TEXT,
    Status TEXT NOT NULL DEFAULT 'Scheduled'
        CHECK(Status IN ('Scheduled', 'Completed', 'Cancelled')),
    CHECK(Teid1 <> Teid2),
    FOREIGN KEY (Toid) REFERENCES tournaments (Toid) ON DELETE CASCADE,
    FOREIGN KEY (Teid1) REFERENCES teams (Teid) ON DELETE CASCADE,
    FOREIGN KEY (Teid2) REFERENCES teams (Teid) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS results (
    Rid INTEGER PRIMARY KEY AUTOINCREMENT,
    Mid INTEGER NOT NULL UNIQUE,
    Teid1_score INTEGER NOT NULL CHECK(Teid1_score >= 0),
    Teid2_score INTEGER NOT NULL CHECK(Teid2_score >= 0),
    FOREIGN KEY (Mid) REFERENCES matches (Mid) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_To_id ON tournaments (Toid);
CREATE INDEX IF NOT EXISTS idx_Te_id ON teams (Teid);
CREATE INDEX IF NOT EXISTS idx_P_id ON players (Pid);
CREATE INDEX IF NOT EXISTS idx_TO_id ON matches (Toid, Status);
"""
