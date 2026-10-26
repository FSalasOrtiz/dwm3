"""Create a consistent SQLite backup while the application is running."""
import argparse
import os
import sqlite3
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('destination', type=Path, help='Ruta de un archivo de respaldo nuevo')
args = parser.parse_args()
source = Path(os.environ.get('DATABASE_PATH', Path(__file__).parent / 'tienda.sqlite3')).resolve()
if not source.is_file():
    parser.error(f'No existe la base de datos: {source}')
args.destination.parent.mkdir(parents=True, exist_ok=True)
# Do not overwrite an existing backup.
try:
    with args.destination.open('xb'):
        pass
except FileExistsError:
    parser.error('El archivo de destino ya existe; elige otro nombre')
with sqlite3.connect(f'file:{source}?mode=ro', uri=True) as src, sqlite3.connect(args.destination) as dest:
    src.backup(dest)
print(f'Respaldo creado: {args.destination.resolve()}')
