import json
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


def print_tree(node: dict, indent: int = 0) -> None:
    name = node.get("operator_name") or node.get("name") or "ROOT"
    timing_ms = float(node.get("operator_timing", 0.0)) * 1000
    rows = node.get("operator_cardinality", "")
    extra = node.get("extra_info") or {}
    detail = ""
    if isinstance(extra, dict):
        tbl = extra.get("Table")
        scan_type = extra.get("Type")
        if tbl:
            detail = f" [{tbl} | {scan_type}]"
    if name not in ("PROJECTION", "Projection"):
        print(f"{'  ' * indent}- {name}{detail} | rows={rows} | {timing_ms:.2f} ms")
    for ch in node.get("children", []):
        print_tree(ch, indent + (0 if name in ("PROJECTION", "Projection") else 1))


def run_explain(con: duckdb.DuckDBPyConnection, label: str) -> None:
    t0 = time.perf_counter()
    raw = con.execute(f"EXPLAIN (ANALYZE, FORMAT JSON) {QUERY}").fetchall()[0][1]
    ms = (time.perf_counter() - t0) * 1000
    plan = json.loads(raw)
    total_s = plan.get("latency", 0.0)
    print(f"\n=== {label} | Total: {total_s*1000:.2f} ms (wall: {ms:.2f} ms) ===")
    print_tree(plan)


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