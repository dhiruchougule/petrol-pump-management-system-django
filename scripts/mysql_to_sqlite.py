"""
Convert petrol_pump_management.sql (MySQL dump) into a SQLite file so the app
can be tried WITHOUT MySQL.   Usage (from the project root):

    python scripts/mysql_to_sqlite.py petrol_pump_management.sql demo.sqlite3

Then set DB_ENGINE=sqlite in .env and run `python manage.py migrate`.
"""
import re
import sqlite3
import sys
from pathlib import Path

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
sql = src.read_text(encoding="utf-8")
if dst.exists():
    dst.unlink()
con = sqlite3.connect(dst)

for m in re.finditer(r"CREATE TABLE `(\w+)` \((.*?)\) ENGINE=", sql, re.S):
    table, body = m.group(1), m.group(2)
    cols = []
    for line in body.splitlines():
        line = line.strip().rstrip(",")
        if not line or line.startswith(("KEY", "UNIQUE KEY", "PRIMARY KEY")):
            continue
        if line.startswith("CONSTRAINT"):
            fk = re.search(r"FOREIGN KEY \(`(\w+)`\) REFERENCES `(\w+)` \(`(\w+)`\)", line)
            cols.append(f"FOREIGN KEY ({fk.group(1)}) REFERENCES {fk.group(2)}({fk.group(3)})")
            continue
        line = line.replace("`", "")
        if "AUTO_INCREMENT" in line:
            line = f"{line.split()[0]} INTEGER PRIMARY KEY AUTOINCREMENT"
        line = re.sub(r"\bint\b", "INTEGER", line)
        cols.append(line)
    con.execute(f"CREATE TABLE {table} ({', '.join(cols)})")

for m in re.finditer(r"INSERT INTO `(\w+)` VALUES (.*?);\n", sql, re.S):
    con.execute(f"INSERT INTO {m.group(1)} VALUES {m.group(2)}")

con.commit()
for (t,) in con.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'"):
    print(t, con.execute(f"select count(*) from {t}").fetchone()[0])
