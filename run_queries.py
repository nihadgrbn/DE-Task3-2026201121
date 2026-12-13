import sys
import time
import duckdb

DB_FILE = "cinema_dw.duckdb"


def run_file(con: duckdb.DuckDBPyConnection, path: str, limit: int = 10) -> None:
    with open(path, mode="r", encoding="utf-8") as f:
        sql = f.read()

    t0 = time.perf_counter()
    rel = con.execute(sql)
    cols = [d[0] for d in rel.description]
    rows = rel.fetchall()
    elapsed_ms = (time.perf_counter() - t0) * 1000

    print(f"\n=== {path} | Ümumi sətir: {len(rows)} | Vaxt: {elapsed_ms:.2f} ms ===")
    print(" | ".join(cols))
    for r in rows[:limit]:
        print(" | ".join(str(x) for x in r))


def main() -> None:
    con = duckdb.connect(DB_FILE, read_only=True)
    for path in sys.argv[1:]:
        run_file(con, path)
    con.close()


if __name__ == "__main__":
    main()