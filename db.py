import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).parent / "carscrape.db"


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS location_cache (
                location    TEXT PRIMARY KEY,
                lat         REAL,
                lon         REAL,
                distance_km REAL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS listings (
                site            TEXT NOT NULL,
                listing_id      TEXT NOT NULL,
                url             TEXT,
                make            TEXT,
                type            TEXT,
                model           TEXT,
                year            INTEGER,
                mileage_km      INTEGER,
                price_eur       INTEGER,
                fuel_type       TEXT,
                transmission    TEXT,
                body_type       TEXT,
                title           TEXT,
                description     TEXT,
                location        TEXT,
                seller_type     TEXT,
                power_kw        INTEGER,
                scraped_at      TEXT NOT NULL,
                PRIMARY KEY (site, listing_id)
            )
        """)
        for col, typedef in [("power_kw", "INTEGER"), ("type", "TEXT")]:
            try:
                conn.execute(f"ALTER TABLE listings ADD COLUMN {col} {typedef}")
            except Exception:
                pass  # column already exists


_LISTING_DEFAULTS = {
    "url": None, "make": None, "type": None, "model": None, "year": None,
    "mileage_km": None, "price_eur": None, "fuel_type": None, "transmission": None,
    "body_type": None, "title": None, "description": None, "location": None,
    "seller_type": None, "power_kw": None,
}

def upsert_listing(listing: dict) -> None:
    listing = {**_LISTING_DEFAULTS, **listing}
    listing["scraped_at"] = datetime.now(timezone.utc).isoformat()
    with get_conn() as conn:
        conn.execute("""
            INSERT INTO listings (
                site, listing_id, url, make, type, model, year, mileage_km, price_eur,
                fuel_type, transmission, body_type, title, description,
                location, seller_type, power_kw, scraped_at
            ) VALUES (
                :site, :listing_id, :url, :make, :type, :model, :year, :mileage_km, :price_eur,
                :fuel_type, :transmission, :body_type, :title, :description,
                :location, :seller_type, :power_kw, :scraped_at
            )
            ON CONFLICT(site, listing_id) DO UPDATE SET
                url          = excluded.url,
                make         = excluded.make,
                type         = excluded.type,
                model        = excluded.model,
                year         = excluded.year,
                mileage_km   = excluded.mileage_km,
                price_eur    = excluded.price_eur,
                fuel_type    = excluded.fuel_type,
                transmission = excluded.transmission,
                body_type    = excluded.body_type,
                title        = excluded.title,
                description  = excluded.description,
                location     = excluded.location,
                seller_type  = excluded.seller_type,
                power_kw     = excluded.power_kw,
                scraped_at   = excluded.scraped_at
        """, listing)


def upsert_location(location: str, lat: float | None, lon: float | None, distance_km: float | None) -> None:
    with get_conn() as conn:
        conn.execute("""
            INSERT INTO location_cache (location, lat, lon, distance_km)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(location) DO UPDATE SET
                lat         = excluded.lat,
                lon         = excluded.lon,
                distance_km = excluded.distance_km
        """, (location, lat, lon, distance_km))


def get_location_cache() -> dict[str, float | None]:
    """Returns {location: distance_km}"""
    with get_conn() as conn:
        rows = conn.execute("SELECT location, distance_km FROM location_cache").fetchall()
    return {r["location"]: r["distance_km"] for r in rows}


def get_all_listings() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute("""
            SELECT * FROM listings
            ORDER BY price_eur ASC NULLS LAST
        """).fetchall()
    return [dict(r) for r in rows]
