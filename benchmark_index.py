import time
import duckdb

DB_FILE = "cinema_dw.duckdb"

QUERY = """
WITH monthly_sales AS (
    SELECT
        b.branch_name,
        d.year,
        d.month,
        COUNT(f.event_id)             AS event_count,
        ROUND(SUM(f.total_amount), 2) AS total_revenue
    FROM fact_ticket_sales f
    JOIN dim_branch b ON b.branch_sk = f.branch_sk
    JOIN dim_date   d ON d.date_key  = f.date_key
    GROUP BY b.branch_name, d.year, d.month
)
SELECT * FROM monthly_sales ORDER BY year, month, branch_name
"""

KEEP = ("Total Time", "Data Read", "Hash Join", "Hash Group By", "Order By", "Table:", "Type:", "Row Groups")


def run_explain(con: duckdb.DuckDBPyConnection, label: str) -> None:
    t0 = time.perf_counter()
    text_plan = con.execute(f"EXPLAIN ANALYZE {QUERY}").fetchall()[0][1]
    ms = (time.perf_counter() - t0) * 1000
    print(f"\n=== {label} (wall: {ms:.2f} ms) ===")
    for line in text_plan.splitlines():
        if any(k in line for k in KEEP):
            clean = line.replace("│", " ").replace("╭", " ").replace("─", "").replace("╮", "").strip()
            if clean:
                print(" ", clean)


def main() -> None:
    con = duckdb.connect(DB_FILE)
    con.execute("DROP INDEX IF EXISTS idx_fact_date_branch")
    con.execute("DROP INDEX IF EXISTS idx_fact_person")

    run_explain(con, "INDEKSDEN EVVEL")

    con.execute("CREATE INDEX idx_fact_date_branch ON fact_ticket_sales(date_key, branch_sk)")
    con.execute("CREATE INDEX idx_fact_person ON fact_ticket_sales(person_sk)")

    run_explain(con, "INDEKSDEN SONRA")
    con.close()


if __name__ == "__main__":
    main()