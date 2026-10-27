import json
import os
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = Path(os.environ.get('DATABASE_PATH', ROOT / 'base-de-datos' / 'tienda.sqlite3'))

def connect():
    db = sqlite3.connect(DB_PATH, timeout=15)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys=ON')
    return db

def initialize():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with connect() as db:
        db.executescript((ROOT / 'base-de-datos/schema.sql').read_text())
        for product in json.loads((ROOT / 'base-de-datos/catalogo.json').read_text()):
            db.execute('INSERT OR IGNORE INTO products(id,name,type,price,description,pairing,stock) VALUES(:id,:name,:type,:price,:description,:pairing,:stock)', product)
            # Give the three original generic entries an identified photographed label.
            # Match the original name once; preserve prices, inventory and order snapshots.
            original_names = {1: 'Cabernet Sauvignon', 2: 'Merlot Reserva', 3: 'Chardonnay'}
            if product['id'] in original_names:
                db.execute('UPDATE products SET name=:name,type=:type,description=:description,pairing=:pairing WHERE id=:id AND name=:original_name',
                           {**product, 'original_name': original_names[product['id']]})


def catalog_metadata():
    """Editorial metadata is kept separate from authoritative stock and prices."""
    return {p['id']: p for p in json.loads((ROOT / 'base-de-datos/catalogo.json').read_text())}
