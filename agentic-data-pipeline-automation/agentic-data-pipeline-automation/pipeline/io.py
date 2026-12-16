"""Extract and load."""
import csv
import sqlite3
from contextlib import closing
from pathlib import Path

from .tools import COLUMNS


def extract(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        absent = set(COLUMNS) - set(reader.fieldnames or [])
        if absent:
            raise ValueError(f"input is missing columns: {sorted(absent)}")
        return [{c: r[c] or "" for c in COLUMNS} for r in reader]


def load(rows, database, table):
    if not table.isidentifier():
        raise ValueError(f"unsafe table name: {table}")
    Path(database).parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(database)) as con, con:
        con.execute(f"DROP TABLE IF EXISTS {table}")
        con.execute(f"CREATE TABLE {table} (order_id TEXT PRIMARY KEY, order_date TEXT, "
                    "customer TEXT, region TEXT, amount REAL)")
        con.executemany(f"INSERT INTO {table} VALUES (?,?,?,?,?)",
                        [[r[c] for c in COLUMNS] for r in rows])


def write_quarantine(rows, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS + ["reason"])
        writer.writeheader()
        writer.writerows(rows)
