"""Database banata hai, CSV load karta hai, saari queries chala kar result save karta hai."""
import os
from getpass import getpass

import mysql.connector
import pandas as pd

from .config import PROCESSED, REPORTS
from .db import statements


def main() -> None:
    password = os.getenv("MYSQL_PASSWORD")
    if password is None:
        password = getpass("MySQL password (type karte waqt dikhega nahi): ")
    conn = mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"), user=os.getenv("MYSQL_USER", "root"),
        password=password)
    cur = conn.cursor()
    for sql in statements("database_schema.sql"):
        cur.execute(sql)

    # Parent tables pehle load hoti hain
    for table in ["customers", "products", "orders", "order_details"]:
        df = pd.read_csv(PROCESSED / f"{table}.csv")
        cols = ",".join(df.columns)
        marks = ",".join(["%s"] * len(df.columns))
        rows = df.astype(object).where(df.notna(), None).values.tolist()
        for i in range(0, len(rows), 2000):
            cur.executemany(f"INSERT INTO {table} ({cols}) VALUES ({marks})", rows[i:i + 2000])
        conn.commit()
        cur.execute(f"SELECT COUNT(*) FROM {table}")
        count = cur.fetchone()[0]
        print(f"{table}: {count:,} rows")
        assert count == len(df), f"{table} mein row count match nahi hua"

    out = []
    for filename in ["business_queries.sql", "data_analysis.sql"]:
        for i, sql in enumerate(statements(filename), 1):
            cur.execute(sql)
            if cur.description:
                result = pd.DataFrame(cur.fetchall(), columns=[c[0] for c in cur.description])
                out.append(f"=== {filename} #{i} ===\n{result.to_string(index=False)}")
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / "sql_results.txt").write_text("\n\n".join(out), encoding="utf-8")
    conn.close()
    print("SQL results: reports/sql_results.txt")


if __name__ == "__main__":
    main()
