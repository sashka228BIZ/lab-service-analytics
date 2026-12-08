PRAGMA foreign_keys=ON;
CREATE TABLE equipment(id INTEGER PRIMARY KEY, inventory_number TEXT UNIQUE NOT NULL, name TEXT NOT NULL);
CREATE TABLE maintenance_request(id INTEGER PRIMARY KEY, equipment_id INTEGER NOT NULL REFERENCES equipment(id), description TEXT NOT NULL, priority TEXT NOT NULL, status TEXT NOT NULL);
