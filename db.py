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
            CREATE TABLE IF NOT EXISTS listings (
                site            TEXT NOT NULL,
                listing_id      TEXT NOT NULL,
                url             TEXT,
                make            TEXT,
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
                scraped_at      TEXT NOT NULL,
                PRIMARY KEY (site, listing_id)
            )
        """)


def upsert_listing(listing: dict) -> None:
    listing = dict(listing)
    listing["scraped_at"] = datetime.now(timezone.utc).isoformat()
    with get_conn() as conn:
        conn.execute("""
            INSERT INTO listings (
                site, listing_id, url, make, model, year, mileage_km, price_eur,
                fuel_type, transmission, body_type, title, description,
                location, seller_type, scraped_at
            ) VALUES (
                :site, :listing_id, :url, :make, :model, :year, :mileage_km, :price_eur,
                :fuel_type, :transmission, :body_type, :title, :description,
                :location, :seller_type, :scraped_at
            )
            ON CONFLICT(site, listing_id) DO UPDATE SET
                url          = excluded.url,
                make         = excluded.make,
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
                scraped_at   = excluded.scraped_at
        """, listing)


def get_all_listings() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute("""
            SELECT * FROM listings
            ORDER BY price_eur ASC NULLS LAST
        """).fetchall()
    return [dict(r) for r in rows]
