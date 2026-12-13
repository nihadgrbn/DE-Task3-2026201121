import csv
import os
from sqlalchemy import create_engine, text

STUDENT_ID = "2026201121"
DOMAIN = "kinoteatr"
DB_FILE = "cinema_dw.duckdb"


def read_csv(name: str) -> list[dict]:
    path = f"{DOMAIN}_{name}_{STUDENT_ID}.csv"
    with open(path, mode="r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main() -> None:
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)

    engine = create_engine(f"duckdb:///{DB_FILE}")

    people_rows = read_csv("people")
    item_rows = read_csv("items")
    event_rows = read_csv("events")
    change_rows = read_csv("changes")

    all_dates = [r["event_date"] for r in event_rows] + [r["changed_at"] for r in change_rows]
    min_date = min(all_dates)
    max_date = max(all_dates)

    with engine.begin() as conn:
        with open("schema.sql", mode="r", encoding="utf-8") as f:
            ddl_statements = [s.strip() for s in f.read().split(";") if s.strip()]
        for stmt in ddl_statements:
            conn.execute(text(stmt))

        conn.execute(
            text("""
                INSERT INTO dim_date (
                    date_key, full_date, year, quarter, month,
                    month_name, day, day_of_week, is_weekend
                )
                SELECT
                    CAST(strftime(d, '%Y%m%d') AS INTEGER) AS date_key,
                    CAST(d AS DATE)                         AS full_date,
                    CAST(EXTRACT(YEAR FROM d) AS INTEGER)   AS year,
                    CAST(EXTRACT(QUARTER FROM d) AS INTEGER) AS quarter,
                    CAST(EXTRACT(MONTH FROM d) AS INTEGER)  AS month,
                    strftime(d, '%B')                       AS month_name,
                    CAST(EXTRACT(DAY FROM d) AS INTEGER)    AS day,
                    CAST(EXTRACT(DOW FROM d) AS INTEGER)    AS day_of_week,
                    EXTRACT(DOW FROM d) IN (0, 6)           AS is_weekend
                FROM range(
                    CAST(:start_date AS DATE),
                    CAST(:end_date AS DATE) + INTERVAL 1 DAY,
                    INTERVAL 1 DAY
                ) AS t(d)
            """),
            {"start_date": min_date, "end_date": max_date},
        )

        branches = sorted(
            {r["branch"] for r in people_rows}
            | {r["branch"] for r in event_rows}
            | {r["new_branch"] for r in change_rows}
        )
        conn.execute(
            text("INSERT INTO dim_branch (branch_name) VALUES (:branch_name)"),
            [{"branch_name": b} for b in branches],
        )

        conn.execute(
            text("""
                INSERT INTO dim_person (person_id, name, branch, plan, valid_from, valid_to, is_current)
                VALUES (:person_id, :name, :branch, :plan, CAST(:valid_from AS DATE), CAST(:valid_to AS DATE), TRUE)
            """),
            [
                {
                    "person_id": int(r["person_id"]),
                    "name": r["name"],
                    "branch": r["branch"],
                    "plan": r["plan"],
                    "valid_from": "2026-01-01",
                    "valid_to": "9999-12-31",
                }
                for r in people_rows
            ],
        )

        conn.execute(
            text("""
                INSERT INTO dim_item (item_id, title, category, price)
                VALUES (:item_id, :title, :category, :price)
            """),
            [
                {
                    "item_id": int(r["item_id"]),
                    "title": r["title"],
                    "category": r["category"],
                    "price": float(r["price"]),
                }
                for r in item_rows
            ],
        )

        person_map = dict(
            conn.execute(text("SELECT person_id, person_sk FROM dim_person WHERE is_current = TRUE")).fetchall()
        )
        item_map = {
            row[0]: (row[1], float(row[2]))
            for row in conn.execute(text("SELECT item_id, item_sk, price FROM dim_item")).fetchall()
        }
        branch_map = dict(
            conn.execute(text("SELECT branch_name, branch_sk FROM dim_branch")).fetchall()
        )

        fact_payload = []
        for r in event_rows:
            item_sk, unit_price = item_map[int(r["item_id"])]
            qty = int(r["quantity"])
            date_key = int(r["event_date"].replace("-", ""))
            fact_payload.append(
                {
                    "event_id": int(r["event_id"]),
                    "date_key": date_key,
                    "person_sk": person_map[int(r["person_id"])],
                    "item_sk": item_sk,
                    "branch_sk": branch_map[r["branch"]],
                    "quantity": qty,
                    "unit_price": unit_price,
                    "total_amount": round(qty * unit_price, 2),
                }
            )

        conn.execute(
            text("""
                INSERT INTO fact_ticket_sales (
                    event_id, date_key, person_sk, item_sk, branch_sk,
                    quantity, unit_price, total_amount
                )
                VALUES (
                    :event_id, :date_key, :person_sk, :item_sk, :branch_sk,
                    :quantity, :unit_price, :total_amount
                )
            """),
            fact_payload,
        )

        print(f"dim_date aralığı: {min_date} .. {max_date}")
        for tbl in ["dim_date", "dim_branch", "dim_person", "dim_item", "fact_ticket_sales"]:
            cnt = conn.execute(text(f"SELECT COUNT(*) FROM {tbl}")).scalar()
            print(f"  {tbl:20s}: {cnt} sətir")


if __name__ == "__main__":
    main()