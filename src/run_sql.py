import sys
import sqlite3

from src.db import DB_PATH, ROOT


def main():
    sql_path = ROOT / "sql" / "analytics.sql"
    queries = [q.strip() for q in sql_path.read_text(encoding="utf-8").split(";") if q.strip()]

    which = int(sys.argv[1]) if len(sys.argv) > 1 else None
    conn = sqlite3.connect(DB_PATH)

    for number, query in enumerate(queries, start=1):
        if which and number != which:
            continue
        title = query.splitlines()[0]
        cursor = conn.execute(query)
        columns = [d[0] for d in cursor.description]
        print(f"\n=== {title} ===")
        print(" | ".join(columns))
        for row in cursor.fetchall():
            print(" | ".join(str(v) for v in row))


if __name__ == "__main__":
    main()