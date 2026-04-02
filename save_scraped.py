"""Temporary script to save scraped AutoScout24 data to the database."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from db import init_db, upsert_listing

LISTINGS = json.loads(sys.stdin.read())

init_db()
for listing in LISTINGS:
    listing["site"] = "autoscout24"
    upsert_listing(listing)

print(f"Saved {len(LISTINGS)} listings to database.")
