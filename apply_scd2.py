import csv
from datetime import date
from sqlalchemy import create_engine, text

STUDENT_ID = "2026201121"
DOMAIN = "kinoteatr"
DB_FILE = "cinema_dw.duckdb"


def read_changes() -> list[dict]:
    path = f"{DOMAIN}_changes_{STUDENT_ID}.csv"
    with open(path, mode="r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    rows.sort(key=lambda r: (r["changed_at"], int(r["person_id"])))
    return rows


def main() -> None:
    engine = create_engine(f"duckdb:///{DB_FILE}")
    changes = read_changes()

    applied = 0
    skipped_same = 0
    same_day_updates = 0

    with engine.begin() as conn:
        conn.execute(text("""
            CREATE TEMP TABLE tmp_facts AS
            SELECT
                f.event_id,
                f.date_key,
                d.full_date AS event_date,
                p.person_id,
                f.item_sk,
                f.branch_sk,
                f.quantity,
                f.unit_price,
                f.total_amount
            FROM fact_ticket_sales f
            JOIN dim_date d ON d.date_key = f.date_key
            JOIN dim_person p ON p.person_sk = f.person_sk
        """))
        conn.execute(text("DELETE FROM fact_ticket_sales"))

        for ch in changes:
            pid = int(ch["person_id"])
            new_branch = ch["new_branch"]
            new_plan = ch["new_plan"]
            changed_at = date.fromisoformat(ch["changed_at"])

            current = conn.execute(
                text("""
                    SELECT person_sk, name, branch, plan, valid_from
                    FROM dim_person
                    WHERE person_id = :pid AND is_current = TRUE
                """),
                {"pid": pid},
            ).fetchone()

            if current is None:
                continue

            cur_sk, name, cur_branch, cur_plan, cur_valid_from = current

            if cur_branch == new_branch and cur_plan == new_plan:
                skipped_same += 1
                continue

            if changed_at <= cur_valid_from:
                conn.execute(
                    text("""
                        UPDATE dim_person
                        SET branch = :branch, plan = :plan
                        WHERE person_sk = :sk
                    """),
                    {"branch": new_branch, "plan": new_plan, "sk": cur_sk},
                )
                same_day_updates += 1
                continue

            conn.execute(
                text("""
                    UPDATE dim_person
                    SET valid_to = CAST(:changed_at AS DATE) - INTERVAL 1 DAY,
                        is_current = FALSE
                    WHERE person_sk = :sk
                """),
                {"changed_at": changed_at.isoformat(), "sk": cur_sk},
            )

            conn.execute(
                text("""
                    INSERT INTO dim_person (
                        person_id, name, branch, plan, valid_from, valid_to, is_current
                    )
                    VALUES (
                        :pid, :name, :branch, :plan,
                        CAST(:valid_from AS DATE), DATE '9999-12-31', TRUE
                    )
                """),
                {
                    "pid": pid,
                    "name": name,
                    "branch": new_branch,
                    "plan": new_plan,
                    "valid_from": changed_at.isoformat(),
                },
            )
            applied += 1

        conn.execute(text("""
            INSERT INTO fact_ticket_sales (
                event_id, date_key, person_sk, item_sk, branch_sk,
                quantity, unit_price, total_amount
            )
            SELECT
                tf.event_id,
                tf.date_key,
                dp.person_sk,
                tf.item_sk,
                tf.branch_sk,
                tf.quantity,
                tf.unit_price,
                tf.total_amount
            FROM tmp_facts tf
            JOIN dim_person dp
              ON dp.person_id = tf.person_id
             AND tf.event_date BETWEEN dp.valid_from AND dp.valid_to
        """))

        total_persons = conn.execute(text("SELECT COUNT(*) FROM dim_person")).scalar()
        total_facts = conn.execute(text("SELECT COUNT(*) FROM fact_ticket_sales")).scalar()

        print(f"Ümumi changes sətiri : {len(changes)}")
        print(f"Yeni SCD2 versiyası  : {applied}")
        print(f"Dəyişikliksiz (skip) : {skipped_same}")
        print(f"Eyni gün update      : {same_day_updates}")
        print(f"dim_person yeni say  : {total_persons} sətir")
        print(f"fact_ticket_sales    : {total_facts} sətir\n")

        with open("queries/04_scd2_top_changed_person.sql", mode="r", encoding="utf-8") as f:
            sql = f.read()
        rows = conn.execute(text(sql)).fetchall()
        print("Ən çox dəyişiklik olan tamaşaçının bütün versiyaları:")
        print(f"{'SK':>4} | {'ID':>4} | {'Ad':<14} | {'Filial':<10} | {'Plan':<8} | {'valid_from'} | {'valid_to'}   | {'curr'}")
        for r in rows:
            print(f"{r[0]:>4} | {r[1]:>4} | {r[2]:<14} | {r[3]:<10} | {r[4]:<8} | {r[5]} | {r[6]} | {r[7]}")


if __name__ == "__main__":
    main()