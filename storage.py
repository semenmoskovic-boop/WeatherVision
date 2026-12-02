import json
import sqlite3
from pathlib import Path


class Storage:
    """Small SQLite store for favorites and application settings."""

    def __init__(self):
        data_dir = Path.home() / ".weathervision"
        data_dir.mkdir(parents=True, exist_ok=True)
        self.db_path = data_dir / "weather_vision.db"
        self._initialize()

    def _connect(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self):
        with self._connect() as con:
            con.execute("""
                CREATE TABLE IF NOT EXISTS favorites (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    country TEXT NOT NULL DEFAULT '',
                    latitude REAL NOT NULL,
                    longitude REAL NOT NULL,
                    UNIQUE(name, country, latitude, longitude)
                )
            """)
            con.execute("""
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
            """)

    def favorites(self):
        with self._connect() as con:
            rows = con.execute(
                "SELECT id, name, country, latitude, longitude "
                "FROM favorites ORDER BY name COLLATE NOCASE"
            ).fetchall()
        return [dict(row) for row in rows]

    def add_favorite(self, place):
        with self._connect() as con:
            con.execute("""
                INSERT OR IGNORE INTO favorites
                    (name, country, latitude, longitude)
                VALUES (?, ?, ?, ?)
            """, (
                place.get("name", ""),
                place.get("country", ""),
                float(place["latitude"]),
                float(place["longitude"]),
            ))

    def remove_favorite(self, favorite_id):
        with self._connect() as con:
            con.execute("DELETE FROM favorites WHERE id = ?", (favorite_id,))

    def get_setting(self, key, default=None):
        with self._connect() as con:
            row = con.execute(
                "SELECT value FROM settings WHERE key = ?", (key,)
            ).fetchone()
        return row["value"] if row else default

    def set_setting(self, key, value):
        with self._connect() as con:
            con.execute("""
                INSERT INTO settings(key, value) VALUES(?, ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """, (key, str(value)))
